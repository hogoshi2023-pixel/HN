"use client";

import * as React from "react";
import { createPortal } from "react-dom";
import Image from "next/image";
import { ChevronLeft, ChevronRight, Maximize2, Palette, Search, X } from "lucide-react";
import { withBasePath } from "@/lib/images";
import { useT } from "@/lib/i18n";
import {
  colourCardSeries,
  colourCardTotal,
  COLOUR_GROUPS,
  type ColourCard,
  type ColourGroup,
  type ColourCardSeriesMeta,
  type TextureCard,
} from "@/lib/colour-cards";
import {
  COLOUR_CARD_MODELS,
  colourCardModelHref,
  colourCardModelNames,
} from "@/lib/colour-card-models";
import { cardMatches, fetchColourCardShard } from "@/lib/colour-card-client";

const PAGE_SIZE: Record<ColourGroup, number> = {
  stone: 60,
  texture: 60,
};

function firstSeriesOf(group: ColourGroup): string {
  return colourCardSeries.find((s) => s.group === group)?.slug ?? colourCardSeries[0].slug;
}

function groupCount(group: ColourGroup): number {
  return colourCardSeries
    .filter((s) => s.group === group)
    .reduce((n, s) => n + s.count, 0);
}

/** Texture swatch — the production texture photo is the data. */
function TextureSwatch({ card, onOpen }: { card: TextureCard; onOpen: () => void }) {
  const { t, loc } = useT();
  const name = loc(card.name);
  const effect = loc(card.effect);
  // unnamed swatches already read "Effect · 07" — don't repeat the effect line
  const showEffect = !name.startsWith(effect);
  return (
    <figure
      role="button"
      tabIndex={0}
      onClick={onOpen}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onOpen();
        }
      }}
      aria-label={`${card.code} ${name} — ${t("cc.zoomHint")}`}
      className="group cursor-zoom-in overflow-hidden rounded-lg border border-border bg-card transition-all hover:border-brand/50 hover:shadow-md"
    >
      <div className="relative aspect-square overflow-hidden bg-muted">
        <Image
          src={withBasePath(card.image)}
          alt={`${card.code} ${name}`}
          fill
          sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 20vw"
          className="object-cover transition-transform duration-500 group-hover:scale-105"
        />
        <span className="absolute left-2 top-2 rounded-full bg-ink/75 px-2 py-0.5 font-mono text-[10px] font-bold tracking-wider text-white backdrop-blur">
          {card.code}
        </span>
        <span className="absolute right-2 top-2 rounded-full bg-ink/60 p-1 text-white opacity-0 transition-opacity group-hover:opacity-100">
          <Maximize2 className="size-3" />
        </span>
      </div>
      <figcaption className="px-2.5 py-2">
        <div className="truncate text-[12.5px] leading-tight text-foreground/90">
          {name}
        </div>
        {showEffect && (
          <div className="mt-0.5 truncate text-[10.5px] text-muted-foreground">{effect}</div>
        )}
      </figcaption>
    </figure>
  );
}

function CardGrid({
  cards,
  onOpen,
}: {
  cards: { card: ColourCard; series?: ColourCardSeriesMeta }[];
  onOpen: (index: number) => void;
}) {
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
      {cards.map(({ card, series }, i) => (
        <TextureSwatch
          key={`${series?.slug ?? ""}-${card.code}`}
          card={card}
          onOpen={() => onOpen(i)}
        />
      ))}
    </div>
  );
}

/**
 * Lightbox — clicking a swatch opens the untouched original photo at its own
 * pixel size, with the code and the models the finish is supplied in.
 */
