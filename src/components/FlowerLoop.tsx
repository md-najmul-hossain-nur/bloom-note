"use client";

import { forwardRef, useEffect, useImperativeHandle, useRef } from "react";
import type { Flower } from "@/lib/flowers";

export type FlowerLoopHandle = {
  playFromBeginning: () => void;
};

function playVideo(video: HTMLVideoElement, errorMessage: string) {
  if (!video.paused) return;
  void video.play().catch((error: unknown) => {
    if (error instanceof DOMException && error.name === "AbortError") return;
    console.error(errorMessage, error);
  });
}

type Props = {
  flower: Flower;
  poster?: string;
  start?: boolean;
  className?: string;
};

export const FlowerLoop = forwardRef<FlowerLoopHandle, Props>(
  function FlowerLoop({ flower, poster, start = true, className = "" }, ref) {
    const videoRef = useRef<HTMLVideoElement>(null);

    useImperativeHandle(ref, () => ({
      playFromBeginning: () => {
        const video = videoRef.current;
        if (!video) return;
        video.currentTime = 0;
        playVideo(video, "Could not start the flower animation.");
      },
    }), []);

    useEffect(() => {
      const video = videoRef.current;
      if (!video) return;
      if (!start) {
        video.pause();
        return;
      }
      video.currentTime = 0;
      playVideo(video, "Could not start the flower animation.");
    }, [start]);

    useEffect(() => {
      if (!start) return;
      const resumeWhenVisible = () => {
        const video = videoRef.current;
        if (video && !document.hidden) {
          playVideo(video, "Could not resume the flower animation.");
        }
      };
      document.addEventListener("visibilitychange", resumeWhenVisible);
      return () => document.removeEventListener("visibilitychange", resumeWhenVisible);
    }, [start]);

    function loopFromIntro() {
      const video = videoRef.current;
      if (!video || !start) return;
      video.currentTime = flower.loopStart;
      playVideo(video, "Could not restart the flower loop.");
    }

    return (
      <video
        ref={videoRef}
        className={className}
        src={flower.video}
        poster={poster || flower.thumbnail}
        muted
        playsInline
        preload="metadata"
        onEnded={loopFromIntro}
        aria-label={`${flower.name} animation`}
      />
    );
  },
);
