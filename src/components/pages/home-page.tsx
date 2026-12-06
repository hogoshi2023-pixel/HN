"use client";

import * as React from "react";
import Image from "next/image";
import {
  ArrowRight,
  ChevronRight,
  Shield,
  Flame,
  Layers,
  Building2,
  Palette,
  FlaskConical,
  CheckCircle2,
  Star,
  ShieldCheck,
} from "lucide-react";
import { BrandButton } from "@/components/brand-button";
import { Section, SectionHeading, Eyebrow, SpecRow, Reveal } from "@/components/section";
import { withBasePath } from "@/lib/images";
import { useNav } from "@/lib/nav-store";
import { useT } from "@/lib/i18n";
import {
  company,
  stats,
  specSheet,
  products,
  whyUs,
  applications,
  cases,
  certifications,
  partners,
  coreChips,
} from "@/lib/data";

const PRODUCT_ICONS: Record<string, React.ElementType> = {
  "CAT-01": Shield,
  "CAT-02": Flame,
  "CAT-03": Layers,
  "CAT-04": Building2,
  "CAT-05": Palette,
  "CAT-06": FlaskConical,
};

export function HomePage() {
  const { navigate } = useNav();
  const { t, loc } = useT();
  const heroVideoRef = React.useRef<HTMLVideoElement>(null);

  // 系统开启"减少动态效果"时不自动播放,停留在封面图
  React.useEffect(() => {
    const v = heroVideoRef.current;
    if (!v) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      v.pause();
    }
  }, []);

  return (
    <>
      {/* ───────── HERO — bright, airy, modern ───────── */}
      <section className="relative overflow-hidden bg-background">
        {/* 背景:右上角铜色柔光 + 中心淡出的工业网格 */}
        <div
          className="absolute inset-0"
          style={{
            background:
              "radial-gradient(110% 85% at 88% 0%, color-mix(in oklch, var(--brand) 13%, transparent), transparent 62%)",
          }}
        />
        <div className="absolute inset-0 grid-bg grid-bg-fade text-steel opacity-70" />
        <div className="hairline-brand absolute inset-x-0 top-0 h-px" />

        <div className="relative mx-auto max-w-7xl px-6 pt-8 pb-12 sm:pt-10 sm:pb-14 lg:pt-12 lg:pb-16">
          <div className="grid gap-12 lg:grid-cols-12 lg:items-center lg:gap-10">
            {/* 左:文案 */}
            <div className="lg:col-span-6">
              <Reveal>
                <div className="flex items-center gap-3">
                  <span className="inline-flex shrink-0 items-center whitespace-nowrap rounded-full border border-brand/25 bg-brand-muted px-2 py-0.5 font-mono text-[11px] font-medium tracking-widest text-brand-strong">
                    {t("hero.index")}
                  </span>
                  <span className="hidden h-px w-8 shrink-0 bg-brand/50 sm:block" />
                  <Eyebrow>{t("hero.eyebrow")}</Eyebrow>
                </div>
              </Reveal>

              <Reveal delay={80}>
                <h1 className="mt-3 text-4xl font-bold leading-[1.08] tracking-tight text-foreground balance sm:text-5xl lg:text-[3.25rem] xl:text-[3.6rem]">
                  {t("hero.title1")}{" "}
                  {t("hero.title2")}{" "}
                  <span className="text-brand">{t("hero.titleAccent")}</span>{" "}
                  {t("hero.title3")}
                </h1>
              </Reveal>

              <Reveal delay={160}>
                <p className="mt-5 max-w-xl text-[15px] leading-relaxed text-muted-foreground pretty sm:text-base">
                  {t("hero.desc")}
                </p>
              </Reveal>

              <Reveal delay={240}>
                <div className="mt-8 flex flex-wrap gap-3">
                  <BrandButton size="lg" onClick={() => navigate("contact")}>
                    {t("cta.getQuote")} <ArrowRight className="size-4" />
                  </BrandButton>
                  <BrandButton
                    size="lg"
                    variant="outline"
                    onClick={() => navigate("products")}
                  >
                    {t("cta.browseCatalog")}
                  </BrandButton>
                </div>
              </Reveal>
            </div>

            {/* 右:主视觉 + 悬浮规格卡 */}
            <div className="lg:col-span-6">
              <Reveal delay={260}>
                <div className="relative mx-auto max-w-xl lg:max-w-none">
                  <div className="relative aspect-[5/4] overflow-hidden rounded-2xl border border-border shadow-float">
                    {/* 主视觉:6 秒涂装生产线循环视频,静态图作封面/兜底 */}
                    <video
                      ref={heroVideoRef}
                      className="absolute inset-0 size-full object-cover"
                      src={withBasePath("/videos/hero-coating.mp4")}
                      poster={withBasePath("/images/hero.jpg")}
                      autoPlay
                      muted
                      loop
                      playsInline
                      preload="metadata"
                      aria-label={t("hero.eyebrow")}
                    />
                    <div className="absolute inset-0 bg-gradient-to-tr from-ink/80 via-ink/20 to-transparent" />
                    <div className="absolute left-4 top-4 flex flex-wrap items-center gap-2">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-ink/70 px-3 py-1 font-mono text-[10px] tracking-widest text-white backdrop-blur">
                        <ShieldCheck className="size-3.5 text-brand" /> ISO 9001:2015
                      </span>
                      <span className="rounded-full bg-ink/70 px-3 py-1 font-mono text-[10px] tracking-widest text-white/80 backdrop-blur">
                        CE · REACH · SGS
                      </span>
                    </div>
                  </div>

                  {/* 悬浮规格卡:桌面端压在图片左下角,移动端回到文档流 */}
                  <div className="relative z-10 mx-auto -mt-12 w-[92%] rounded-2xl border border-border bg-card/95 p-4 shadow-float backdrop-blur-md lg:absolute lg:-bottom-10 lg:start-5 lg:mx-0 lg:mt-0 lg:w-[340px]">
                    <div className="flex items-center justify-between border-b border-border/60 pb-2.5">
                      <div className="flex items-center gap-2">
                        <span className="size-2 rounded-full bg-brand animate-pulse" />
                        <span className="font-mono text-[11px] tracking-widest text-muted-foreground">
                          {t("hero.specSheet")}
                        </span>
                      </div>
                      <span className="font-mono text-[10px] text-brand-strong">{t("hero.live")}</span>
                    </div>
                    <div className="mt-0.5">
                      {specSheet.slice(0, 4).map((row) => (
                        <SpecRow key={row.label.en} label={loc(row.label)} value={row.value} />
                      ))}
                    </div>
                    <button
                      onClick={() => navigate("products")}
                      className="group mt-3 flex w-full items-center justify-between rounded-lg border border-brand/30 bg-brand-muted px-4 py-2 text-[13px] font-medium text-brand-strong transition-colors hover:bg-brand/15"
                    >
                      {t("cta.viewFullCatalog")}
                      <ChevronRight className="size-4 transition-transform group-hover:translate-x-0.5" />
                    </button>
                  </div>
                </div>
              </Reveal>
            </div>
          </div>

          {/* 数据条:整行铺开,避免小屏/窄列下副标题折成三行 */}
          <Reveal delay={340}>
            <dl className="mt-10 grid grid-cols-2 gap-x-8 gap-y-8 border-t border-border/80 pt-8 sm:grid-cols-4 lg:mt-12">
              {stats.map((s) => (
                <div
                  key={s.label.en}
                  className="sm:border-l sm:border-border sm:pl-6 sm:first:border-l-0 sm:first:pl-0"
                >
                  <dt
                    dir="auto"
                    className="tnum text-2xl font-bold tracking-tight text-foreground sm:text-[2rem]"
                  >
                    {s.value}
                  </dt>
                  <dd className="mt-1.5 text-[12px] leading-tight text-muted-foreground">
                    {loc(s.label)}
                    <span className="mt-1 block font-mono text-[11px] text-brand-strong">
                      {loc(s.sub)}
                    </span>
                  </dd>
                </div>
              ))}
            </dl>
          </Reveal>
        </div>
      </section>

      {/* ───────── PARTNERS MARQUEE ───────── */}
      <div className="border-y border-border bg-card/50 py-5">
        <div className="mx-auto max-w-7xl px-6">
          <p className="mb-5 text-center font-mono text-[11px] tracking-widest text-muted-foreground uppercase">
            {t("partners.trustedBy")}
          </p>
          <div className="marquee-host relative overflow-hidden mask-fade-x">
            <div className="flex w-max animate-marquee gap-14">
              {[...partners, ...partners, ...partners].map((p, i) => (
                <span
                  key={i}
                  className="font-mono text-base font-bold tracking-[0.2em] text-muted-foreground/75 transition-colors hover:text-brand"
                >
                  {loc(p)}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* ───────── CORE BUSINESS ───────── */}
      <Section>
        <div className="grid gap-10 lg:grid-cols-12 lg:items-start">
          <div className="lg:col-span-5">
            <SectionHeading
              index={t("core.index")}
              eyebrow={t("core.eyebrow")}
              title={t("core.title")}
            />
          </div>
          <div className="lg:col-span-7">
            <p className="text-[15px] leading-relaxed text-muted-foreground pretty">
              {loc(company.description)}
            </p>
            <div className="mt-6 flex flex-wrap gap-2">
              {coreChips.map((c) => (
                <span
                  key={c.en}
                  className="inline-flex items-center gap-1.5 rounded-full border border-border bg-card px-3 py-1.5 text-[12px] text-muted-foreground transition-colors hover:border-brand/40 hover:text-foreground"
                >
                  <CheckCircle2 className="size-3.5 text-brand" />
                  {loc(c)}
                </span>
              ))}
            </div>
          </div>
        </div>
      </Section>

      {/* ───────── PRODUCT CATEGORIES ───────── */}
      <Section className="bg-card/40 border-y border-border">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <SectionHeading
            index={t("pcat.index")}
            eyebrow={t("pcat.eyebrow")}
            title={t("pcat.title")}
          />
          <BrandButton variant="outline" onClick={() => navigate("products")}>
            {t("cta.viewAllCatalog")} <ArrowRight className="size-4" />
          </BrandButton>
        </div>

        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {products.map((p, i) => {
            const Icon = PRODUCT_ICONS[p.code] ?? Shield;
            return (
              <Reveal key={p.code} delay={i * 60}>
                <button
                  onClick={() => navigate("products", p.code)}
                  className="card-surface group relative flex h-full w-full flex-col overflow-hidden text-left"
                >
                  {/* Image header */}
                  <div className="relative aspect-[16/10] overflow-hidden">
                    <Image
                      src={withBasePath(p.image)}
                      alt={loc(p.title)}
                      fill
                      sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
                      className="object-cover transition-transform duration-700 ease-out group-hover:scale-105"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-ink/45 via-transparent to-transparent" />
                    <div className="absolute left-3 top-3 flex items-center gap-2">
                      <span className="rounded-full bg-ink/70 px-2.5 py-0.5 font-mono text-[10px] tracking-widest text-white backdrop-blur">
                        {p.code}
                      </span>
                    </div>
                    <div className="absolute right-3 top-3 grid size-8 place-items-center rounded-md border border-brand/40 bg-ink/70 text-brand backdrop-blur">
                      <Icon className="size-4" />
                    </div>
                  </div>
                  {/* Body */}
                  <div className="flex flex-1 flex-col p-6">
                    <h3 className="text-lg font-bold tracking-tight text-foreground">
                      {loc(p.title)}
                    </h3>
                    <p className="mt-1.5 text-[13px] leading-relaxed text-muted-foreground">
                      {loc(p.short)}
                    </p>
                    <div className="mt-4 flex items-center gap-1 pt-1 text-[12px] font-medium text-brand-strong">
                      {t("cta.explore")}
                      <ArrowRight className="size-3.5 transition-transform duration-300 group-hover:translate-x-1" />
                    </div>
                  </div>
                </button>
              </Reveal>
            );
          })}
        </div>
      </Section>

      {/* ───────── WHY HONG NGUYEN ───────── */}
      <section className="relative overflow-hidden border-y border-border">
        <div className="absolute inset-0">
          <Image
            src={withBasePath("/images/why-us-bg.jpg")}
            alt=""
            fill
            sizes="100vw"
            className="object-cover opacity-10"
          />
          <div className="absolute inset-0 bg-gradient-to-b from-background via-background/88 to-background" />
        </div>
        <div className="relative mx-auto max-w-7xl px-6 py-10 sm:py-12 lg:py-14">
          <SectionHeading
            index={t("why.index")}
            eyebrow={t("why.eyebrow")}
            title={t("why.title")}
            align="center"
            className="mx-auto"
          />
          <div className="mt-8 grid gap-px overflow-hidden rounded-2xl border border-border bg-border shadow-card sm:grid-cols-2 lg:grid-cols-4">
            {whyUs.map((w) => (
              <div
                key={w.no}
                className="group relative bg-background/92 p-7 backdrop-blur-sm transition-colors hover:bg-card"
              >
                <span className="absolute inset-x-0 top-0 h-0.5 origin-left scale-x-0 bg-brand transition-transform duration-300 group-hover:scale-x-100" />
                <div className="flex items-center justify-between">
                  <span className="font-display text-2xl font-bold text-brand/25 transition-colors duration-300 group-hover:text-brand">
                    {w.no}
                  </span>
                  <span className="size-1.5 rounded-full bg-brand opacity-0 transition-opacity group-hover:opacity-100" />
                </div>
                <h3 className="mt-5 text-[15px] font-bold tracking-tight text-foreground">
                  {loc(w.title)}
                </h3>
                <p className="mt-2 text-[13px] leading-relaxed text-muted-foreground">
                  {loc(w.desc)}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ───────── APPLICATIONS ───────── */}
      <Section className="bg-card/40 border-y border-border">
        <SectionHeading
          index={t("app.index")}
          eyebrow={t("app.eyebrow")}
          title={t("app.title")}
        />
        <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {applications.map((a, i) => (
            <Reveal key={a.code} delay={i * 50}>
              <button
                onClick={() => navigate("solutions")}
                className="group relative block aspect-[4/3] w-full overflow-hidden rounded-2xl border border-border shadow-card transition-all duration-300 hover:border-brand/40 hover:shadow-card-hover"
              >
                <Image
                  src={withBasePath(a.image)}
                  alt={loc(a.title)}
                  fill
                  sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
                  className="object-cover transition-transform duration-700 ease-out group-hover:scale-105"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-ink/85 via-ink/25 to-transparent" />
                <div className="absolute left-4 top-4">
                  <span className="rounded-full bg-ink/70 px-2.5 py-0.5 font-mono text-[10px] tracking-widest text-white backdrop-blur">
                    {a.code}
                  </span>
                </div>
                <div className="absolute bottom-4 left-4 right-4 flex items-end justify-between gap-3">
                  <span className="text-[16px] font-bold leading-tight text-white">
                    {loc(a.title)}
                  </span>
                  <span className="grid size-8 shrink-0 place-items-center rounded-full border border-white/25 bg-white/10 text-white backdrop-blur transition-all duration-300 group-hover:border-brand group-hover:bg-brand">
                    <ChevronRight className="size-4 transition-transform duration-300 group-hover:translate-x-0.5" />
                  </span>
                </div>
              </button>
            </Reveal>
          ))}
        </div>
      </Section>

      {/* ───────── PROJECT CASES ───────── */}
      <Section>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <SectionHeading
            index={t("cases.index")}
            eyebrow={t("cases.eyebrow")}
            title={t("cases.title")}
          />
          <BrandButton variant="outline" onClick={() => navigate("cases")}>
            {t("cta.viewAllCases")} <ArrowRight className="size-4" />
          </BrandButton>
        </div>
        <div className="mt-8 grid gap-6 lg:grid-cols-3">
          {cases.map((c, i) => (
            <Reveal key={c.code} delay={i * 80}>
              <button
                onClick={() => navigate("cases", c.code)}
                className="card-surface group block w-full overflow-hidden text-left"
              >
                <div className="relative aspect-[16/10] overflow-hidden">
                  <Image
                    src={withBasePath(c.image)}
                    alt={loc(c.title)}
                    fill
                    sizes="(max-width: 1024px) 100vw, 33vw"
                    className="object-cover transition-transform duration-700 ease-out group-hover:scale-105"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-ink/70 via-ink/5 to-transparent" />
                  <div className="absolute left-4 top-4 flex items-center gap-2">
                    <span className="rounded-full bg-brand px-2.5 py-0.5 font-mono text-[10px] font-bold tracking-wider text-brand-foreground">
                      {c.code}
                    </span>
                    <span className="rounded-full bg-ink/70 px-2.5 py-0.5 font-mono text-[10px] tracking-wider text-white backdrop-blur">
                      {loc(c.location)} · {c.year}
                    </span>
                  </div>
                </div>
                <div className="p-6">
                  <h3 className="text-[16px] font-bold leading-snug tracking-tight text-foreground">
                    {loc(c.title)}
                  </h3>
                  <p className="mt-2 text-[13px] leading-relaxed text-muted-foreground">
                    {loc(c.summary)}
                  </p>
                  <div className="mt-5 flex flex-wrap gap-x-5 gap-y-1.5 border-t border-border/60 pt-4">
                    {c.metrics.map((m) => (
                      <div key={m.label.en} className="text-[11px]">
                        <span className="text-muted-foreground">{loc(m.label)}: </span>
                        <span dir="auto" className="font-mono font-medium text-foreground">
                          {m.value}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </button>
            </Reveal>
          ))}
        </div>
      </Section>

      {/* ───────── CERTIFICATIONS ───────── */}
      <Section className="border-t border-border bg-card/40">
        <SectionHeading
          index={t("cert.index")}
          eyebrow={t("cert.eyebrow")}
          title={t("cert.title")}
          description={t("cert.desc")}
        />
        <div className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
          {certifications.map((c, i) => (
            <Reveal key={c.code} delay={i * 50}>
              <div className="card-surface flex h-full flex-col items-center justify-center p-6 text-center">
                <div className="grid size-12 place-items-center rounded-full border border-brand/30 bg-brand-muted">
                  <Star className="size-5 text-brand" />
                </div>
                <div className="mt-3.5 font-mono text-[13px] font-bold tracking-wide text-foreground">
                  {c.code}
                </div>
                <div className="mt-1 text-[11px] leading-snug text-muted-foreground">
                  {loc(c.title)}
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      </Section>
    </>
  );
}