function ColourCardLightbox({
  item,
  group,
  onClose,
  onPrev,
  onNext,
  hasPrev,
  hasNext,
}: {
  item: { card: ColourCard; series?: ColourCardSeriesMeta } | null;
  group: ColourGroup;
  onClose: () => void;
  onPrev: () => void;
  onNext: () => void;
  hasPrev: boolean;
  hasNext: boolean;
}) {
  const { t, loc, locale } = useT();
  const [mounted, setMounted] = React.useState(false);
  /** false = 1:1 original pixels (default), true = fit the pane */
  const [fit, setFit] = React.useState(false);

  React.useEffect(() => {
    setMounted(true);
  }, []);

  React.useEffect(() => {
    if (!item) return;
    const rtl = locale === "ar";
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      else if (e.key === "ArrowLeft") (rtl ? onNext : onPrev)();
      else if (e.key === "ArrowRight") (rtl ? onPrev : onNext)();
    };
    document.addEventListener("keydown", onKey);
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = prevOverflow;
    };
  }, [item, locale, onClose, onPrev, onNext]);

  if (!item || !mounted) return null;
  const { card, series } = item;
  const link = COLOUR_CARD_MODELS[group];
  const names = colourCardModelNames(link.models);
  const title = loc(card.name);

  // Portalled to <body>: the browser sits inside a .reveal wrapper that keeps
  // a transform, which would otherwise trap position:fixed inside that box.
  return createPortal(
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`${card.code} ${title}`}
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/85 p-3 backdrop-blur-sm sm:p-6"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="relative flex max-h-[92vh] w-full max-w-5xl flex-col overflow-hidden rounded-xl border border-border bg-background shadow-2xl lg:flex-row"
      >
        {/* media — the untouched original photo, shown 1:1 by default */}
        <div className="relative flex min-h-[38vh] flex-1 items-center justify-center overflow-auto overscroll-contain bg-muted p-4">
          <Image
            src={withBasePath(card.imageLarge)}
            alt={`${card.code} ${title}`}
            width={card.w || 800}
            height={card.h || 800}
            unoptimized
            loading="eager"
            className={
              fit
                ? "h-auto max-h-[70vh] w-auto max-w-full object-contain"
                : "h-auto w-auto max-w-none object-contain"
            }
          />

          {/* 1:1 original / fit-to-window */}
          <button
            onClick={() => setFit((f) => !f)}
            aria-label={fit ? t("cc.zoomActual") : t("cc.zoomFit")}
            title={fit ? t("cc.zoomActual") : t("cc.zoomFit")}
            className="absolute end-3 top-3 rounded-md border border-border bg-background/90 px-2.5 py-1.5 text-[11.5px] font-medium text-foreground shadow backdrop-blur transition-colors hover:border-brand hover:text-brand"
          >
            {fit ? t("cc.zoomActual") : t("cc.zoomFit")}
          </button>

          {hasPrev && (
            <button
              onClick={onPrev}
              aria-label={t("cc.prev")}
              className="absolute start-2 top-1/2 -translate-y-1/2 rounded-full border border-border bg-background/90 p-2 text-foreground shadow transition-colors hover:bg-brand hover:text-brand-foreground"
            >
              <ChevronLeft className="size-5 rtl:rotate-180" />
            </button>
          )}
          {hasNext && (
            <button
              onClick={onNext}
              aria-label={t("cc.next")}
              className="absolute end-2 top-1/2 -translate-y-1/2 rounded-full border border-border bg-background/90 p-2 text-foreground shadow transition-colors hover:bg-brand hover:text-brand-foreground"
            >
              <ChevronRight className="size-5 rtl:rotate-180" />
            </button>
          )}
        </div>

        {/* details */}
        <div className="w-full shrink-0 overflow-y-auto border-t border-border p-5 lg:w-80 lg:border-s lg:border-t-0">
          <div className="flex items-start justify-between gap-3">
            <span className="rounded border border-brand/30 bg-brand-muted px-2 py-0.5 font-mono text-[12px] font-bold tracking-wider text-brand-strong">
              {card.code}
            </span>
            <button
              onClick={onClose}
              aria-label={t("cc.close")}
              className="rounded p-1 text-muted-foreground transition-colors hover:bg-accent hover:text-foreground"
            >
              <X className="size-4" />
            </button>
          </div>

          <h3 className="mt-3 text-base font-bold leading-snug text-foreground">
            {title}
          </h3>

          {series && (
            <p className="mt-1 text-[12px] text-muted-foreground">
              <span className="font-mono text-[11px] text-brand">{series.code}</span>
              <span className="mx-1.5 text-border">·</span>
              {loc(series.title)}
            </p>
          )}

          <dl className="mt-4 space-y-2 text-[12.5px]">
            <div className="flex justify-between gap-3">
              <dt className="text-muted-foreground">{t("cc.effect")}</dt>
              <dd className="text-end text-foreground/90">{loc(card.effect)}</dd>
            </div>
            <div className="flex justify-between gap-3">
              <dt className="text-muted-foreground">{t("cc.fullSize")}</dt>
              <dd className="font-mono text-foreground/90">
                {card.w} × {card.h} px
              </dd>
            </div>
            <div className="flex justify-between gap-3">
              <dt className="text-muted-foreground">{t("cc.zoomMode")}</dt>
              <dd className="text-end text-foreground/90">
                {fit ? t("cc.zoomFit") : t("cc.zoomActual")}
              </dd>
            </div>
          </dl>

          <div className="mt-5 border-t border-border/60 pt-4">
            <div className="text-[11px] text-muted-foreground">{t("cc.appliesTo")}</div>
            <div className="mt-2 flex flex-wrap items-center gap-1.5">
              {link.models.length ? (
                link.models.map((m) => (
                  <ModelChip key={m} model={m} locale={locale} names={names} />
                ))
              ) : (
                <span className="text-[11px] text-muted-foreground">
                  {t("cc.customByProject")}
                </span>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>,
    document.body
  );
}

