"use client";

import {
  forwardRef,
  useEffect,
  useImperativeHandle,
  useRef,
} from "react";

type PlayerInstance = {
  playVideo(): void;
  pauseVideo(): void;
  seekTo(seconds: number, allowSeekAhead: boolean): void;
  getCurrentTime(): number;
  getPlayerState(): number;
  destroy(): void;
};

type PlayerApi = {
  Player: new (
    element: HTMLElement,
    options: Record<string, unknown>,
  ) => PlayerInstance;
};

declare global {
  interface Window {
    YT?: PlayerApi;
    onYouTubeIframeAPIReady?: () => void;
  }
}

export type YouTubePlayerHandle = {
  play: () => void;
  pause: () => void;
  playClip: () => void;
};

type Props = {
  videoId: string;
  startSeconds: number;
  endSeconds: number;
  isOpen?: boolean;
  loop?: boolean;
  onReady?: () => void;
};

export const YouTubePlayer = forwardRef<YouTubePlayerHandle, Props>(
  function YouTubePlayer({ videoId, startSeconds, endSeconds, isOpen = false, loop = false, onReady }, ref) {
    const containerRef = useRef<HTMLDivElement>(null);
    const playerRef = useRef<PlayerInstance | null>(null);
    const isOpenRef = useRef(isOpen);
    const startRef = useRef(startSeconds);
    const endRef = useRef(endSeconds);
    const loopRef = useRef(loop);
    const onReadyRef = useRef(onReady);
    isOpenRef.current = isOpen;
    startRef.current = startSeconds;
    endRef.current = endSeconds;
    loopRef.current = loop;
    onReadyRef.current = onReady;

    useImperativeHandle(ref, () => ({
      play: () => {
        const player = playerRef.current;
        if (!player) return;
        player.seekTo(startRef.current, true);
        player.playVideo();
      },
      pause: () => playerRef.current?.pauseVideo(),
      playClip: () => {
        const player = playerRef.current;
        if (!player) return;
        player.pauseVideo();
        player.seekTo(startRef.current, true);
        player.playVideo();
      },
    }), []);

    useEffect(() => {
      let cancelled = false;
      const host = containerRef.current;
      let playerInstance: PlayerInstance | null = null;
      const mountPlayer = () => {
        if (cancelled || !window.YT || !host) return;
        const playerElement = document.createElement("div");
        host.replaceChildren(playerElement);
        playerInstance = new window.YT.Player(playerElement, {
          width: "100%",
          height: "100%",
          videoId,
          playerVars: {
            autoplay: 0,
            controls: 1,
            playsinline: 1,
            start: startRef.current,
            rel: 0,
          },
          events: {
            onReady: (event: { target: PlayerInstance }) => {
              if (cancelled) return;
              playerRef.current = event.target;
              onReadyRef.current?.();
              if (isOpenRef.current) {
                event.target.seekTo(startRef.current, true);
                event.target.playVideo();
              }
            },
          },
        });
      };

      if (window.YT?.Player) {
        mountPlayer();
      } else {
        const previousCallback = window.onYouTubeIframeAPIReady;
        window.onYouTubeIframeAPIReady = () => {
          previousCallback?.();
          mountPlayer();
        };
        if (!document.querySelector('script[data-youtube-iframe-api="true"]')) {
          const script = document.createElement("script");
          script.src = "https://www.youtube.com/iframe_api";
          script.async = true;
          script.dataset.youtubeIframeApi = "true";
          document.head.append(script);
        }
      }

      return () => {
        cancelled = true;
        playerInstance?.destroy();
        playerRef.current = null;
        host?.replaceChildren();
      };
    }, [videoId]);

    useEffect(() => {
      if (isOpen) {
        const player = playerRef.current;
        player?.seekTo(startRef.current, true);
        player?.playVideo();
      }
    }, [isOpen]);

    useEffect(() => {
      const player = playerRef.current;
      if (!player) return;
      player.pauseVideo();
      player.seekTo(startSeconds, true);
    }, [startSeconds, endSeconds]);

    useEffect(() => {
      const interval = window.setInterval(() => {
        const player = playerRef.current;
        if (player) {
          const currentTime = player.getCurrentTime();
          const playing = player.getPlayerState() !== 2;
          if (loopRef.current && playing && currentTime < startRef.current) {
            player.seekTo(startRef.current, true);
            player.playVideo();
          } else if (currentTime >= endRef.current) {
            if (loopRef.current && playing) {
              player.seekTo(startRef.current, true);
              player.playVideo();
            } else if (!loopRef.current) {
              player.pauseVideo();
            }
          }
        }
      }, 250);
      return () => window.clearInterval(interval);
    }, []);

    return <div className="youtube-player" ref={containerRef} />;
  },
);
