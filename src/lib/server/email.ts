import "server-only";
import nodemailer, { type SendMailOptions } from "nodemailer";
import type { NextRequest } from "next/server";
import { allowRate, keyedHash, requestAddressKey } from "@/lib/server/security";

const EMAIL_PER_ADDRESS_DAILY_LIMIT = 10;
const EMAIL_PER_IP_DAILY_LIMIT = 50;
const EMAIL_TOTAL_DAILY_LIMIT = 400;
const DAILY_RATE_WINDOW_SECONDS = 48 * 60 * 60;

export function missingGmailConfiguration() {
  return [
    !process.env.GMAIL_USER && "GMAIL_USER",
    !process.env.GMAIL_APP_PASSWORD && "GMAIL_APP_PASSWORD",
  ].filter((item): item is string => Boolean(item));
}

export async function allowOutgoingEmail(
  request: NextRequest,
  recipient: string,
): Promise<"address" | "ip" | "total" | null> {
  const day = new Date().toISOString().slice(0, 10);
  if (!(await allowRate(
    `email-address:${keyedHash(recipient)}:${day}`,
    EMAIL_PER_ADDRESS_DAILY_LIMIT,
    DAILY_RATE_WINDOW_SECONDS,
  ))) return "address";
  if (!(await allowRate(
    `email-ip:${requestAddressKey(request)}:${day}`,
    EMAIL_PER_IP_DAILY_LIMIT,
    DAILY_RATE_WINDOW_SECONDS,
  ))) return "ip";
  if (!(await allowRate(
    `email-total:${day}`,
    EMAIL_TOTAL_DAILY_LIMIT,
    DAILY_RATE_WINDOW_SECONDS,
  ))) return "total";
  return null;
}

export async function sendEmail(message: Omit<SendMailOptions, "from">) {
  const user = process.env.GMAIL_USER;
  const appPassword = process.env.GMAIL_APP_PASSWORD?.replace(/\s/g, "");
  if (!user || !appPassword) {
    throw new Error("GMAIL_USER and GMAIL_APP_PASSWORD are required to send email.");
  }

  const transporter = nodemailer.createTransport({
    host: "smtp.gmail.com",
    port: 465,
    secure: true,
    auth: { user, pass: appPassword },
  });
  return transporter.sendMail({
    ...message,
    from: { name: "Little Note", address: user },
  });
}