/** A catalogue model code chip — links to the model page. */
function ModelChip({
  model,
  locale,
  names,
}: {
  model: string;
  locale: ReturnType<typeof useT>["locale"];
  names: Record<string, { en: string; zh: string; vi: string; es?: string; ar?: string }>;
}) {
  const { loc } = useT();
  const desc = names[model];
  return (
    <a
      href={colourCardModelHref(locale, model)}
      title={desc ? `${model} — ${loc(desc)}` : model}
      aria-label={`${model}${desc ? ` — ${loc(desc)}` : ""}`}
      className="inline-flex items-center rounded border border-brand/30 bg-brand-muted px-1.5 py-0.5 font-mono text-[10px] font-bold tracking-wider text-brand-strong transition-colors hover:bg-brand hover:text-brand-foreground"
    >
      {model}
    </a>
  );
}

/**
 * Catalogue index — the colour-card classification and the HONG NGUYEN
 * models each category is batched in, listed up front so the visitor sees
 * both without scrolling.
 */
export function ColourCardIndex({ className }: { className?: string }) {
  const { t, loc, locale } = useT();
  return (
    <div className={className}>
      <div className="flex flex-wrap items-center gap-x-6 gap-y-1.5">
        <span className="eyebrow text-[11px] text-brand-strong">
          {t("cc.indexTitle")}
        </span>
        <span className="font-mono text-[10.5px] leading-relaxed tracking-wider text-muted-foreground">
          {t("cc.modelRule")}
        </span>
      </div>

      <div className="mt-3 grid gap-2.5 sm:grid-cols-3">
        {COLOUR_GROUPS.map((g) => {
          const link = COLOUR_CARD_MODELS[g.id];
          const names = colourCardModelNames(link.models);
          return (
            <div
              key={g.id}
              className="rounded-lg border border-border bg-card/70 p-3"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-[10.5px] font-bold tracking-wider text-brand">
                  {g.code}
                </span>
                <span className="font-mono text-[10.5px] text-muted-foreground">
                  {groupCount(g.id)} {t("cc.colours")}
                </span>
              </div>
              <div className="mt-1 text-[13px] font-semibold leading-tight text-foreground">
                {loc(g.label)}
              </div>
              <div className="mt-0.5 text-[11px] leading-snug text-muted-foreground">
                {loc(link.label)}
              </div>
              <div className="mt-2 flex flex-wrap items-center gap-1.5">
                {link.models.length ? (
                  link.models.map((m) => (
                    <ModelChip key={m} model={m} locale={locale} names={names} />
                  ))
                ) : (
                  <span className="rounded border border-border bg-background px-1.5 py-0.5 text-[10px] text-muted-foreground">
                    {t("cc.customByProject")}
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

/**
 * Series table — every series with its code, swatch count and the models it
 * is supplied in. The full classification, one row per series.
 */
export function ColourCardSeriesTable({ className }: { className?: string }) {
  const { t, loc, locale } = useT();
  return (
    <div className={className}>
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 border-b border-border/60 pb-2">
        <h3 className="text-[13.5px] font-semibold text-foreground">
          {t("cc.seriesTable")}
        </h3>
        <span className="font-mono text-[11px] text-muted-foreground">
          {colourCardTotal.toLocaleString("en-US")} {t("cc.colours")}
        </span>
      </div>
      <ul className="divide-y divide-border/50">
        {colourCardSeries.map((s) => {
          const link = COLOUR_CARD_MODELS[s.group];
          const names = colourCardModelNames(link.models);
          return (
            <li
              key={s.slug}
              className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1.5 py-2"
            >
              <span className="min-w-0 text-[12.5px]">
                <span className="font-mono text-[11px] font-bold tracking-wider text-brand">
                  {s.code}
                </span>
                <span className="mx-1.5 text-border">·</span>
                <span className="text-foreground/90">{loc(s.title)}</span>
              </span>
              <span className="flex flex-wrap items-center gap-2">
                <span className="font-mono text-[11px] text-muted-foreground">
                  {s.count}
                </span>
                {link.models.length ? (
                  link.models.map((m) => (
                    <ModelChip key={m} model={m} locale={locale} names={names} />
                  ))
                ) : (
                  <span className="text-[10.5px] text-muted-foreground">
                    {t("cc.customByProject")}
                  </span>
                )}
              </span>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

/**
 * Colour-card browser — the HONG NGUYEN colour library.
 *
 * Two groups (exterior stone-effect / interior texture finishes), fifteen
 * series, 1 200+ swatches. Series data is fetched per series so the first
 * paint stays light.
 */
export function ColourCardBrowser({
  initialGroup = "stone",
  className,
}: {
  initialGroup?: ColourGroup;
  className?: string;
}) {
  const { t, loc, locale } = useT();

  const [group, setGroup] = React.useState<ColourGroup>(initialGroup);
  const [slug, setSlug] = React.useState(() => firstSeriesOf(initialGroup));
  const [cards, setCards] = React.useState<ColourCard[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [query, setQuery] = React.useState("");
  const [hits, setHits] = React.useState<
    { card: ColourCard; series: ColourCardSeriesMeta }[] | null
  >(null);
  const [visible, setVisible] = React.useState(PAGE_SIZE[initialGroup]);
  const [openIdx, setOpenIdx] = React.useState<number | null>(null);

  // close the lightbox whenever the visible list changes underneath it
  React.useEffect(() => {
    setOpenIdx(null);
  }, [group, slug, query]);

  const groupSeries = React.useMemo(
    () => colourCardSeries.filter((s) => s.group === group),
    [group]
  );
  const active = React.useMemo(
    () => colourCardSeries.find((s) => s.slug === slug) ?? groupSeries[0],
    [slug, groupSeries]
  );

  // load the active series
  React.useEffect(() => {
    let alive = true;
    setLoading(true);
    fetchColourCardShard(slug)
      .then((shard) => {
        if (!alive) return;
        setCards(shard.cards);
        setVisible(PAGE_SIZE[group]);
      })
      .catch(() => {
        if (alive) setCards([]);
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [slug, group]);

  // free-text search across the whole group
  React.useEffect(() => {
    const q = query.trim();
    if (!q) {
      setHits(null);
      return;
    }
    let alive = true;
    const timer = setTimeout(async () => {
      const metas = colourCardSeries.filter((s) => s.group === group);
      try {
        const shards = await Promise.all(
          metas.map((m) => fetchColourCardShard(m.slug))
        );
        if (!alive) return;
        const found: { card: ColourCard; series: ColourCardSeriesMeta }[] = [];
        shards.forEach((shard, i) => {
          shard.cards.forEach((card) => {
            if (cardMatches(card, q)) found.push({ card, series: metas[i] });
          });
        });
        setHits(found);
        setVisible(PAGE_SIZE[group]);
      } catch {
        if (alive) setHits([]);
      }
    }, 220);
    return () => {
      alive = false;
      clearTimeout(timer);
    };
  }, [query, group]);

  const changeGroup = (g: ColourGroup) => {
    setGroup(g);
    setSlug(firstSeriesOf(g));
    setQuery("");
    setHits(null);
  };

  const list = hits ?? cards.map((card) => ({ card }));
  const shown = list.slice(0, visible);
  const remaining = list.length - shown.length;

  const activeLink = COLOUR_CARD_MODELS[group];
  const activeModelNames = colourCardModelNames(activeLink.models);

  return (
    <div className={className}>
      {/* Group tabs */}
      <div className="flex flex-wrap gap-2">
        {COLOUR_GROUPS.map((g) => {
          const count = groupCount(g.id);
          const isActive = g.id === group;
          return (
            <button
              key={g.id}
              onClick={() => changeGroup(g.id)}
              aria-pressed={isActive}
              className={
                "flex flex-col items-start gap-0.5 rounded-lg border px-3.5 py-2.5 text-left transition-all " +
                (isActive
                  ? "border-brand bg-brand-muted shadow-md"
                  : "border-border bg-card hover:border-brand/40")
              }
            >
              <span className="flex items-center gap-1.5">
                <Palette
                  className={
                    "size-3.5 " + (isActive ? "text-brand" : "text-muted-foreground")
                  }
                />
                <span className="text-[13.5px] font-semibold leading-tight text-foreground">
                  {loc(g.label)}
                </span>
                <span className="rounded border border-brand/30 bg-brand-muted px-1.5 py-0.5 font-mono text-[9.5px] font-bold tracking-wider text-brand-strong">
                  {g.code}
                </span>
              </span>
              <span className="font-mono text-[10px] tracking-widest text-muted-foreground">
                {count} {t("cc.colours")}
              </span>
            </button>
          );
        })}
      </div>

      {/* Series tabs */}
      {!hits && (
        <div className="mt-5 flex gap-2 overflow-x-auto pb-1 scroll-thin">
          {groupSeries.map((s) => {
            const isActive = s.slug === slug;
            return (
              <button
                key={s.slug}
                onClick={() => {
                  setSlug(s.slug);
                  setVisible(PAGE_SIZE[group]);
                }}
                aria-pressed={isActive}
                className={
                  "shrink-0 rounded-full border px-3.5 py-1.5 text-[12.5px] font-medium transition-colors " +
                  (isActive
                    ? "border-brand bg-brand text-brand-foreground"
                    : "border-border bg-card text-muted-foreground hover:border-brand/40 hover:text-foreground")
                }
              >
                {loc(s.title)}
                <span className="ms-1.5 font-mono text-[10px] opacity-70">
                  {s.code} · {s.count}
                </span>
              </button>
            );
          })}
        </div>
      )}

      {/* Search */}
      <div className="mt-5 flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-2">
        <Search className="size-4 shrink-0 text-muted-foreground" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={t("cc.search")}
          className="w-full bg-transparent text-[13.5px] text-foreground outline-none placeholder:text-muted-foreground"
          aria-label={t("cc.search")}
        />
        {query && (
          <button
            onClick={() => setQuery("")}
            className="shrink-0 rounded p-0.5 text-muted-foreground transition-colors hover:text-foreground"
            aria-label={t("cc.clearSearch")}
          >
            <X className="size-4" />
          </button>
        )}
      </div>

      {/* Series header */}
      {!hits && active && (
        <div className="mt-6 flex flex-wrap items-end justify-between gap-3 border-b border-border/60 pb-3">
          <div>
            <h3 className="text-lg font-bold tracking-tight text-foreground">
              {loc(active.title)}
            </h3>
            <p className="mt-1 max-w-2xl text-[13.5px] leading-relaxed text-muted-foreground">
              {loc(active.desc)}
            </p>
            <div className="mt-2 flex flex-wrap items-center gap-2">
              <span className="text-[11px] text-muted-foreground">
                {t("cc.appliesTo")}
              </span>
              {activeLink.models.length ? (
                activeLink.models.map((m) => (
                  <ModelChip
                    key={m}
                    model={m}
                    locale={locale}
                    names={activeModelNames}
                  />
                ))
              ) : (
                <span className="text-[11px] text-muted-foreground">
                  {t("cc.customByProject")}
                </span>
              )}
            </div>
          </div>
          <span className="rounded-full border border-brand/30 bg-brand-muted px-3 py-1 font-mono text-[11px] font-medium tracking-wider text-brand-strong">
            {active.code} · {active.count} {t("cc.colours")}
          </span>
        </div>
      )}

      {/* Results header */}
      {hits && (
        <div className="mt-6 flex flex-wrap items-end justify-between gap-3 border-b border-border/60 pb-3">
          <h3 className="text-base font-bold tracking-tight text-foreground">
            {t("cc.searchResults")}
          </h3>
          <span className="rounded-full border border-border bg-card px-3 py-1 font-mono text-[11px] text-muted-foreground">
            {hits.length} {t("cc.results")}
          </span>
        </div>
      )}

      {/* Grid */}
      <div className="mt-5">
        {loading && !hits ? (
          <div className="py-12 text-center text-[13px] text-muted-foreground">
            {t("cc.loading")}
          </div>
        ) : shown.length === 0 ? (
          <div className="py-12 text-center text-[13px] text-muted-foreground">
            {t("cc.noResults")}
          </div>
        ) : (
          <CardGrid cards={shown} onOpen={(i) => setOpenIdx(i)} />
        )}
      </div>

      {/* Load more */}
      <div className="mt-7 flex flex-wrap items-center gap-3">
        {remaining > 0 && (
          <button
            onClick={() => setVisible((v) => v + PAGE_SIZE[group])}
            className="inline-flex items-center gap-1.5 rounded-md border border-brand bg-brand-muted px-4 py-2 text-[12.5px] font-medium text-brand transition-colors hover:bg-brand hover:text-brand-foreground"
          >
            {t("cc.loadMore")} ({remaining})
          </button>
        )}
      </div>

      {/* Full-size view */}
      <ColourCardLightbox
        item={openIdx !== null ? (shown[openIdx] ?? null) : null}
        group={group}
        onClose={() => setOpenIdx(null)}
        onPrev={() => setOpenIdx((i) => (i !== null && i > 0 ? i - 1 : i))}
        onNext={() =>
          setOpenIdx((i) => (i !== null && i < shown.length - 1 ? i + 1 : i))
        }
        hasPrev={openIdx !== null && openIdx > 0}
        hasNext={openIdx !== null && openIdx < shown.length - 1}
      />
    </div>
  );
}
