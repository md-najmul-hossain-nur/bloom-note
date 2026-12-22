import { ReceiverInvite } from "@/components/ReceiverInvite";

export const instant = false;

export default async function InvitePage({
  params,
}: {
  params: Promise<{ token: string }>;
}) {
  const { token } = await params;
  return <ReceiverInvite token={token} />;
}
