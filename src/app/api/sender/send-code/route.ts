import { randomInt } from "node:crypto";
import { z } from "zod";
import { NextResponse, type NextRequest } from "next/server";
import { getAdminClient } from "@/lib/server/admin";
import { allowRate, keyedHash } from "@/lib/server/security";
import { allowOutgoingEmail, missingGmailConfiguration, sendEmail } from "@/lib/server/email";

const requestSchema = z.object({
  email: z.string().email().max(254),
});

export async function POST(request: NextRequest) {
  const missingConfiguration = [
    ...missingGmailConfiguration(),
    (!process.env.NEXT_PUBLIC_SUPABASE_URL || !process.env.SUPABASE_SERVICE_ROLE_KEY) &&
      "NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY",
    (!process.env.APP_TOKEN_SECRET || process.env.APP_TOKEN_SECRET.length < 32) &&
      "APP_TOKEN_SECRET (32 or more characters)",
  ].filter((item): item is string => Boolean(item));
  if (missingConfiguration.length) {
    const setupLocation = process.env.NODE_ENV === "development"
      ? ".env.local, then restart npm run dev"
      : "Vercel Project Settings > Environment Variables, then redeploy";
    return NextResponse.json(
      { error: `Email verification needs ${missingConfiguration.join(", ")}. Set them in ${setupLocation} and run the Supabase migrations.` },
      { status: 503 },
    );
  }

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Enter a valid email address." }, { status: 400 });
  }
  const parsed = requestSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: "Enter a valid email address." }, { status: 400 });
  }

  const email = parsed.data.email.trim().toLowerCase();
  try {
    if (!(await allowRate(`otp-resend:${keyedHash(email)}`, 1, 60))) {
      return NextResponse.json({ error: "Please wait 60 seconds before requesting another code." }, { status: 429 });
    }
    const emailLimit = await allowOutgoingEmail(request, email);
    if (emailLimit === "address") {
      return NextResponse.json({ error: "This email address has reached its daily email limit. Try again tomorrow." }, { status: 429 });
    }
    if (emailLimit === "ip") {
      return NextResponse.json({ error: "This connection has reached its daily email limit. Try again tomorrow." }, { status: 429 });
    }
    if (emailLimit === "total") {
      return NextResponse.json({ error: "The daily email limit has been reached. Please try again tomorrow." }, { status: 429 });
    }

    const code = String(randomInt(0, 1_000_000)).padStart(6, "0");
    const client = getAdminClient();
    const { error: saveError } = await client.from("sender_email_codes").upsert({
      sender_email: email,
      code_hash: keyedHash(`email-code:${email}:${code}`),
      expires_at: new Date(Date.now() + 10 * 60_000).toISOString(),
      attempts: 0,
      consumed_at: null,
    });
    if (saveError) {
      console.error("Could not save sender email verification code.", saveError);
      return NextResponse.json({ error: "Could not send a code right now. Try again." }, { status: 503 });
    }

    try {
      await sendEmail({
        to: email,
        subject: "Your Little Note verification code",
        text: `Your verification code is ${code}. It expires in 10 minutes.`,
        html: `<p>Your Little Note verification code is <strong>${code}</strong>.</p><p>It expires in 10 minutes. If you did not request it, you can ignore this email.</p>`,
      });
    } catch (emailError) {
      console.error("Gmail could not deliver a sender verification code.", emailError);
      const { error: invalidateError } = await client
        .from("sender_email_codes")
        .update({ consumed_at: new Date().toISOString() })
        .eq("sender_email", email)
        .eq("code_hash", keyedHash(`email-code:${email}:${code}`));
      if (invalidateError) console.error("Could not invalidate an undelivered sender verification code.", invalidateError);
      return NextResponse.json({ error: "Gmail could not send your verification code. Check the Gmail settings and try again in 60 seconds." }, { status: 502 });
    }

    return NextResponse.json({ ok: true, message: "If the address can receive email, a code is on its way." });
  } catch (error) {
    console.error("Sender verification request failed.", error);
    return NextResponse.json({ error: "Verification is temporarily unavailable." }, { status: 503 });
  }
}
