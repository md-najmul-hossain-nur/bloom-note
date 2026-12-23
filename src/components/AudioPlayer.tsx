"use client";

import {
  forwardRef,
  useCallback,
  useEffect,
  useImperativeHandle,
  useRef,
} from "react";

export type MusicPlayerHandle = {
  play: () => void;
  pause: () => void;
  playClip: () => void;
};

type Props = {
  src: string;
  startSeconds: number;
  endSeconds: number;
  isOpen?: boolean;
  loop?: boolean;
  onReady?: () => void;
  onDurationChange?: (duration: number) => void;
  onPlaybackChange?: (playing: boolean) => void;
  onError?: () => void;
};

export const AudioPlayer = forwardRef<MusicPlayerHandle, Props>(
  function AudioPlayer({
    src,
    startSeconds,
    endSeconds,
    isOpen = false,
    loop = false,
    onReady,
    onDurationChange,
    onPlaybackChange,
    onError,
  }, ref) {
    const audioRef = useRef<HTMLAudioElement>(null);
    const startRef = useRef(startSeconds);
    const endRef = useRef(endSeconds);
    const loopRef = useRef(loop);
    const onReadyRef = useRef(onReady);
    const onDurationChangeRef = useRef(onDurationChange);
    const onPlaybackChangeRef = useRef(onPlaybackChange);
    const onErrorRef = useRef(onError);
    startRef.current = startSeconds;
    endRef.current = endSeconds;
    loopRef.current = loop;
    onReadyRef.current = onReady;
    onDurationChangeRef.current = onDurationChange;
    onPlaybackChangeRef.current = onPlaybackChange;
    onErrorRef.current = onError;

    const playAudio = useCallback((audio: HTMLAudioElement) => {
      void audio.play().catch(() => onPlaybackChangeRef.current?.(false));
    }, []);

    const playClip = useCallback(() => {
      const audio = audioRef.current;
      if (!audio) return;

      const seekAndPlay = () => {
        audio.currentTime = startRef.current;
        playAudio(audio);
      };

      if (audio.readyState >= HTMLMediaElement.HAVE_METADATA) {
        seekAndPlay();
      } else {
        audio.addEventListener("loadedmetadata", seekAndPlay, { once: true });
      }
    }, [playAudio]);

    useImperativeHandle(ref, () => ({
      play: () => {
        const audio = audioRef.current;
        if (audio) playAudio(audio);
      },
      pause: () => audioRef.current?.pause(),
      playClip,
    }), [playAudio, playClip]);

    useEffect(() => {
      const audio = audioRef.current;
      if (!audio) return;
      audio.pause();
      if (audio.readyState >= HTMLMediaElement.HAVE_METADATA) audio.currentTime = 0;
      return () => {
        audio.pause();
        onPlaybackChangeRef.current?.(false);
      };
    }, [src]);

    useEffect(() => {
      const audio = audioRef.current;
      if (!audio || audio.readyState < HTMLMediaElement.HAVE_METADATA) return;
      audio.pause();
      audio.currentTime = startSeconds;
    }, [startSeconds, endSeconds]);

    useEffect(() => {
      const audio = audioRef.current;
      if (!audio) return;
      if (isOpen) playClip();
      else audio.pause();
    }, [isOpen, playClip]);

    function handleTimeUpdate(audio: HTMLAudioElement) {
      if (audio.currentTime < endRef.current) return;
      if (loopRef.current) {
        audio.currentTime = startRef.current;
        playAudio(audio);
      } else {
        audio.pause();
      }
    }

    return (
      <audio
        ref={audioRef}
        className="audio-player"
        src={src}
        preload="metadata"
        onLoadedMetadata={(event) => {
          onDurationChangeRef.current?.(event.currentTarget.duration);
          onReadyRef.current?.();
        }}
        onPlay={() => onPlaybackChangeRef.current?.(true)}
        onPause={() => onPlaybackChangeRef.current?.(false)}
        onTimeUpdate={(event) => handleTimeUpdate(event.currentTarget)}
        onEnded={() => {
          const audio = audioRef.current;
          if (loopRef.current && audio) playClip();
          else onPlaybackChangeRef.current?.(false);
        }}
        onError={() => {
          onPlaybackChangeRef.current?.(false);
          onErrorRef.current?.();
        }}
      />
    );
  },
);
