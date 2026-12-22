import "server-only";
import { createHash, createHmac, randomBytes } from "node:crypto";
import type { NextRequest } from "next/server";
import { getAdminClient } from "@/lib/server/admin";

function appSecret() {
  const secret = process.env.APP_TOKEN_SECRET;
  if (!secret || secret.length < 32) {
    throw new Error("APP_TOKEN_SECRET must be set to a random value of at least 32 characters.");
  }
  return secret;
}

export function newOpaqueToken() {
  return randomBytes(32).toString("base64url");
}

export function hashToken(token: string) {
  return createHash("sha256").update(token).digest("hex");
}

export function keyedHash(value: string) {
  return createHmac("sha256", appSecret()).update(value).digest("hex");
}

export function requestAddressKey(request: NextRequest) {
  const forwarded = request.headers.get("x-forwarded-for");
  const address = forwarded?.split(",")[0]?.trim() || "unknown";
  return keyedHash(`ip:${address}`);
}

export async function allowRate(
  key: string,
  limit: number,
  windowSeconds: number,
) {
  const client = getAdminClient();
  const { data, error } = await client.rpc("consume_rate_limit", {
    p_key: keyedHash(key),
    p_limit: limit,
    p_window_seconds: windowSeconds,
  });
  if (error) throw error;
  return data === true;
}
