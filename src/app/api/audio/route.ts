import { randomUUID } from "node:crypto";
import { NextResponse, type NextRequest } from "next/server";
import { getAdminClient } from "@/lib/server/admin";
import { allowRate, requestAddressKey } from "@/lib/server/security";
import { getVerifiedSender } from "@/lib/server/session";

const MAX_UPLOAD_BYTES = 4 * 1024 * 1024;
const ACCEPTED_TYPES = new Set(["audio/mpeg", "audio/mp3"]);

function looksLikeMp3(bytes: Buffer) {
  let offset = 0;
  if (bytes.length >= 10 && bytes.subarray(0, 3).toString("ascii") === "ID3") {
    const tagSize = ((bytes[6] & 0x7f) << 21) |
      ((bytes[7] & 0x7f) << 14) |
      ((bytes[8] & 0x7f) << 7) |
      (bytes[9] & 0x7f);
    offset = 10 + tagSize + ((bytes[5] & 0x10) ? 10 : 0);
  }
  const limit = Math.min(bytes.length - 1, offset + 4096);
  for (let index = offset; index < limit; index += 1) {
    const secondByte = bytes[index + 1];
    if (
      bytes[index] === 0xff &&
      (secondByte & 0xe0) === 0xe0 &&
      (secondByte & 0x06) !== 0 &&
      (secondByte & 0x18) !== 0x08
    ) return true;
  }
  return false;
}

export async function POST(request: NextRequest) {
  try {
    const sender = await getVerifiedSender();
    if (!sender) return NextResponse.json({ error: "Verify your email before uploading audio." }, { status: 401 });
    if (!(await allowRate(`audio-ip:${requestAddressKey(request)}`, 5, 3600))) {
      return NextResponse.json({ error: "Too many audio uploads. Try again later." }, { status: 429 });
    }
    if (!(await allowRate(`audio-email:${sender.email}`, 10, 86_400))) {
      return NextResponse.json({ error: "Daily audio upload limit reached for this email address." }, { status: 429 });
    }

    const form = await request.formData();
    const file = form.get("audio");
    if (
      !(file instanceof File) ||
      !file.name.toLowerCase().endsWith(".mp3") ||
      (file.type !== "" && !ACCEPTED_TYPES.has(file.type)) ||
      file.size === 0 ||
      file.size > MAX_UPLOAD_BYTES
    ) {
      return NextResponse.json({ error: "Choose an MP3 file smaller than 4 MB." }, { status: 400 });
    }

    const bytes = Buffer.from(await file.arrayBuffer());
    if (!looksLikeMp3(bytes)) {
      return NextResponse.json({ error: "That file does not appear to be a valid MP3." }, { status: 400 });
    }

    const path = `${sender.audioPrefix}${randomUUID()}.mp3`;
    const client = getAdminClient();
    const { error } = await client.storage.from("invite-audio").upload(path, bytes, {
      contentType: "audio/mpeg",
      upsert: false,
    });
    if (error) {
      console.error("Audio upload failed.", error);
      return NextResponse.json({ error: "Audio upload failed. Check the Supabase audio bucket configuration and try again." }, { status: 503 });
    }

    return NextResponse.json({ audioPath: path });
  } catch (error) {
    console.error("Audio upload failed.", error);
    return NextResponse.json({ error: "Audio upload is temporarily unavailable." }, { status: 503 });
  }
}
