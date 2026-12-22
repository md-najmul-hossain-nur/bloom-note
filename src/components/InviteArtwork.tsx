"use client";

import Image from "next/image";
import type { Ref } from "react";
import type { Flower } from "@/lib/flowers";
import { FlowerLoop, type FlowerLoopHandle } from "@/components/FlowerLoop";
import { YouTubePlayer, type YouTubePlayerHandle } from "@/components/YouTubePlayer";

export type InviteArtworkData = {
  template: "date" | "note";
  receiverName: string;
  senderName: string;
  message: string;
  photoUrl: string | null;
  photoShape: "square" | "portrait" | "story";
  flower: Flower;
  youtubeVideoId: string;
  songStartSeconds: number;
  songEndSeconds: number;
  songLengthSeconds: number;
};

type Props = {
  invite: InviteArtworkData;
  started?: boolean;
  autoplaySong?: boolean;
  flowerRef?: Ref<FlowerLoopHandle>;
  songPlayerRef?: Ref<YouTubePlayerHandle>;
};

export function InviteArtwork({
  invite,
  started = true,
  autoplaySong = false,
  flowerRef,
  songPlayerRef,
}: Props) {
  return (
    <div className={`invite-artwork ${started ? "is-started" : ""}`}>
      <FlowerLoop
        ref={flowerRef}
        flower={invite.flower}
        start={started}
        className="artwork-flower"
      />
      <div className="artwork-shade" />
      <div className="artwork-copy">
        <div className="artwork-tag">A little note for {invite.receiverName}</div>
        {invite.photoUrl && (
          <div className={`artwork-photo-wrap photo-${invite.photoShape}`}>
            <Image className="artwork-photo" src={invite.photoUrl} alt="" width={720} height={900} unoptimized />
          </div>
        )}
        <p className="artwork-message">{invite.message}</p>
        {invite.template === "date" && (
          <h2 className="artwork-question">Will you go on a date with me?</h2>
        )}
        <p className="artwork-sender">With care, {invite.senderName}</p>
        <div className="artwork-music">
          <span className="music-disc" aria-hidden="true">♫</span>
          <span> A song picked for you</span>
        </div>
        <YouTubePlayer
          ref={songPlayerRef}
          videoId={invite.youtubeVideoId}
          startSeconds={invite.songStartSeconds}
          endSeconds={invite.songEndSeconds}
          isOpen={started && autoplaySong}
          loop={autoplaySong}
        />
      </div>
      <div className="artwork-bottom">A Little Note, made just for you</div>
    </div>
  );
}
