import { z } from "zod";
import { NextResponse, type NextRequest } from "next/server";
import { isFlowerId } from "@/lib/flowers";
import { getAdminClient } from "@/lib/server/admin";
import { allowRate, hashToken, newOpaqueToken, requestAddressKey } from "@/lib/server/security";
import { getVerifiedSender } from "@/lib/server/session";

const requestSchema = z.object({
  template: z.enum(["date", "note"]),
  senderName: z.string().trim().min(1).max(60),
  receiverName: z.string().trim().min(1).max(60),
  message: z.string().trim().min(1).max(600),
  photoPath: z.string().max(220).nullable(),
  photoShape: z.enum(["square", "portrait", "story"]),
  flowerId: z.string().refine(isFlowerId),
  audioPath: z.string().trim().min(1).max(220),
  songTitle: z.string().trim().min(1).max(200),
  songStartSeconds: z.number().int().min(0).max(86_000),
  songEndSeconds: z.number().int().min(15).max(86_000),
  songLengthSeconds: z.union([z.literal(15), z.literal(30), z.literal(40)]),
  dateMode: z.enum(["sender", "receiver", "none"]),
  proposedAt: z.string().datetime().nullable(),
}).refine(
  (value) => value.template === "note"
    ? value.dateMode === "none" && value.proposedAt === null
    : value.dateMode === "sender" ? Boolean(value.proposedAt) : value.proposedAt === null,
  { message: "Choose a date and time for a sender-set invitation." },
).refine(
  (value) => value.songEndSeconds === value.songStartSeconds + value.songLengthSeconds,
  { message: "The song clip start and end times do not match." },
);

export async function POST(request: NextRequest) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "The invitation details could not be read." }, { status: 400 });
  }
  const parsed = requestSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: "Check the invitation details and try again." }, { status: 400 });
  }

  try {
    const sender = await getVerifiedSender();
    if (!sender) return NextResponse.json({ error: "Verify your email before creating an invite." }, { status: 401 });

    if (!(await allowRate(`create-ip:${requestAddressKey(request)}`, 10, 86_400))) {
      return NextResponse.json({ error: "Too many links from this connection. Try again tomorrow." }, { status: 429 });
    }
    if (!(await allowRate(`create-email:${sender.email}`, 5, 86_400))) {
      return NextResponse.json({ error: "Daily link limit reached for this email address." }, { status: 429 });
    }
    if (parsed.data.photoPath && !parsed.data.photoPath.startsWith(sender.photoPrefix)) {
      return NextResponse.json({ error: "That photo does not belong to this verified sender." }, { status: 400 });
    }
    if (!parsed.data.audioPath.startsWith(sender.audioPrefix)) {
      return NextResponse.json({ error: "That audio file does not belong to this verified sender." }, { status: 400 });
    }

    const baseUrl = process.env.NEXT_PUBLIC_SITE_URL;
    if (!baseUrl) {
      return NextResponse.json({ error: "Set NEXT_PUBLIC_SITE_URL before creating share links." }, { status: 503 });
    }
    let origin: URL;
    try {
      origin = new URL(baseUrl);
    } catch {
      return NextResponse.json({ error: "NEXT_PUBLIC_SITE_URL must be a valid website URL." }, { status: 503 });
    }
    if (!["http:", "https:"].includes(origin.protocol)) {
      return NextResponse.json({ error: "NEXT_PUBLIC_SITE_URL must use HTTP or HTTPS." }, { status: 503 });
    }

    const token = newOpaqueToken();
    const client = getAdminClient();
    const { error } = await client.from("invites").insert({
      token_hash: hashToken(token),
      sender_email: sender.email,
      template: parsed.data.template,
      sender_name: parsed.data.senderName,
      receiver_name: parsed.data.receiverName,
      message: parsed.data.message,
      photo_path: parsed.data.photoPath,
      photo_shape: parsed.data.photoShape,
      flower_id: parsed.data.flowerId,
      youtube_video_id: null,
      audio_path: parsed.data.audioPath,
      youtube_title: parsed.data.songTitle,
      song_start_seconds: parsed.data.songStartSeconds,
      song_end_seconds: parsed.data.songEndSeconds,
      song_length_seconds: parsed.data.songLengthSeconds,
      date_mode: parsed.data.dateMode,
      proposed_at: parsed.data.proposedAt,
      expires_at: new Date(Date.now() + 30 * 24 * 60 * 60_000).toISOString(),
    });
    if (error) {
      console.error("Could not save invitation.", error);
      return NextResponse.json({ error: "Could not create the invitation. Try again." }, { status: 503 });
    }

    return NextResponse.json({ link: new URL(`/invite/${token}`, origin).toString() });
  } catch (error) {
    console.error("Invitation creation failed.", error);
    return NextResponse.json({ error: "Invitation creation is temporarily unavailable." }, { status: 503 });
  }
}
