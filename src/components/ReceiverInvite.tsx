"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { AboutMe } from "@/components/AboutMe";
import { InviteArtwork, type InviteArtworkData } from "@/components/InviteArtwork";
import type { FlowerLoopHandle } from "@/components/FlowerLoop";
import type { YouTubePlayerHandle } from "@/components/YouTubePlayer";

type Props = { token: string };
type ReplyAnswer = "yes" | "no";
type InviteResponse = InviteArtworkData & {
  dateMode: "sender" | "receiver" | "none";
  proposedAt: string | null;
};

function formatDate(value: string) {
  return new Date(value).toLocaleString(undefined, {
    dateStyle: "long",
    timeStyle: "short",
  });
}

export function ReceiverInvite({ token }: Props) {
  const flowerRef = useRef<FlowerLoopHandle>(null);
  const songPlayerRef = useRef<YouTubePlayerHandle>(null);
  const [invite, setInvite] = useState<InviteResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState(false);
  const [answer, setAnswer] = useState<ReplyAnswer | null>(null);
  const [freeTime, setFreeTime] = useState("");
  const [note, setNote] = useState("");
  const [confirmation, setConfirmation] = useState(false);
  const [sent, setSent] = useState(false);
  const [finishedWithoutReply, setFinishedWithoutReply] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    void fetch(`/api/invites/${encodeURIComponent(token)}`, { signal: controller.signal })
      .then(async (response) => {
        const result = await response.json() as { invite?: InviteResponse; error?: string };
        if (!response.ok || !result.invite) throw new Error(result.error || "This invitation could not be opened.");
        setInvite(result.invite);
      })
      .catch((fetchError: unknown) => {
        if (fetchError instanceof Error && fetchError.name !== "AbortError") {
          setError(fetchError.message);
        }
      })
      .finally(() => setLoading(false));
    return () => controller.abort();
  }, [token]);

  function chooseAnswer(value: ReplyAnswer) {
    setAnswer(value);
    setConfirmation(false);
    setError("");
  }

  function openInvite() {
    setOpen(true);
    flowerRef.current?.playFromBeginning();
    songPlayerRef.current?.play();
  }

  function reviewAnswer() {
    if (invite?.template === "note") {
      if (!note.trim()) {
        setError("Write a reply, or finish without replying.");
        return;
      }
      setError("");
      setConfirmation(true);
      return;
    }
    if (!answer) {
      setError("Choose Yes or No first.");
      return;
    }
    if (answer === "yes" && invite?.dateMode === "receiver" && !freeTime) {
      setError("Choose a time that works for you.");
      return;
    }
    setError("");
    setConfirmation(true);
  }

  async function sendReply() {
    if (!invite) return;
    const replyAnswer = invite.template === "note" ? "note" : answer;
    if (!replyAnswer) return;
    setBusy(true);
    setError("");
    try {
      const response = await fetch(`/api/invites/${encodeURIComponent(token)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          answer: replyAnswer,
          freeTime: invite.template === "date" && answer === "yes" && invite.dateMode === "receiver" && freeTime
            ? new Date(freeTime).toISOString()
            : null,
          note: note.trim() || null,
        }),
      });
      const result = await response.json() as { error?: string };
      if (!response.ok) throw new Error(result.error || "Your answer could not be sent.");
      setSent(true);
    } catch (sendError) {
      setError(sendError instanceof Error ? sendError.message : "Your answer could not be sent.");
      setConfirmation(false);
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return <main className="receiver-state"><span className="loading-flower">✿</span><p>Opening your little note...</p></main>;
  }
  if (!invite) {
    return <main className="receiver-state"><span className="loading-flower">♡</span><h1>This note could not be opened</h1><p>{error}</p></main>;
  }
  if (sent) {
    return (
      <main className="receiver-state thanks-state">
        <span className="loading-flower">✿</span>
        <div className="eyebrow">MESSAGE SENT</div>
        <h1>{invite.template === "note" ? <>Your words are<br />on their way.</> : <>Thank you<br />for replying.</>}</h1>
        <p>{invite.template === "note"
          ? `Your reply is on its way to ${invite.senderName}.`
          : `Your answer is on its way to ${invite.senderName}.`}</p>
        <Link className="small-link" href="/">Make a Little Note of your own</Link>
        <AboutMe />
      </main>
    );
  }
  if (finishedWithoutReply) {
    return (
      <main className="receiver-state thanks-state">
        <span className="loading-flower">✿</span>
        <div className="eyebrow">NOTE OPENED</div>
        <h1>Keep this little<br />moment with you.</h1>
        <p>No reply was sent. You can close this page whenever you like.</p>
        <Link className="small-link" href="/">Make a Little Note of your own</Link>
        <AboutMe />
      </main>
    );
  }

  return (
    <main className="receiver-shell">
      <header className="receiver-header">
        <Link className="wordmark" href="/"><span className="wordmark-flower" aria-hidden="true">✿</span><span>little note</span></Link>
      </header>
      <section className="receiver-layout">
        <div className={`receiver-stage ${open ? "opened" : ""}`}>
          <InviteArtwork
            invite={invite}
            started={open}
            autoplaySong
            flowerRef={flowerRef}
            songPlayerRef={songPlayerRef}
          />
          {!open && (
            <button type="button" className="tap-to-open" onClick={openInvite}>
              <span className="tap-heart" aria-hidden="true">✿</span>
              <strong>Tap to open</strong>
              <small>A little note was made just for you</small>
            </button>
          )}
        </div>

        {open && (
          <section className="reply-panel">
            {invite.template === "note" ? (
              confirmation ? (
                <div className="reply-confirm">
                  <span className="ready-flower">♡</span>
                  <div className="eyebrow">JUST CHECKING</div>
                  <h2>Your reply will be sent to {invite.senderName}.</h2>
                  <p>{note.trim()}</p>
                  <p className="privacy-callout">Your reply is private and will only be sent to the person who made this note.</p>
                  <button type="button" className="button button-dark full-button" onClick={sendReply} disabled={busy}>
                    {busy ? "Sending..." : "Send my reply"}
                  </button>
                  <button type="button" className="text-button" onClick={() => setConfirmation(false)} disabled={busy}>Go back</button>
                </div>
              ) : (
                <>
                  <div className="eyebrow">A LITTLE NOTE</div>
                  <h1>Send a reply?</h1>
                  <p className="suggested-date">Replying is optional. Your message will go to {invite.senderName} by email.</p>
                  <label className="field reply-note-field">
                    <span>Your reply <small>(optional)</small></span>
                    <textarea rows={4} maxLength={500} value={note} onChange={(event) => setNote(event.target.value)} placeholder="Write a little something back..." />
                  </label>
                  <button type="button" className="button button-dark full-button" onClick={reviewAnswer}>Review your reply</button>
                  <button type="button" className="text-button" onClick={() => setFinishedWithoutReply(true)}>Finish without replying</button>
                </>
              )
            ) : confirmation ? (
              <div className="reply-confirm">
                <span className="ready-flower">♡</span>
                <div className="eyebrow">JUST CHECKING</div>
                <h2>Your answer will be sent to {invite.senderName}.</h2>
                <p>{answer === "yes" ? "You said yes." : "You said no."}{freeTime && answer === "yes" ? ` Your suggested time is ${formatDate(new Date(freeTime).toISOString())}.` : ""}</p>
                <p className="privacy-callout">Your answer is private and will only be sent to the person who made this invite.</p>
                <button type="button" className="button button-dark full-button" onClick={sendReply} disabled={busy}>
                  {busy ? "Sending..." : "Send my answer"}
                </button>
                <button type="button" className="text-button" onClick={() => setConfirmation(false)} disabled={busy}>Go back</button>
              </div>
            ) : (
              <>
                <div className="eyebrow">A DATE INVITE</div>
                <h1>Your answer</h1>
                {invite.dateMode === "sender" && invite.proposedAt && (
                  <p className="suggested-date">They had this in mind: <strong>{formatDate(invite.proposedAt)}</strong></p>
                )}
                {invite.dateMode === "receiver" && (
                  <p className="suggested-date">If you say yes, choose a time that works for you.</p>
                )}
                <div className="answer-buttons">
                  <button type="button" className={`button ${answer === "yes" ? "button-dark" : "button-light"}`} onClick={() => chooseAnswer("yes")}>Yes, I’d love to</button>
                  <button type="button" className={`button ${answer === "no" ? "button-dark" : "button-outline"}`} onClick={() => chooseAnswer("no")}>No, thank you</button>
                </div>
                {answer === "yes" && invite.dateMode === "receiver" && (
                  <label className="field reply-date-field">
                    <span>Pick a day and time</span>
                    <input type="datetime-local" value={freeTime} onChange={(event) => setFreeTime(event.target.value)} />
                  </label>
                )}
                <label className="field reply-note-field">
                  <span>Add a little note <small>(optional)</small></span>
                  <textarea rows={3} maxLength={500} value={note} onChange={(event) => setNote(event.target.value)} placeholder="Write a little something back..." />
                </label>
                <button type="button" className="button button-dark full-button" onClick={reviewAnswer}>Continue</button>
              </>
            )}
            {error && <div className="error-banner" role="alert">{error}</div>}
          </section>
        )}
      </section>
      <footer className="receiver-footer">A small moment, made with care.</footer>
      <AboutMe />
    </main>
  );
}
