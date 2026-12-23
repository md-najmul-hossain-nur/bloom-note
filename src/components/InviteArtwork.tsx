"use client";

import type { ReactNode, Ref } from "react";
import type { Flower } from "@/lib/flowers";
import { AudioPlayer, type MusicPlayerHandle } from "@/components/AudioPlayer";
import { FlowerLoop, type FlowerLoopHandle } from "@/components/FlowerLoop";
import { YouTubePlayer } from "@/components/YouTubePlayer";

export type InviteArtworkData = {
  template: "date" | "note";
  receiverName: string;
  senderName: string;
  message: string;
  photoUrl: string | null;
  photoShape: "square" | "portrait" | "story";
  flower: Flower;
  songTitle: string;
  audioUrl: string | null;
  youtubeVideoId: string | null;
  songStartSeconds: number;
  songEndSeconds: number;
  songLengthSeconds: number;
};

type Props = {
  invite: InviteArtworkData;
  started?: boolean;
  flowerRef?: Ref<FlowerLoopHandle>;
  songPlayerRef?: Ref<MusicPlayerHandle>;
  songPlaying?: boolean;
  onToggleSong?: () => void;
  onSongPlaybackChange?: (playing: boolean) => void;
  onOpen?: () => void;
  children?: ReactNode;
};

export function InviteArtwork({
  invite,
  started = true,
  flowerRef,
  songPlayerRef,
  songPlaying = false,
  onToggleSong,
  onSongPlaybackChange,
  onOpen,
  children,
}: Props) {
  return (
    <div className="invite-experience">
      <div className="invite-card-wrap">
        <div className={`invite-artwork ${started ? "is-started" : ""}`}>
          <FlowerLoop
            ref={flowerRef}
            flower={invite.flower}
            start={started}
            className="artwork-flower"
          />
          <div className="artwork-shade" />
          <div className="artwork-copy">
            <div className="artwork-top">
              <div className="artwork-tag">A little note for {invite.receiverName}</div>
              <p className="artwork-message">{invite.message}</p>
            </div>
            <div className="artwork-bottom-copy">
              {invite.template === "date" && (
                <h2 className="artwork-question">Will you go on a date with me?</h2>
              )}
              <p className="artwork-sender">With care, {invite.senderName}</p>
            </div>
          </div>
        </div>
        {!started && onOpen && (
          <button type="button" className="tap-to-open" onClick={onOpen}>
            <span className="tap-heart" aria-hidden="true">✿</span>
            <strong>Tap to open</strong>
            <small>A little note was made just for you</small>
          </button>
        )}
      </div>

      <div className="artwork-music-bar">
        <span className="music-disc" aria-hidden="true">♫</span>
        <span className="music-title" title={invite.songTitle}>{invite.songTitle}</span>
        <button
          type="button"
          className="music-toggle"
          onClick={onToggleSong}
          aria-label={`${songPlaying ? "Pause" : "Play"} ${invite.songTitle}`}
        >
          {songPlaying ? "Pause" : "Play"}
        </button>
      </div>

      {invite.audioUrl ? (
        <AudioPlayer
          ref={songPlayerRef}
          src={invite.audioUrl}
          startSeconds={invite.songStartSeconds}
          endSeconds={invite.songEndSeconds}
          isOpen={started}
          loop={started}
          onPlaybackChange={onSongPlaybackChange}
        />
      ) : invite.youtubeVideoId ? (
        <div className="artwork-player-wrap">
          <YouTubePlayer
            ref={songPlayerRef}
            videoId={invite.youtubeVideoId}
            startSeconds={invite.songStartSeconds}
            endSeconds={invite.songEndSeconds}
            isOpen={started}
            loop={started}
            onPlaybackChange={onSongPlaybackChange}
          />
        </div>
      ) : null}

      {started && children && (
        <div className="invite-answer-content">{children}</div>
      )}
    </div>
  );
}
