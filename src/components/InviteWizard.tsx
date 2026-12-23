"use client";

import Cropper, { type Area } from "react-easy-crop";
import NextImage from "next/image";
import Link from "next/link";
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ChangeEvent,
  type KeyboardEvent as ReactKeyboardEvent,
  type PointerEvent as ReactPointerEvent,
} from "react";
import { FLOWERS, type FlowerId } from "@/lib/flowers";
import { AboutMe } from "@/components/AboutMe";
import { AudioPlayer, type MusicPlayerHandle } from "@/components/AudioPlayer";
import { FlowerLoop, type FlowerLoopHandle } from "@/components/FlowerLoop";
import { InviteArtwork } from "@/components/InviteArtwork";

type SelectedAudio = {
  file: File;
  title: string;
  url: string;
  durationSeconds: number;
};

type DateMode = "sender" | "receiver" | "none";
type InviteTemplate = "date" | "note";
type CropShape = "square" | "portrait" | "story";

const shapeOptions: Array<{ id: CropShape; label: string; ratio: number }> = [
  { id: "square", label: "Square", ratio: 1 },
  { id: "portrait", label: "Portrait 4:5", ratio: 4 / 5 },
  { id: "story", label: "Story 9:16", ratio: 9 / 16 },
];

function formatDuration(seconds: number) {
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

const songLengthOptions = [15, 30, 40] as const;
const acceptedAudioTypes = new Set(["audio/mpeg", "audio/mp3"]);

function formatPreviewDate(value: string) {
  return new Date(value).toLocaleString(undefined, {
    dateStyle: "long",
    timeStyle: "short",
  });
}

async function cropToWebp(source: string, area: Area, rotation: number) {
  const image = new Image();
  image.src = source;
  await new Promise<void>((resolve, reject) => {
    image.onload = () => resolve();
    image.onerror = () => reject(new Error("This photo could not be opened."));
  });

  const radians = (rotation * Math.PI) / 180;
  const rotatedWidth = Math.abs(Math.cos(radians) * image.width) +
    Math.abs(Math.sin(radians) * image.height);
  const rotatedHeight = Math.abs(Math.sin(radians) * image.width) +
    Math.abs(Math.cos(radians) * image.height);
  const rotated = document.createElement("canvas");
  rotated.width = Math.round(rotatedWidth);
  rotated.height = Math.round(rotatedHeight);
  const context = rotated.getContext("2d");
  if (!context) throw new Error("Photo cropping is not supported in this browser.");
  context.translate(rotated.width / 2, rotated.height / 2);
  context.rotate(radians);
  context.drawImage(image, -image.width / 2, -image.height / 2);

  const result = document.createElement("canvas");
  result.width = Math.round(area.width);
  result.height = Math.round(area.height);
  const resultContext = result.getContext("2d");
  if (!resultContext) throw new Error("Photo cropping is not supported in this browser.");
  resultContext.drawImage(
    rotated,
    Math.round(area.x),
    Math.round(area.y),
    Math.round(area.width),
    Math.round(area.height),
    0,
    0,
    result.width,
    result.height,
  );
  return new Promise<Blob>((resolve, reject) => {
    result.toBlob(
      (blob) => blob ? resolve(blob) : reject(new Error("The cropped photo could not be saved.")),
      "image/webp",
      0.9,
    );
  });
}

export function InviteWizard() {
  const previewFlowerRef = useRef<FlowerLoopHandle>(null);
  const previewSongRef = useRef<MusicPlayerHandle>(null);
  const songTimelineRef = useRef<HTMLDivElement>(null);
  const timelineDragOffset = useRef(0);
  const timelineDragging = useRef(false);
  const [step, setStep] = useState(0);
  const [template, setTemplate] = useState<InviteTemplate>("date");
  const [senderName, setSenderName] = useState("");
  const [receiverName, setReceiverName] = useState("");
  const [message, setMessage] = useState("");
  const [flowerId, setFlowerId] = useState<FlowerId>("tulip");
  const [selectedAudio, setSelectedAudio] = useState<SelectedAudio | null>(null);
  const [audioPath, setAudioPath] = useState<string | null>(null);
  const [songStartSeconds, setSongStartSeconds] = useState(0);
  const [songLengthSeconds, setSongLengthSeconds] = useState(30);
  const [songPlayerReady, setSongPlayerReady] = useState(false);
  const [previewSongPlaying, setPreviewSongPlaying] = useState(false);
  const [dateMode, setDateMode] = useState<DateMode>("receiver");
  const [proposedAt, setProposedAt] = useState("");
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [codeSent, setCodeSent] = useState(false);
  const [verified, setVerified] = useState(false);
  const [emailNotice, setEmailNotice] = useState("");
  const [photoSource, setPhotoSource] = useState("");
  const [photoPreview, setPhotoPreview] = useState("");
  const [photoBlob, setPhotoBlob] = useState<Blob | null>(null);
  const [photoPath, setPhotoPath] = useState<string | null>(null);
  const [cropOpen, setCropOpen] = useState(false);
  const [crop, setCrop] = useState({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [rotation, setRotation] = useState(0);
  const [cropShape, setCropShape] = useState<CropShape>("portrait");
  const [croppedArea, setCroppedArea] = useState<Area | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [link, setLink] = useState("");
  const [copied, setCopied] = useState(false);
  const [previewOpened, setPreviewOpened] = useState(false);
  const selectedAudioUrl = selectedAudio?.url;

  useEffect(() => {
    return () => {
      if (selectedAudioUrl) URL.revokeObjectURL(selectedAudioUrl);
    };
  }, [selectedAudioUrl]);

  const selectedFlower = useMemo(
    () => FLOWERS.find((flower) => flower.id === flowerId) || FLOWERS[0],
    [flowerId],
  );
  const visibleSteps = useMemo(
    () => template === "note" ? [0, 1, 2, 3, 5, 6, 7] : [0, 1, 2, 3, 4, 5, 6, 7],
    [template],
  );
  const stepPosition = visibleSteps.indexOf(step);

  const onCropComplete = useCallback((_area: Area, pixels: Area) => {
    setCroppedArea(pixels);
  }, []);

  function choosePhoto(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setError("Choose a JPG, PNG, or WebP photo.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError("Choose a photo smaller than 10 MB.");
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result !== "string") {
        setError("This photo could not be opened.");
        return;
      }
      setPhotoSource(reader.result);
      setCrop({ x: 0, y: 0 });
      setZoom(1);
      setRotation(0);
      setPhotoPath(null);
      setCropOpen(true);
      setError("");
    };
    reader.onerror = () => setError("This photo could not be opened.");
    reader.readAsDataURL(file);
    event.target.value = "";
  }

  async function saveCrop() {
    if (!photoSource || !croppedArea) {
      setError("Move the crop frame over the part of the photo you want.");
      return;
    }
    try {
      const blob = await cropToWebp(photoSource, croppedArea, rotation);
      setPhotoBlob(blob);
      setPhotoPreview(URL.createObjectURL(blob));
      setPhotoPath(null);
      setCropOpen(false);
      setError("");
    } catch (cropError) {
      setError(cropError instanceof Error ? cropError.message : "The photo could not be cropped.");
    }
  }

  function chooseAudio(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    if (
      !file.name.toLowerCase().endsWith(".mp3") ||
      (file.type !== "" && !acceptedAudioTypes.has(file.type))
    ) {
      setError("Choose an MP3 audio file.");
      event.target.value = "";
      return;
    }
    if (file.size === 0 || file.size > 4 * 1024 * 1024) {
      setError("Choose an MP3 smaller than 4 MB.");
      event.target.value = "";
      return;
    }

    const title = file.name.replace(/\.[^.]+$/, "").replace(/[_-]+/g, " ").trim().slice(0, 200);
    setSelectedAudio({
      file,
      title: title || "Uploaded song",
      url: URL.createObjectURL(file),
      durationSeconds: 0,
    });
    setAudioPath(null);
    setSongStartSeconds(0);
    setSongLengthSeconds(30);
    setSongPlayerReady(false);
    setPreviewSongPlaying(false);
    setError("");
    event.target.value = "";
  }

  function handleAudioDuration(duration: number) {
    const durationSeconds = Math.floor(duration);
    if (!Number.isFinite(durationSeconds) || durationSeconds < 15) {
      setSelectedAudio(null);
      setAudioPath(null);
      setSongPlayerReady(false);
      setError("Choose an MP3 that is at least 15 seconds long.");
      return;
    }
    setSelectedAudio((current) => current ? { ...current, durationSeconds } : current);
    setSongLengthSeconds(durationSeconds >= 30 ? 30 : 15);
    setSongStartSeconds(0);
    setSongPlayerReady(true);
    setError("");
  }

  function handleAudioError() {
    setSelectedAudio(null);
    setAudioPath(null);
    setSongPlayerReady(false);
    setSongStartSeconds(0);
    setSongLengthSeconds(30);
    setError("This MP3 could not be played. Try a different audio file.");
  }

  function changeSong() {
    setSelectedAudio(null);
    setAudioPath(null);
    setSongPlayerReady(false);
    setPreviewSongPlaying(false);
    setSongStartSeconds(0);
    setSongLengthSeconds(30);
    setError("");
  }

  function updateSongStartFromPointer(event: ReactPointerEvent<HTMLDivElement>) {
    if (!selectedAudio || !songTimelineRef.current) return;
    const bounds = songTimelineRef.current.getBoundingClientRect();
    const maxStart = Math.max(0, selectedAudio.durationSeconds - songLengthSeconds);
    const secondsPerPixel = selectedAudio.durationSeconds / bounds.width;
    const proposedStart = (event.clientX - bounds.left - timelineDragOffset.current) * secondsPerPixel;
    setSongStartSeconds(Math.round(Math.min(maxStart, Math.max(0, proposedStart))));
  }

  function startTimelineDrag(event: ReactPointerEvent<HTMLDivElement>) {
    if (!selectedAudio) return;
    const bounds = event.currentTarget.getBoundingClientRect();
    const pointerX = event.clientX - bounds.left;
    const clipLeft = (songStartSeconds / selectedAudio.durationSeconds) * bounds.width;
    const clipWidth = (songLengthSeconds / selectedAudio.durationSeconds) * bounds.width;
    timelineDragOffset.current = pointerX >= clipLeft && pointerX <= clipLeft + clipWidth
      ? pointerX - clipLeft
      : clipWidth / 2;
    timelineDragging.current = true;
    event.currentTarget.setPointerCapture(event.pointerId);
    event.currentTarget.focus();
    event.preventDefault();
    updateSongStartFromPointer(event);
    previewSongRef.current?.pause();
  }

  function moveTimelineWindow(event: ReactPointerEvent<HTMLDivElement>) {
    if (timelineDragging.current) updateSongStartFromPointer(event);
  }

  function endTimelineDrag() {
    timelineDragging.current = false;
  }

  function moveTimelineWithKeyboard(event: ReactKeyboardEvent<HTMLDivElement>) {
    if (!selectedAudio) return;
    const maxStart = Math.max(0, selectedAudio.durationSeconds - songLengthSeconds);
    const step = event.shiftKey ? 10 : 1;
    if (event.key === "ArrowLeft") {
      event.preventDefault();
      setSongStartSeconds(Math.max(0, songStartSeconds - step));
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      setSongStartSeconds(Math.min(maxStart, songStartSeconds + step));
    } else if (event.key === "Home") {
      event.preventDefault();
      setSongStartSeconds(0);
    } else if (event.key === "End") {
      event.preventDefault();
      setSongStartSeconds(maxStart);
    }
  }

  async function sendCode() {
    setBusy(true);
    setError("");
    setEmailNotice("");
    try {
      const response = await fetch("/api/sender/send-code", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });
      const result = await response.json() as { message?: string; error?: string };
      if (!response.ok) throw new Error(result.error || "Could not send the verification code.");
      setCodeSent(true);
      setEmailNotice(result.message || "Check your inbox for a verification code.");
    } catch (sendError) {
      setError(sendError instanceof Error ? sendError.message : "Could not send the verification code.");
    } finally {
      setBusy(false);
    }
  }

  async function verifyCode() {
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/sender/verify-code", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, code }),
      });
      const result = await response.json() as { error?: string };
      if (!response.ok) throw new Error(result.error || "That code could not be verified.");
      setVerified(true);
      setEmailNotice("Your email is verified.");
    } catch (verifyError) {
      setError(verifyError instanceof Error ? verifyError.message : "That code could not be verified.");
    } finally {
      setBusy(false);
    }
  }

  async function createInvitation() {
    if (!verified || !selectedAudio || !songPlayerReady) return;
    setBusy(true);
    setError("");
    try {
      let uploadedPhotoPath = photoPath;
      let uploadedAudioPath = audioPath;
      if (!uploadedAudioPath) {
        const formData = new FormData();
        formData.append("audio", selectedAudio.file);
        const upload = await fetch("/api/audio", { method: "POST", body: formData });
        const uploadResult = await upload.json() as { audioPath?: string; error?: string };
        if (!upload.ok || !uploadResult.audioPath) {
          throw new Error(uploadResult.error || "The audio file could not be uploaded.");
        }
        uploadedAudioPath = uploadResult.audioPath;
        setAudioPath(uploadedAudioPath);
      }

      if (photoBlob && !uploadedPhotoPath) {
        const formData = new FormData();
        formData.append("photo", new File([photoBlob], "invite-photo.webp", { type: "image/webp" }));
        const upload = await fetch("/api/photos", { method: "POST", body: formData });
        const uploadResult = await upload.json() as { photoPath?: string; error?: string };
        if (!upload.ok || !uploadResult.photoPath) {
          throw new Error(uploadResult.error || "The photo could not be uploaded.");
        }
        uploadedPhotoPath = uploadResult.photoPath;
        setPhotoPath(uploadedPhotoPath);
      }

      const response = await fetch("/api/invites", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          template,
          senderName,
          receiverName,
          message,
          photoPath: uploadedPhotoPath,
          photoShape: cropShape,
          flowerId,
          audioPath: uploadedAudioPath,
          songTitle: selectedAudio.title,
          songStartSeconds,
          songEndSeconds: songStartSeconds + songLengthSeconds,
          songLengthSeconds,
          dateMode: template === "note" ? "none" : dateMode,
          proposedAt: template === "date" && dateMode === "sender"
            ? new Date(proposedAt).toISOString()
            : null,
        }),
      });
      const result = await response.json() as { link?: string; error?: string };
      if (!response.ok || !result.link) throw new Error(result.error || "The invitation link could not be created.");
      setLink(result.link);
      setStep(8);
    } catch (createError) {
      setError(createError instanceof Error ? createError.message : "The invitation could not be created.");
    } finally {
      setBusy(false);
    }
  }

  function canContinue() {
    if (step === 1 && (!receiverName.trim() || !senderName.trim() || !message.trim())) {
      setError(template === "note"
        ? "Add both names and your note before continuing."
        : "Add both names and a message before continuing.");
      return false;
    }
    if (step === 3 && (!selectedAudio || !songPlayerReady)) {
      setError("Choose an MP3 and wait for it to finish loading.");
      return false;
    }
    if (step === 4 && dateMode === "sender" && !proposedAt) {
      setError("Choose the date and time for your invitation.");
      return false;
    }
    if (step === 5 && !verified) {
      setError("Verify your email before continuing.");
      return false;
    }
    return true;
  }

  function next() {
    setError("");
    if (!canContinue()) return;
    if (stepPosition < visibleSteps.length - 1) {
      const nextStep = visibleSteps[stepPosition + 1];
      if (nextStep === 6) {
        setPreviewOpened(false);
        setPreviewSongPlaying(false);
      }
      setStep(nextStep);
    } else if (step === 7) {
      void createInvitation();
    }
  }

  async function copyLink() {
    try {
      await navigator.clipboard.writeText(link);
      setCopied(true);
    } catch {
      setError("Copy did not work here. Select the link and copy it manually.");
    }
  }

  async function shareLink() {
    if (navigator.share) {
      try {
        await navigator.share({
          title: template === "note" ? "A little note" : "A little date invite",
          text: "I made this for you.",
          url: link,
        });
      } catch (shareError) {
        if (shareError instanceof Error && shareError.name !== "AbortError") {
          setError("Sharing did not work. Copy the link instead.");
        }
      }
    } else {
      await copyLink();
    }
  }

  const stepTitles = [
    "Choose a page",
    "Make it personal",
    "Pick the flowers",
    "Choose a song",
    "Add a date",
    "Verify your email",
    "Preview",
    "Your link",
  ];

  const previewInvite = selectedAudio && selectedAudio.durationSeconds > 0 ? {
    receiverName: receiverName || "your favorite person",
    senderName: senderName || "you",
    message: message || "Your message will appear here.",
    template,
    photoUrl: photoPreview || null,
    photoShape: cropShape,
    flower: selectedFlower,
    songTitle: selectedAudio.title,
    audioUrl: selectedAudio.url,
    youtubeVideoId: null,
    songStartSeconds,
    songEndSeconds: songStartSeconds + songLengthSeconds,
    songLengthSeconds,
    dateMode: template === "note" ? "none" : dateMode,
    proposedAt: template === "date" && dateMode === "sender" && proposedAt
      ? new Date(proposedAt).toISOString()
      : null,
  } : null;

  return (
    <main className="wizard-shell">
      <header className="site-header">
        <Link className="wordmark" href="/" aria-label="Little Note home">
          <span className="wordmark-flower" aria-hidden="true">✿</span>
          <span>little note</span>
        </Link>
        <span className="header-note">notes · stories · date invites</span>
      </header>

      {step < 8 && (
        <section className="wizard-heading">
          <div className="eyebrow">{template === "note" ? "NOTE" : "DATE INVITE"} · STEP {stepPosition + 1} OF {visibleSteps.length}</div>
          <h1>{stepTitles[step]}</h1>
          <p>Send a note, story or date invite to your favourite person.</p>
        </section>
      )}

      {step < 8 && (
        <div className="progress-track" aria-label={`Step ${stepPosition + 1} of ${visibleSteps.length}`}>
          <span style={{ width: `${((stepPosition + 1) / visibleSteps.length) * 100}%` }} />
        </div>
      )}

      <div className="wizard-content">
        {step === 0 && (
          <section className="wizard-card">
            <p className="card-kicker">WHAT ARE YOU MAKING?</p>
            <button
              type="button"
              className={`template-option ${template === "date" ? "selected" : ""}`}
              aria-pressed={template === "date"}
              onClick={() => setTemplate("date")}
            >
              <span className="template-icon">💌</span>
              <span><strong>Date Invite</strong><small>Ask someone special to spend time with you.</small></span>
              {template === "date" && <span className="radio-check" aria-hidden="true">✓</span>}
            </button>
            <div className="template-option unavailable" aria-disabled="true">
              <span className="template-icon">🌼</span>
              <span><strong>Story</strong><small>A personal story with a reply box.</small></span>
              <span className="coming-soon">COMING SOON</span>
            </div>
            <button
              type="button"
              className={`template-option ${template === "note" ? "selected" : ""}`}
              aria-pressed={template === "note"}
              onClick={() => setTemplate("note")}
            >
              <span className="template-icon">🌷</span>
              <span><strong>Note</strong><small>Write something heartfelt with flowers, music and an optional photo.</small></span>
              {template === "note" && <span className="radio-check" aria-hidden="true">✓</span>}
            </button>
            <p className="small-note">Stories are still being prepared. Date Invite and Note are ready to make.</p>
          </section>
        )}

        {step === 1 && (
          <section className="wizard-card">
            <div className="form-grid">
              <label className="field">
                <span>Their name</span>
                <input value={receiverName} onChange={(event) => setReceiverName(event.target.value)} maxLength={60} placeholder="Mim" autoComplete="off" />
              </label>
              <label className="field">
                <span>Your name</span>
                <input value={senderName} onChange={(event) => setSenderName(event.target.value)} maxLength={60} placeholder="Rafi" autoComplete="off" />
              </label>
              <label className="field full">
                <span>{template === "note" ? "Your note" : "Your message"}</span>
                <textarea value={message} onChange={(event) => setMessage(event.target.value)} maxLength={600} rows={5} placeholder={template === "note" ? "Write a note from the heart..." : "Write something from the heart..."} />
                <small className="field-hint">{message.length}/600 characters</small>
              </label>
            </div>
            <div className="photo-editor">
              <div>
                <strong>Add a photo <span>(optional)</span></strong>
                <p>Crop it your way. Your photo is kept private and only shown in this invitation.</p>
              </div>
              <label className="button button-outline photo-upload">
                {photoPreview ? "Change photo" : "Choose photo"}
                <input type="file" accept="image/jpeg,image/png,image/webp" onChange={choosePhoto} />
              </label>
            </div>
            {photoPreview && (
              <div className="saved-photo">
                <NextImage src={photoPreview} alt="Your cropped photo preview" width={144} height={180} unoptimized />
                <button type="button" className="text-button" onClick={() => { setPhotoPreview(""); setPhotoBlob(null); setPhotoPath(null); }}>Remove photo</button>
              </div>
            )}
          </section>
        )}

        {step === 2 && (
          <section className="wizard-card">
            <p className="section-lede">Choose a flower world. Tap a card to preview the animation.</p>
            <div className="flower-picker">
              {FLOWERS.map((flower) => (
                <button
                  type="button"
                  key={flower.id}
                  className={`flower-choice ${flowerId === flower.id ? "active" : ""}`}
                  onClick={() => setFlowerId(flower.id)}
                  aria-pressed={flowerId === flower.id}
                >
                  <NextImage src={flower.thumbnail} alt="" width={240} height={320} unoptimized />
                  <span>{flower.name}</span>
                  {flowerId === flower.id && <i aria-hidden="true">✓</i>}
                </button>
              ))}
            </div>
            <div className="flower-large-preview">
              <FlowerLoop key={selectedFlower.id} flower={selectedFlower} />
              <div className="preview-caption">{selectedFlower.name} · intro then gentle loop</div>
            </div>
          </section>
        )}

        {step === 3 && (
          <section className="wizard-card">
            <p className="section-lede">Choose an MP3 you have permission to use. The invitation plays audio only—no music video is shown.</p>
            <div className="photo-editor">
              <div>
                <strong>Choose audio <span>(MP3, up to 4 MB)</span></strong>
                <p>Only the selected 15, 30, or 40 second part will play and loop.</p>
              </div>
              <label className="button button-outline audio-upload">
                {selectedAudio ? "Change MP3" : "Choose MP3"}
                <input type="file" accept=".mp3,audio/mpeg" onChange={chooseAudio} />
              </label>
            </div>
            {selectedAudio && (
              <div className="song-controls">
                <div className="selected-song-heading">
                  <div>
                    <div className="selected-song-label">Selected audio</div>
                    <strong className="selected-song-title">{selectedAudio.title}</strong>
                  </div>
                  <button type="button" className="text-button change-song-button" onClick={changeSong}>Remove audio</button>
                </div>
                <AudioPlayer
                  ref={previewSongRef}
                  key={selectedAudio.url}
                  src={selectedAudio.url}
                  startSeconds={songStartSeconds}
                  endSeconds={songStartSeconds + songLengthSeconds}
                  onDurationChange={handleAudioDuration}
                  onPlaybackChange={setPreviewSongPlaying}
                  onError={handleAudioError}
                />
                {selectedAudio.durationSeconds === 0 ? (
                  <p className="featured-status" role="status">Loading MP3 details...</p>
                ) : (
                  <>
                    <div className="clip-length-picker" aria-label="Song clip length">
                      <span>Clip length</span>
                      {songLengthOptions.map((length) => (
                        <button
                          type="button"
                          key={length}
                          className={`clip-length-option ${songLengthSeconds === length ? "active" : ""}`}
                          aria-pressed={songLengthSeconds === length}
                          disabled={length > selectedAudio.durationSeconds}
                          onClick={() => {
                            setSongLengthSeconds(length);
                            setSongStartSeconds(Math.min(songStartSeconds, selectedAudio.durationSeconds - length));
                          }}
                        >
                          {length}s
                        </button>
                      ))}
                    </div>
                    <div className="song-clip-timeline">
                      <div
                        ref={songTimelineRef}
                        className="song-timeline-track"
                        role="slider"
                        tabIndex={0}
                        aria-label="Selected song part"
                        aria-orientation="horizontal"
                        aria-valuemin={0}
                        aria-valuemax={Math.max(0, selectedAudio.durationSeconds - songLengthSeconds)}
                        aria-valuenow={songStartSeconds}
                        aria-valuetext={`${formatDuration(songStartSeconds)} to ${formatDuration(songStartSeconds + songLengthSeconds)}`}
                        onPointerDown={startTimelineDrag}
                        onPointerMove={moveTimelineWindow}
                        onPointerUp={endTimelineDrag}
                        onPointerCancel={endTimelineDrag}
                        onKeyDown={moveTimelineWithKeyboard}
                      >
                        <span
                          className="song-timeline-window"
                          style={{
                            left: `${(songStartSeconds / selectedAudio.durationSeconds) * 100}%`,
                            width: `${(songLengthSeconds / selectedAudio.durationSeconds) * 100}%`,
                          }}
                        />
                      </div>
                      <div className="song-timeline-labels">
                        <span>0:00</span>
                        <strong>{formatDuration(songStartSeconds)} to {formatDuration(songStartSeconds + songLengthSeconds)}</strong>
                        <span>{formatDuration(selectedAudio.durationSeconds)}</span>
                      </div>
                    </div>
                    <div className="clip-preview-actions">
                      <button type="button" className="button button-dark" onClick={() => previewSongRef.current?.playClip()} disabled={!songPlayerReady}>
                        Play selected part
                      </button>
                      <button type="button" className="button button-outline" onClick={() => previewSongRef.current?.pause()} disabled={!songPlayerReady}>
                        Pause
                      </button>
                    </div>
                  </>
                )}
                <p className="small-note">The sender-provided MP3 is stored privately and only plays inside this invitation.</p>
              </div>
            )}
          </section>
        )}

        {step === 4 && (
          <section className="wizard-card">
            <p className="section-lede">Pick the kind of invitation you want to send.</p>
            <div className="choice-stack">
              <label className={`choice-card ${dateMode === "sender" ? "selected" : ""}`}>
                <input type="radio" name="date-mode" checked={dateMode === "sender"} onChange={() => setDateMode("sender")} />
                <span><strong>I’ll set the date and time</strong><small>They can accept or say no.</small></span>
              </label>
              <label className={`choice-card ${dateMode === "receiver" ? "selected" : ""}`}>
                <input type="radio" name="date-mode" checked={dateMode === "receiver"} onChange={() => setDateMode("receiver")} />
                <span><strong>They can choose a free time</strong><small>They’ll suggest a time if they say yes.</small></span>
              </label>
              <label className={`choice-card ${dateMode === "none" ? "selected" : ""}`}>
                <input type="radio" name="date-mode" checked={dateMode === "none"} onChange={() => setDateMode("none")} />
                <span><strong>Keep the date open</strong><small>No date or time is required.</small></span>
              </label>
            </div>
            {dateMode === "sender" && (
              <label className="field date-field">
                <span>Your proposed date and time</span>
                <input type="datetime-local" value={proposedAt} onChange={(event) => setProposedAt(event.target.value)} />
              </label>
            )}
          </section>
        )}

        {step === 5 && (
          <section className="wizard-card">
            <div className="verification-intro">
              <span className="verification-icon">✉</span>
              <p>We’ll verify your email so we know where to send their reply. Your email stays private.</p>
            </div>
            <label className="field">
              <span>Your email address</span>
              <input
                type="email"
                value={email}
                onChange={(event) => { setEmail(event.target.value); setVerified(false); setCodeSent(false); }}
                disabled={verified}
                placeholder="you@example.com"
                autoComplete="email"
                required
              />
            </label>
            {!codeSent && !verified && (
              <button type="button" className="button button-dark full-button" onClick={sendCode} disabled={busy || !email}>
                {busy ? "Sending..." : "Email me a code"}
              </button>
            )}
            {codeSent && !verified && (
              <div className="code-entry">
                <label className="field">
                  <span>Six-digit code</span>
                  <input value={code} onChange={(event) => setCode(event.target.value.replace(/\D/g, "").slice(0, 6))} inputMode="numeric" autoComplete="one-time-code" placeholder="000000" />
                </label>
                <button type="button" className="button button-dark full-button" onClick={verifyCode} disabled={busy || code.length !== 6}>
                  {busy ? "Checking..." : "Verify email"}
                </button>
                <button type="button" className="text-button" onClick={sendCode} disabled={busy}>Send a new code</button>
              </div>
            )}
            {verified && <p className="success-message">✓ {emailNotice}</p>}
            {!verified && emailNotice && <p className="success-message">{emailNotice}</p>}
          </section>
        )}

        {step === 6 && (
          <section className="wizard-card preview-step">
            <p className="section-lede">Tap the page to preview the reveal and what your person will see next.</p>
            {previewInvite && (
              <InviteArtwork
                invite={previewInvite}
                started={previewOpened}
                flowerRef={previewFlowerRef}
                songPlayerRef={previewSongRef}
                songPlaying={previewSongPlaying}
                onToggleSong={() => {
                  if (previewSongPlaying) {
                    previewSongRef.current?.pause();
                  } else {
                    previewSongRef.current?.playClip();
                  }
                }}
                onSongPlaybackChange={setPreviewSongPlaying}
                onOpen={() => {
                  setPreviewOpened(true);
                  previewFlowerRef.current?.playFromBeginning();
                  previewSongRef.current?.playClip();
                }}
              >
                {previewOpened && (
                  <section className="reply-panel preview-reply-panel">
                    {previewInvite.template === "note" ? (
                      <>
                        <div className="eyebrow">A LITTLE NOTE</div>
                        <h2>Send a reply?</h2>
                        <p className="suggested-date">Replying is optional. They’ll receive your message by email.</p>
                        <label className="field reply-note-field">
                          <span>Your reply <small>(optional)</small></span>
                          <textarea rows={3} disabled placeholder="Write a little something back..." />
                        </label>
                        <button type="button" className="button button-dark full-button" disabled>Send a reply</button>
                        <button type="button" className="text-button" disabled>Finish without replying</button>
                      </>
                    ) : (
                      <>
                        <div className="eyebrow">A DATE INVITE</div>
                        <h2>Your answer</h2>
                        {previewInvite.dateMode === "sender" && previewInvite.proposedAt && (
                          <p className="suggested-date">They had this in mind: <strong>{formatPreviewDate(previewInvite.proposedAt)}</strong></p>
                        )}
                        {previewInvite.dateMode === "receiver" && (
                          <p className="suggested-date">If you say yes, choose a time that works for you.</p>
                        )}
                        <div className="answer-buttons">
                          <button type="button" className="button button-light" disabled>Yes, I&apos;d love to</button>
                          <button type="button" className="button button-outline" disabled>No, thank you</button>
                        </div>
                        {previewInvite.dateMode === "receiver" && (
                          <label className="field reply-date-field">
                            <span>Pick a day and time</span>
                            <input type="datetime-local" disabled />
                          </label>
                        )}
                        <label className="field reply-note-field">
                          <span>Add a little note <small>(optional)</small></span>
                          <textarea rows={3} disabled placeholder="Write a little something back..." />
                        </label>
                      </>
                    )}
                  </section>
                )}
              </InviteArtwork>
            )}
            <div className="privacy-callout">Your email is not displayed on this page or included in the invitation link.</div>
          </section>
        )}

        {step === 7 && (
          <section className="wizard-card">
            <div className="ready-card">
              <span className="ready-flower">✿</span>
              <h2>One little step left</h2>
              <p>We’ll make your private link. It expires in 30 days, and your person won’t need an account.</p>
              <ul>
                <li>Your email stays private.</li>
                <li>Only the person with the link can open the invite.</li>
                <li>You can share it in Messenger, WhatsApp, or anywhere else.</li>
              </ul>
            </div>
          </section>
        )}

        {step === 8 && (
          <section className="wizard-card link-ready">
            <div className="ready-flower">✿</div>
            <div className="eyebrow">{template === "note" ? "YOUR NOTE IS READY" : "YOUR DATE INVITE IS READY"}</div>
            <h1>Made with care.<br />Ready for them.</h1>
            <p>Your private link expires in 30 days. Send it wherever you like.</p>
            <div className="link-field">
              <input readOnly value={link} aria-label="Your private invitation link" onFocus={(event) => event.target.select()} />
            </div>
            <div className="link-actions">
              <button type="button" className="button button-dark" onClick={copyLink}>{copied ? "Copied!" : "Copy link"}</button>
              <button type="button" className="button button-outline" onClick={shareLink}>Share</button>
              <a className="button button-light" href={link} target="_blank" rel="noreferrer">Preview link</a>
            </div>
            <p className="small-note">When they send a reply, we’ll email it to your verified address.</p>
          </section>
        )}
      </div>

      {error && <div className="error-banner" role="alert">{error}</div>}

      {step < 8 && (
        <footer className="wizard-footer">
          <button
            type="button"
            className="button button-outline"
            onClick={() => {
              setError("");
              if (step === 6) {
                setPreviewOpened(false);
                setPreviewSongPlaying(false);
              }
              setStep(visibleSteps[Math.max(0, stepPosition - 1)]);
            }}
            disabled={stepPosition === 0 || busy}
          >
            Back
          </button>
          <span className="footer-step">{stepPosition + 1} / {visibleSteps.length}</span>
          <button type="button" className="button button-dark" onClick={next} disabled={busy}>
            {busy ? "Working..." : step === 7 ? "Create my link" : "Next"}
            {!busy && <span aria-hidden="true">→</span>}
          </button>
        </footer>
      )}

      <AboutMe />

      {cropOpen && (
        <div className="modal-backdrop" role="presentation">
          <section className="crop-modal" role="dialog" aria-modal="true" aria-labelledby="crop-title">
            <div className="crop-header">
              <div><div className="eyebrow">PHOTO EDITOR</div><h2 id="crop-title">Make it fit just right</h2></div>
              <button type="button" className="icon-button" aria-label="Close photo editor" onClick={() => setCropOpen(false)}>×</button>
            </div>
            <div className={`crop-viewport crop-${cropShape}`}>
              <Cropper
                image={photoSource}
                crop={crop}
                zoom={zoom}
                rotation={rotation}
                aspect={shapeOptions.find((item) => item.id === cropShape)?.ratio || 4 / 5}
                onCropChange={setCrop}
                onZoomChange={setZoom}
                onRotationChange={setRotation}
                onCropComplete={onCropComplete}
              />
            </div>
            <div className="crop-shapes" role="group" aria-label="Photo crop shape">
              {shapeOptions.map((option) => (
                <button type="button" key={option.id} className={cropShape === option.id ? "active" : ""} onClick={() => setCropShape(option.id)}>
                  {option.label}
                </button>
              ))}
            </div>
            <label className="range-field">
              <span>Zoom <strong>{zoom.toFixed(1)}×</strong></span>
              <input type="range" min={1} max={3} step={0.05} value={zoom} onChange={(event) => setZoom(Number(event.target.value))} />
            </label>
            <label className="range-field">
              <span>Rotate <strong>{rotation}°</strong></span>
              <input type="range" min={-180} max={180} step={1} value={rotation} onChange={(event) => setRotation(Number(event.target.value))} />
            </label>
            <div className="crop-footer">
              <span className="small-note">Drag to move · pinch or zoom to resize</span>
              <button type="button" className="button button-dark" onClick={saveCrop}>Use this photo</button>
            </div>
          </section>
        </div>
      )}
    </main>
  );
}
