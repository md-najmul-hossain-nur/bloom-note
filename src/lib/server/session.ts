import "server-only";
import { cookies } from "next/headers";
import { getAdminClient } from "@/lib/server/admin";
import { hashToken, keyedHash } from "@/lib/server/security";

export async function getVerifiedSender() {
  const token = (await cookies()).get("sender-session")?.value;
  if (!token) return null;

  const client = getAdminClient();
  const { data, error } = await client
    .from("sender_sessions")
    .select("sender_email, expires_at")
    .eq("token_hash", hashToken(token))
    .maybeSingle();

  if (error) throw error;
  if (!data || new Date(data.expires_at).getTime() <= Date.now()) return null;

  return {
    email: data.sender_email,
    photoPrefix: `${keyedHash(`photo-owner:${data.sender_email}`)}/`,
    audioPrefix: `${keyedHash(`audio-owner:${data.sender_email}`)}/`,
  };
}
