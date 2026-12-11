"use client";

import { withBasePath } from "./images";
import type { ColourCard } from "./colour-cards";

export type ColourCardShard = { slug: string; cards: ColourCard[] };

/** Per-series shards are cached in memory — a visitor browsing several
 *  series never downloads the same file twice. */
const cache = new Map<string, ColourCardShard>();

export async function fetchColourCardShard(slug: string): Promise<ColourCardShard> {
  const hit = cache.get(slug);
  if (hit) return hit;
  const res = await fetch(withBasePath(`/data/colour-cards/${slug}.json`));
  if (!res.ok) throw new Error(`colour card shard ${slug} failed: ${res.status}`);
  const data = (await res.json()) as ColourCardShard;
  cache.set(slug, data);
  return data;
}

/** True when the card matches a free-text query (code, EN/ZH/VI name). */
export function cardMatches(card: ColourCard, needle: string): boolean {
  if (!needle) return true;
  const q = needle.toLowerCase();
  if (card.code.toLowerCase().includes(q)) return true;
  if (card.name.en.toLowerCase().includes(q)) return true;
  if (card.name.zh.toLowerCase().includes(q)) return true;
  if (card.name.vi.toLowerCase().includes(q)) return true;
  return false;
}
