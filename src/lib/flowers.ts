export type FlowerId =
  | "daisy"
  | "glowing-lilies"
  | "lily"
  | "luminous-peonies"
  | "moonlit-sakura"
  | "opal-tulips"
  | "tulip";

export type Flower = {
  id: FlowerId;
  name: string;
  video: string;
  thumbnail: string;
  loopStart: number;
  motion: "video" | "still-art";
};

export const FLOWERS: Flower[] = [
  {
    id: "daisy",
    name: "Daisy Bouquet",
    video: "/flowers/daisy.mp4",
    thumbnail: "/flowers/daisy.png",
    loopStart: 4,
    motion: "video",
  },
  {
    id: "glowing-lilies",
    name: "Glowing Lilies",
    video: "/flowers/glowing-lilies.mp4",
    thumbnail: "/flowers/glowing-lilies.png",
    loopStart: 4,
    motion: "video",
  },
  {
    id: "lily",
    name: "Lily Bouquet",
    video: "/flowers/lily.mp4",
    thumbnail: "/flowers/lily.png",
    loopStart: 4,
    motion: "video",
  },
  {
    id: "luminous-peonies",
    name: "Luminous Peonies",
    video: "/flowers/luminous-peonies.mp4",
    thumbnail: "/flowers/luminous-peonies.png",
    loopStart: 4,
    motion: "still-art",
  },
  {
    id: "moonlit-sakura",
    name: "Moonlit Sakura",
    video: "/flowers/moonlit-sakura.mp4",
    thumbnail: "/flowers/moonlit-sakura.png",
    loopStart: 4,
    motion: "still-art",
  },
  {
    id: "opal-tulips",
    name: "Opal Tulips",
    video: "/flowers/opal-tulips.mp4",
    thumbnail: "/flowers/opal-tulips.png",
    loopStart: 4,
    motion: "still-art",
  },
  {
    id: "tulip",
    name: "Tulip Bouquet",
    video: "/flowers/tulip.mp4",
    thumbnail: "/flowers/tulip.png",
    loopStart: 4,
    motion: "video",
  },
];

export function isFlowerId(value: unknown): value is FlowerId {
  return typeof value === "string" && FLOWERS.some((flower) => flower.id === value);
}
