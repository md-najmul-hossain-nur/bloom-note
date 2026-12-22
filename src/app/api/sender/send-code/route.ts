import { Resend } from "resend";
import { randomInt } from "node:crypto";
import { z } from "zod";
import { NextResponse, type NextRequest } from "next/server";
import { getAdminClient } from "@/lib/server/admin";
import { allowRate, keyedHash, requestAddressKey } from "@/lib/server/security";

const requestSchema = z.object({
  email: z.string().email().max(254),
});

export async function POST(request: NextRequest) {
  const resendApiKey = process.env.RESEND_API_KEY;
  const resendFrom = process.env.RESEND_FROM;
  const missingConfiguration = [
    !resendApiKey && "RESEND_API_KEY",
    !resendFrom && "RESEND_FROM",
    (!process.env.NEXT_PUBLIC_SUPABASE_URL || !process.env.SUPABASE_SERVICE_ROLE_KEY) &&
      "NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY",
    (!process.env.APP_TOKEN_SECRET || process.env.APP_TOKEN_SECRET.length < 32) &&
      "APP_TOKEN_SECRET (32 or more characters)",
  ].filter((item): item is string => Boolean(item));
  if (missingConfiguration.length || !resendApiKey || !resendFrom) {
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
    if (!(await allowRate(`otp-ip:${requestAddressKey(request)}`, 8, 3600))) {
      return NextResponse.json({ error: "Too many code requests. Try again later." }, { status: 429 });
    }
    if (!(await allowRate(`otp-email:${keyedHash(email)}`, 3, 3600))) {
      return NextResponse.json({ error: "Too many code requests for this address. Try again later." }, { status: 429 });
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

    const resend = new Resend(resendApiKey);
    const { error: emailError } = await resend.emails.send({
      from: resendFrom,
      to: email,
      subject: "Your Little Note verification code",
      text: `Your verification code is ${code}. It expires in 10 minutes.`,
      html: `<p>Your Little Note verification code is <strong>${code}</strong>.</p><p>It expires in 10 minutes. If you did not request it, you can ignore this email.</p>`,
    });
    if (emailError) {
      console.error("Resend could not deliver a sender verification code.", emailError);
      return NextResponse.json({ error: "Email delivery failed. Check your sender setup and try again." }, { status: 502 });
    }

    return NextResponse.json({ ok: true, message: "If the address can receive email, a code is on its way." });
  } catch (error) {
    console.error("Sender verification request failed.", error);
    return NextResponse.json({ error: "Verification is temporarily unavailable." }, { status: 503 });
  }
}
