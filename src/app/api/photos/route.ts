import { randomUUID } from "node:crypto";
import sharp from "sharp";
import { NextResponse, type NextRequest } from "next/server";
import { getAdminClient } from "@/lib/server/admin";
import { allowRate, requestAddressKey } from "@/lib/server/security";
import { getVerifiedSender } from "@/lib/server/session";

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024;
const ACCEPTED_TYPES = new Set(["image/jpeg", "image/png", "image/webp"]);

export async function POST(request: NextRequest) {
  try {
    const sender = await getVerifiedSender();
    if (!sender) return NextResponse.json({ error: "Verify your email before uploading a photo." }, { status: 401 });
    if (!(await allowRate(`photo-ip:${requestAddressKey(request)}`, 8, 3600))) {
      return NextResponse.json({ error: "Too many photo uploads. Try again later." }, { status: 429 });
    }

    const form = await request.formData();
    const file = form.get("photo");
    if (!(file instanceof File) || !ACCEPTED_TYPES.has(file.type) || file.size > MAX_UPLOAD_BYTES) {
      return NextResponse.json({ error: "Choose a JPG, PNG, or WebP photo under 5 MB." }, { status: 400 });
    }

    const input = Buffer.from(await file.arrayBuffer());
    const output = await sharp(input, { limitInputPixels: 40_000_000 })
      .rotate()
      .resize({ width: 2160, height: 3840, fit: "inside", withoutEnlargement: true })
      .webp({ quality: 90 })
      .toBuffer();

    const path = `${sender.photoPrefix}${randomUUID()}.webp`;
    const client = getAdminClient();
    const { error } = await client.storage.from("invite-photos").upload(path, output, {
      contentType: "image/webp",
      upsert: false,
    });
    if (error) {
      console.error("Photo upload failed.", error);
      return NextResponse.json({ error: "Photo upload failed. Try another image." }, { status: 503 });
    }

    return NextResponse.json({ photoPath: path });
  } catch (error) {
    console.error("Photo upload failed.", error);
    return NextResponse.json({ error: "Photo upload is temporarily unavailable." }, { status: 503 });
  }
}
