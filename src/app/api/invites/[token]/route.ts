import { z } from "zod";
import { NextResponse, type NextRequest } from "next/server";
import { FLOWERS } from "@/lib/flowers";
import { getAdminClient } from "@/lib/server/admin";
import { allowRate, hashToken, requestAddressKey } from "@/lib/server/security";
import { allowOutgoingEmail, missingGmailConfiguration, sendEmail } from "@/lib/server/email";

type RouteContext = { params: Promise<{ token: string }> };

const replySchema = z.object({
  answer: z.enum(["yes", "no", "note"]),
  freeTime: z.string().datetime().nullable(),
  note: z.string().trim().max(500).nullable(),
});

function escapeHtml(value: string) {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export async function GET(_request: NextRequest, context: RouteContext) {
  const { token } = await context.params;
  if (!/^[A-Za-z0-9_-]{40,60}$/.test(token)) {
    return NextResponse.json({ error: "This invitation link is invalid." }, { status: 404 });
  }

  try {
    const client = getAdminClient();
    const { data: invite, error } = await client
      .from("invites")
      .select("id, template, receiver_name, sender_name, message, photo_path, photo_shape, flower_id, audio_path, youtube_video_id, youtube_title, song_start_seconds, song_end_seconds, song_length_seconds, date_mode, proposed_at, expires_at")
      .eq("token_hash", hashToken(token))
      .maybeSingle();
    if (error) {
      console.error("Could not read invitation.", error);
      return NextResponse.json({ error: "This invitation is temporarily unavailable." }, { status: 503 });
    }
    if (!invite || new Date(invite.expires_at).getTime() <= Date.now()) {
      return NextResponse.json({ error: "This invitation has expired or does not exist." }, { status: 404 });
    }

    const flower = FLOWERS.find((item) => item.id === invite.flower_id);
    if (!flower) return NextResponse.json({ error: "This invitation has an unavailable flower." }, { status: 503 });

    let photoUrl: string | null = null;
    if (invite.photo_path) {
      const { data, error: photoError } = await client.storage
        .from("invite-photos")
        .createSignedUrl(invite.photo_path, 15 * 60);
      if (photoError) {
        console.error("Could not create private photo link.", photoError);
        return NextResponse.json({ error: "The invitation photo is temporarily unavailable." }, { status: 503 });
      }
      photoUrl = data.signedUrl;
    }

    let audioUrl: string | null = null;
    if (invite.audio_path) {
      const { data, error: audioError } = await client.storage
        .from("invite-audio")
        .createSignedUrl(invite.audio_path, 15 * 60);
      if (audioError) {
        console.error("Could not create private audio link.", audioError);
        return NextResponse.json({ error: "The invitation music is temporarily unavailable." }, { status: 503 });
      }
      audioUrl = data.signedUrl;
    }

    return NextResponse.json(
      {
        invite: {
          template: invite.template,
          receiverName: invite.receiver_name,
          senderName: invite.sender_name,
          message: invite.message,
          photoUrl,
          photoShape: invite.photo_shape,
          flower,
          audioUrl,
          youtubeVideoId: invite.youtube_video_id,
          songTitle: invite.youtube_title,
          songStartSeconds: invite.song_start_seconds,
          songEndSeconds: invite.song_end_seconds,
          songLengthSeconds: invite.song_length_seconds,
          dateMode: invite.date_mode,
          proposedAt: invite.proposed_at,
        },
      },
      { headers: { "Cache-Control": "no-store" } },
    );
  } catch (error) {
    console.error("Invitation lookup failed.", error);
    return NextResponse.json({ error: "This invitation is temporarily unavailable." }, { status: 503 });
  }
}

export async function POST(request: NextRequest, context: RouteContext) {
  const { token } = await context.params;
  if (!/^[A-Za-z0-9_-]{40,60}$/.test(token)) {
    return NextResponse.json({ error: "This invitation link is invalid." }, { status: 404 });
  }

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Enter your answer before sending." }, { status: 400 });
  }
  const parsed = replySchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: "Check your answer and try again." }, { status: 400 });
  }

  try {
    if (!(await allowRate(`reply-ip:${requestAddressKey(request)}`, 10, 3600))) {
      return NextResponse.json({ error: "Too many replies from this connection. Try again later." }, { status: 429 });
    }

    const client = getAdminClient();
    const { data: invite, error: inviteError } = await client
      .from("invites")
      .select("id, template, sender_email, sender_name, receiver_name, date_mode, proposed_at, expires_at")
      .eq("token_hash", hashToken(token))
      .maybeSingle();
    if (inviteError) {
      console.error("Could not verify invitation before reply.", inviteError);
      return NextResponse.json({ error: "Your reply could not be sent right now." }, { status: 503 });
    }
    if (!invite || new Date(invite.expires_at).getTime() <= Date.now()) {
      return NextResponse.json({ error: "This invitation has expired or does not exist." }, { status: 404 });
    }
    if (invite.template === "note") {
      if (parsed.data.answer !== "note" || !parsed.data.note?.trim() || parsed.data.freeTime) {
        return NextResponse.json({ error: "Write a reply to this note before sending it." }, { status: 400 });
      }
    } else {
      if (parsed.data.answer === "note") {
        return NextResponse.json({ error: "This invitation needs a Yes or No answer." }, { status: 400 });
      }
      if (invite.date_mode === "receiver" && parsed.data.answer === "yes" && !parsed.data.freeTime) {
        return NextResponse.json({ error: "Choose a free time before sending Yes." }, { status: 400 });
      }
      if (invite.date_mode !== "receiver" && parsed.data.freeTime) {
        return NextResponse.json({ error: "This invitation does not ask you to choose a time." }, { status: 400 });
      }
    }

    const { data: existing, error: lookupError } = await client
      .from("invitation_replies")
      .select("id, answer, free_time, note, notification_sent_at")
      .eq("invite_id", invite.id)
      .maybeSingle();
    if (lookupError) {
      console.error("Could not check for an existing reply.", lookupError);
      return NextResponse.json({ error: "Your reply could not be sent right now." }, { status: 503 });
    }
    if (existing && (existing.answer !== parsed.data.answer ||
        existing.free_time !== parsed.data.freeTime ||
        existing.note !== parsed.data.note)) {
      return NextResponse.json({ error: "A reply has already been sent for this invitation." }, { status: 409 });
    }

    let reply = existing;
    if (!reply) {
      const { data, error } = await client
        .from("invitation_replies")
        .insert({
          invite_id: invite.id,
          answer: parsed.data.answer,
          free_time: parsed.data.freeTime,
          note: parsed.data.note,
        })
        .select("id, answer, free_time, note, notification_sent_at")
        .single();
      if (error || !data) {
        console.error("Could not save the invitation reply.", error);
        return NextResponse.json({ error: "Your reply could not be saved. Try again." }, { status: 503 });
      }
      reply = data;
    }

    if (!reply.notification_sent_at) {
      const missingEmailConfiguration = missingGmailConfiguration();
      if (missingEmailConfiguration.length) {
        return NextResponse.json({
          error: `Your reply is saved, but email needs ${missingEmailConfiguration.join(" and ")}. Set them in .env.local and restart, or in Vercel Project Settings > Environment Variables and redeploy. Then tap Send again.`,
        }, { status: 503 });
      }
      const emailLimit = await allowOutgoingEmail(request, invite.sender_email);
      if (emailLimit === "address") {
        return NextResponse.json({ error: "The sender’s email address has reached its daily email limit. Your reply is saved; try again tomorrow." }, { status: 429 });
      }
      if (emailLimit === "ip") {
        return NextResponse.json({ error: "This connection has reached its daily email limit. Your reply is saved; try again tomorrow." }, { status: 429 });
      }
      if (emailLimit === "total") {
        return NextResponse.json({ error: "The daily email limit has been reached. Your reply is saved; try again tomorrow." }, { status: 429 });
      }
      const isNoteReply = reply.answer === "note";
      const answerText = reply.answer === "yes" ? "Yes" : "No";
      const timeText = reply.free_time
        ? `Their suggested time: ${new Date(reply.free_time).toLocaleString("en", { dateStyle: "long", timeStyle: "short" })}`
        : "";
      const noteText = reply.note || "";
      try {
        await sendEmail({
          to: invite.sender_email,
          subject: isNoteReply
            ? `${invite.receiver_name} replied to your note`
            : `${invite.receiver_name} replied to your date invitation`,
          text: isNoteReply
            ? `${invite.receiver_name} sent you a reply:\n\n${noteText}`
            : `${invite.receiver_name} replied: ${answerText}.${timeText ? ` ${timeText}` : ""}${noteText ? `\n\nMessage: ${noteText}` : ""}`,
          html: isNoteReply
            ? `<p><strong>${escapeHtml(invite.receiver_name)}</strong> replied to your note:</p><p>${escapeHtml(noteText)}</p>`
            : `<p><strong>${escapeHtml(invite.receiver_name)}</strong> replied to your invitation: <strong>${answerText}</strong>.</p>${timeText ? `<p>${escapeHtml(timeText)}</p>` : ""}${noteText ? `<p>${escapeHtml(noteText)}</p>` : ""}`,
        });
      } catch (emailError) {
        console.error("Could not email the invitation reply.", emailError);
        return NextResponse.json({ error: "Your reply is saved, but Gmail could not notify the sender. Check the Gmail settings and tap Send again to retry." }, { status: 503 });
      }

      const { error: updateError } = await client
        .from("invitation_replies")
        .update({ notification_sent_at: new Date().toISOString() })
        .eq("id", reply.id);
      if (updateError) {
        console.error("Email was sent, but its delivery status could not be recorded.", updateError);
        return NextResponse.json({ error: "Your reply was sent. The sender was notified." }, { status: 200 });
      }
    }

    return NextResponse.json({ ok: true });
  } catch (error) {
    console.error("Reply submission failed.", error);
    return NextResponse.json({ error: "Your reply could not be sent right now." }, { status: 503 });
  }
}
