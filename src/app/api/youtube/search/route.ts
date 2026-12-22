import { NextResponse, type NextRequest } from "next/server";
import { z } from "zod";
import { allowRate, requestAddressKey } from "@/lib/server/security";

const searchSchema = z.string().trim().min(2).max(100);
const youtubeCacheSeconds = 7 * 24 * 60 * 60;
const featuredSearches = [
  { language: "Bangla", query: "Tahsan" },
  { language: "Bangla", query: "Imran Mahmudul" },
  { language: "Bangla", query: "Pritom Hasan" },
  { language: "Hindi", query: "Arijit Singh" },
  { language: "Hindi", query: "Jubin Nautiyal" },
  { language: "Hindi", query: "Vishal Mishra" },
  { language: "English", query: "Ed Sheeran" },
  { language: "English", query: "Bruno Mars" },
  { language: "English", query: "Taylor Swift" },
] as const;
type FeaturedLanguage = (typeof featuredSearches)[number]["language"];
const mainstreamChannels: Record<FeaturedLanguage, readonly string[]> = {
  Bangla: [
    "t-series bangla", "svf music", "saregama bengali", "saregama bangla", "g series music",
    "cmv", "cinemawala music", "dhruba music", "sangeeta music", "eagle music", "gaan chill",
    "tahsan", "imran mahmudul", "pritom hasan",
  ],
  Hindi: [
    "t-series", "zee music company", "sony music india", "saregama music", "tips official",
    "yrf music", "vyrl originals", "jjust music", "times music", "universal music india",
    "arijit singh", "jubin nautiyal", "vishal mishra",
  ],
  English: [
    "taylor swift", "ed sheeran", "dua lipa", "sabrina carpenter", "olivia rodrigo",
    "billie eilish", "ariana grande", "justin bieber", "bruno mars", "the weeknd",
    "harry styles", "benson boone", "tate mcrae", "gracie abrams", "vevo",
    "atlantic records", "warner records", "republic records", "capitol records",
    "island records", "interscope records", "universal music group",
  ],
};
const localRateLimits = new Map<string, { count: number; resetAt: number }>();
let warnedAboutLocalRateLimit = false;

type YouTubeSearchItem = {
  id?: { videoId?: string };
  snippet?: {
    channelId?: string;
    title?: string;
    channelTitle?: string;
    thumbnails?: { medium?: { url?: string } };
  };
};

type SongCandidate = {
  id: string;
  channelId?: string;
  title: string;
  channel: string;
  thumbnail: string;
  language?: FeaturedLanguage;
};

type YouTubeGroup = {
  language?: FeaturedLanguage;
  candidates: SongCandidate[];
};

class YouTubeApiError extends Error {
  constructor(
    readonly endpoint: "search" | "details" | "channels",
    readonly status: number,
  ) {
    super(`YouTube ${endpoint} returned status ${status}`);
  }
}

function allowLocalSearchRate(key: string, limit: number, windowSeconds: number) {
  const now = Date.now();
  for (const [storedKey, entry] of localRateLimits) {
    if (entry.resetAt <= now) localRateLimits.delete(storedKey);
  }
  const current = localRateLimits.get(key);
  if (!current) {
    localRateLimits.set(key, { count: 1, resetAt: now + windowSeconds * 1000 });
    return true;
  }
  if (current.count >= limit) return false;
  current.count += 1;
  return true;
}

function secondsFromIso8601(value: string | undefined) {
  if (!value) return 0;
  const match = value.match(/^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$/);
  if (!match) return 0;
  return Number(match[1] || 0) * 3600 + Number(match[2] || 0) * 60 + Number(match[3] || 0);
}

function recentSongsPublishedAfter() {
  return new Date(Date.UTC(new Date().getUTCFullYear() - 2, 0, 1)).toISOString();
}

function matchesFeaturedLanguage(language: FeaturedLanguage, audioLanguage: string | undefined, title: string) {
  const expectedCode = language === "Bangla" ? "bn" : language === "Hindi" ? "hi" : "en";
  const audioCode = audioLanguage?.split("-")[0].toLowerCase();
  if (audioCode) return audioCode === expectedCode;
  if (language !== "English" && /[\u0600-\u0dff]/u.test(title)) return false;
  return true;
}

function isMainstreamChannel(language: FeaturedLanguage, channel: string) {
  const channelName = channel.toLocaleLowerCase();
  return mainstreamChannels[language].some((name) => channelName.includes(name));
}

