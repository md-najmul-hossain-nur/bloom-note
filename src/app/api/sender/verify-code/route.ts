import { timingSafeEqual } from "node:crypto";
import { cookies } from "next/headers";
import { z } from "zod";
import { NextResponse, type NextRequest } from "next/server";
import { getAdminClient } from "@/lib/server/admin";
import { hashToken, keyedHash, newOpaqueToken, requestAddressKey, allowRate } from "@/lib/server/security";

const requestSchema = z.object({
  email: z.string().email().max(254),
  code: z.string().regex(/^\d{6}$/),
});

export async function POST(request: NextRequest) {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Enter the six-digit code from your email." }, { status: 400 });
  }
  const parsed = requestSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: "Enter a valid email and six-digit code." }, { status: 400 });
  }

  const email = parsed.data.email.trim().toLowerCase();
  try {
    if (!(await allowRate(`verify-ip:${requestAddressKey(request)}`, 12, 3600))) {
      return NextResponse.json({ error: "Too many attempts. Try again later." }, { status: 429 });
    }

    const client = getAdminClient();
    const { data: record, error } = await client
      .from("sender_email_codes")
      .select("code_hash, expires_at, attempts, consumed_at")
      .eq("sender_email", email)
      .maybeSingle();
    if (error) {
      console.error("Could not read sender verification record.", error);
      return NextResponse.json({ error: "Verification is temporarily unavailable." }, { status: 503 });
    }
    if (
      !record ||
      record.consumed_at ||
      new Date(record.expires_at).getTime() <= Date.now() ||
      record.attempts >= 5
    ) {
      return NextResponse.json({ error: "That code is expired or invalid. Request a new one." }, { status: 400 });
    }

    const expected = Buffer.from(keyedHash(`email-code:${email}:${parsed.data.code}`));
    const actual = Buffer.from(record.code_hash);
    if (expected.length !== actual.length || !timingSafeEqual(expected, actual)) {
      const { error: attemptError } = await client.rpc("record_sender_email_code_attempt", {
        p_sender_email: email,
        p_code_hash: record.code_hash,
      });
      if (attemptError) console.error("Could not record a failed verification attempt.", attemptError);
      return NextResponse.json({ error: "That code is incorrect." }, { status: 400 });
    }

    const { data: consumed, error: consumeError } = await client.rpc("consume_sender_email_code", {
      p_sender_email: email,
      p_code_hash: record.code_hash,
    });
    if (consumeError) {
      console.error("Could not consume sender verification code.", consumeError);
      return NextResponse.json({ error: "Verification is temporarily unavailable." }, { status: 503 });
    }
    if (!consumed) {
      return NextResponse.json({ error: "That code is expired or invalid. Request a new one." }, { status: 400 });
    }

    const token = newOpaqueToken();
    const { error: sessionError } = await client.from("sender_sessions").insert({
      token_hash: hashToken(token),
      sender_email: email,
      expires_at: new Date(Date.now() + 24 * 60 * 60_000).toISOString(),
    });
    if (sessionError) {
      console.error("Could not create verified sender session.", sessionError);
      return NextResponse.json({ error: "Verification is temporarily unavailable." }, { status: 503 });
    }

    const cookieStore = await cookies();
    cookieStore.set("sender-session", token, {
      httpOnly: true,
      secure: process.env.NODE_ENV === "production",
      sameSite: "strict",
      path: "/",
      maxAge: 24 * 60 * 60,
    });
    return NextResponse.json({ ok: true });
  } catch (error) {
    console.error("Sender verification failed.", error);
    return NextResponse.json({ error: "Verification is temporarily unavailable." }, { status: 503 });
  }
}