function decodeHtmlEntities(value: string) {
  const named: Record<string, string> = {
    amp: "&",
    apos: "'",
    gt: ">",
    lt: "<",
    quot: "\"",
  };
  return value.replace(/&(#(?:x[\da-f]+|\d+)|amp|apos|gt|lt|quot);/gi, (entity, code: string) => {
    if (!code.startsWith("#")) return named[code.toLowerCase()] || entity;
    const hexadecimal = code[1]?.toLowerCase() === "x";
    const point = Number.parseInt(code.slice(hexadecimal ? 2 : 1), hexadecimal ? 16 : 10);
    if (!Number.isInteger(point) || point < 0 || point > 0x10ffff || (point >= 0xd800 && point <= 0xdfff)) {
      return entity;
    }
    return String.fromCodePoint(point);
  });
}

async function fetchCandidates(query: string, apiKey: string, language?: FeaturedLanguage): Promise<SongCandidate[]> {
  const searchUrl = new URL("https://www.googleapis.com/youtube/v3/search");
  searchUrl.search = new URLSearchParams({
    part: "snippet",
    type: "video",
    videoEmbeddable: "true",
    maxResults: language ? "5" : "8",
    q: query,
    ...(language ? {
      order: "viewCount",
      publishedAfter: recentSongsPublishedAfter(),
      videoCategoryId: "10",
      relevanceLanguage: language === "Bangla" ? "bn" : language === "Hindi" ? "hi" : "en",
    } : {}),
    key: apiKey,
  }).toString();
  const response = await fetch(searchUrl, { next: { revalidate: youtubeCacheSeconds } });
  if (!response.ok) throw new YouTubeApiError("search", response.status);

  const data = await response.json() as { items?: YouTubeSearchItem[] };
  return (data.items || []).flatMap((item) => {
    const id = item.id?.videoId;
    if (!id) return [];
    return [{
      id,
      channelId: item.snippet?.channelId,
      title: decodeHtmlEntities(item.snippet?.title || "Untitled video"),
      channel: decodeHtmlEntities(item.snippet?.channelTitle || "YouTube"),
      thumbnail: item.snippet?.thumbnails?.medium?.url || "",
      ...(language ? { language } : {}),
    }];
  });
}

async function fetchSongs(groups: YouTubeGroup[], apiKey: string) {
  const candidates = groups.flatMap((group) => group.candidates);
  const uniqueIds = [...new Set(candidates.map((candidate) => candidate.id))];
  if (!uniqueIds.length) return [];

  const detailsUrl = new URL("https://www.googleapis.com/youtube/v3/videos");
  detailsUrl.search = new URLSearchParams({
    part: "snippet,contentDetails,status,statistics",
    id: uniqueIds.join(","),
    key: apiKey,
  }).toString();
  const detailsResponse = await fetch(detailsUrl, { next: { revalidate: youtubeCacheSeconds } });
  if (!detailsResponse.ok) throw new YouTubeApiError("details", detailsResponse.status);

  const detailData = await detailsResponse.json() as {
    items?: Array<{
      id: string;
      snippet?: { defaultAudioLanguage?: string };
      contentDetails?: { duration?: string };
      status?: { embeddable?: boolean };
      statistics?: { viewCount?: string };
    }>;
  };
  const details = new Map((detailData.items || []).map((item) => [item.id, item]));
  const featured = groups.some((group) => group.language);
  const subscriberCounts = new Map<string, number>();
  const channelIds = [...new Set(candidates
    .map((candidate) => candidate.channelId)
    .filter((channelId): channelId is string => Boolean(channelId)))];
  if (featured && channelIds.length) {
    const channelsUrl = new URL("https://www.googleapis.com/youtube/v3/channels");
    channelsUrl.search = new URLSearchParams({
      part: "statistics",
      id: channelIds.join(","),
      key: apiKey,
    }).toString();
    const channelsResponse = await fetch(channelsUrl, { next: { revalidate: youtubeCacheSeconds } });
    if (!channelsResponse.ok) throw new YouTubeApiError("channels", channelsResponse.status);
    const channelData = await channelsResponse.json() as {
      items?: Array<{ id: string; statistics?: { subscriberCount?: string } }>;
    };
    for (const channel of channelData.items || []) {
      subscriberCounts.set(channel.id, Number.parseInt(channel.statistics?.subscriberCount || "0", 10));
    }
  }

  const seenVideoIds = new Set<string>();
  return groups.flatMap((group) => {
    const groupSongs = group.candidates.flatMap((candidate) => {
      const detail = details.get(candidate.id);
      if (!detail?.status?.embeddable) return [];
      const durationSeconds = secondsFromIso8601(detail.contentDetails?.duration);
      if (durationSeconds < (group.language ? 60 : 15) ||
          (group.language && durationSeconds > 600) ||
          (group.language && (
            !candidate.channelId ||
            (subscriberCounts.get(candidate.channelId) || 0) < 50_000 ||
            Number.parseInt(detail.statistics?.viewCount || "0", 10) < 25_000 ||
            !isMainstreamChannel(group.language, candidate.channel)
          )) ||
          (group.language && (
            !matchesFeaturedLanguage(group.language, detail.snippet?.defaultAudioLanguage, candidate.title) ||
            /#shorts?\b|\b(?:playlist|jukebox|compilation|greatest hits|nonstop)\b/i.test(candidate.title)
          ))) return [];
      return [{
        candidate,
        durationSeconds,
        viewCount: Number.parseInt(detail.statistics?.viewCount || "0", 10),
      }];
    }).sort((left, right) => right.viewCount - left.viewCount);
    const seenTitles = new Set<string>();
    const uniqueSongs = groupSongs.filter((song) => {
      const titleKey = song.candidate.title.toLocaleLowerCase().replace(/\s+/g, " ").trim();
      if (seenVideoIds.has(song.candidate.id) || seenTitles.has(titleKey)) return false;
      seenVideoIds.add(song.candidate.id);
      seenTitles.add(titleKey);
      return true;
    });
    const selectedSongs = group.language ? uniqueSongs.slice(0, 3) : uniqueSongs;
    return selectedSongs.map(({ candidate, durationSeconds }) => ({
      ...candidate,
      ...(group.language ? { language: group.language } : {}),
      durationSeconds,
    }));
  });
}

export async function GET(request: NextRequest) {
  const featured = request.nextUrl.searchParams.get("featured") === "1";
  const query = featured ? null : searchSchema.safeParse(request.nextUrl.searchParams.get("q"));
  if (!featured && (!query || !query.success)) {
    return NextResponse.json({ error: "Enter at least two characters to search." }, { status: 400 });
  }
  const apiKey = process.env.YOUTUBE_DATA_API_KEY;
  if (!apiKey) {
    return NextResponse.json({
      error: "Add YOUTUBE_DATA_API_KEY to .env.local locally or Vercel Project Settings > Environment Variables, then restart or redeploy. Keep it server-only; do not prefix it with NEXT_PUBLIC_.",
    }, { status: 503 });
  }

  try {
    const rateLimitKey = `youtube:${requestAddressKey(request)}`;
    const hasSupabase = Boolean(
      process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.SUPABASE_SERVICE_ROLE_KEY,
    );
    let rateAllowed: boolean;
    if (hasSupabase) {
      rateAllowed = await allowRate(rateLimitKey, 30, 3600);
    } else if (process.env.NODE_ENV === "development") {
      if (!warnedAboutLocalRateLimit) {
        console.warn("Supabase is not configured; YouTube search is using a process-local development rate limit.");
        warnedAboutLocalRateLimit = true;
      }
      rateAllowed = allowLocalSearchRate(rateLimitKey, 30, 3600);
    } else {
      return NextResponse.json({
        error: "Configure NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY to enable production song search rate limiting.",
      }, { status: 503 });
    }

    if (!rateAllowed) {
      return NextResponse.json({ error: "Too many song searches. Try again later." }, { status: 429 });
    }

    const searchGroups: YouTubeGroup[] = featured
      ? await Promise.all(featuredSearches.map(async (item) => ({
        language: item.language,
        candidates: await fetchCandidates(item.query, apiKey, item.language),
      })))
      : [{
        candidates: await fetchCandidates(query?.data || "", apiKey),
      }];
    const groups: YouTubeGroup[] = featured
      ? [...new Set(featuredSearches.map((item) => item.language))].map((language) => ({
        language,
        candidates: searchGroups
          .filter((group) => group.language === language)
          .flatMap((group) => group.candidates),
      }))
      : searchGroups;
    const songs = await fetchSongs(groups, apiKey);
    return NextResponse.json({ songs });
  } catch (error) {
    if (error instanceof YouTubeApiError) {
      console.error(`YouTube ${error.endpoint} failed with status`, error.status);
      return NextResponse.json(
        { error: error.endpoint === "search"
          ? "Song search failed. Try again in a moment."
          : error.endpoint === "details"
            ? "Song details could not be loaded."
            : "Popular music channels could not be checked." },
        { status: 502 },
      );
    }
    console.error("YouTube song search failed.", error);
    return NextResponse.json({ error: "Song search is temporarily unavailable." }, { status: 503 });
  }
}
