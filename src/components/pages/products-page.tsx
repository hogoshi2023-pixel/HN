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
  PackageCheck,
  FlaskConical,
  Check,
  Download,
  ChevronDown,
} from "lucide-react";
import { BrandButton } from "@/components/brand-button";
import { ColourCardBrowser, ColourCardIndex, ColourCardSeriesTable } from "@/components/colour-cards";
import { Section, SectionHeading, SpecRow, Reveal, PageHeader } from "@/components/section";
import { withBasePath } from "@/lib/images";
import { useNav } from "@/lib/nav-store";
import { useT, type LStr } from "@/lib/i18n";
import { products, tdsPdfs } from "@/lib/data";

const PRODUCT_ICONS: Record<string, React.ElementType> = {
  "CAT-01": Shield,
  "CAT-02": Flame,
  "CAT-03": Layers,
  "CAT-04": Building2,
  "CAT-05": Palette,
  "CAT-06": FlaskConical,
};

/** Expandable list of concrete product models under a category.
 *  Each model row can be expanded to show full product details (TDS). */
function ModelList({
  models,
  title,
  expandLabel,
  collapseLabel,
  detailLabel,
  hideDetailLabel,
}: {
  models: { model: string; desc: LStr; details?: LStr }[];
  title: string;
  expandLabel: string;
  collapseLabel: string;
  detailLabel: string;
  hideDetailLabel: string;
}) {
  const { t, loc } = useT();
  const [open, setOpen] = React.useState(true);
  const [expandedModel, setExpandedModel] = React.useState<string | null>(null);

  return (
    <div className="mt-5 overflow-hidden rounded-xl border border-border bg-card">
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex w-full items-center justify-between px-4 py-3 text-left transition-colors hover:bg-accent/40"
        aria-expanded={open}
      >
        <span className="flex items-center gap-2">
          <span className="font-mono text-[11px] tracking-widest text-brand">
            {title}
          </span>
          <span className="rounded-full bg-brand-muted px-2 py-0.5 font-mono text-[10px] text-brand">
            {models.length}
          </span>
        </span>
        <span className="flex items-center gap-1.5 text-[12px] text-muted-foreground">
          {open ? collapseLabel : expandLabel}
          <ChevronDown
            className={"size-4 text-brand transition-transform " + (open ? "rotate-180" : "")}
          />
        </span>
      </button>
      {open && (
        <ul className="divide-y divide-border/60 border-t border-border/60">
          {models.map((m) => {
            const hasDetails = !!m.details;
            const isExpanded = expandedModel === m.model;
            return (
              <li key={m.model} className="px-4 py-3">
                <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-4">
                  <span className="inline-flex w-fit shrink-0 items-center rounded-md border border-brand/30 bg-brand-muted px-2.5 py-1 font-mono text-[12px] font-bold text-brand">
                    {m.model}
                  </span>
                  <span className="flex-1 text-[13px] leading-snug text-foreground/90">
                    {loc(m.desc)}
                  </span>
                  {hasDetails && (
                    <button
                      onClick={() => setExpandedModel(isExpanded ? null : m.model)}
                      className="inline-flex w-fit shrink-0 items-center gap-1 rounded-md border border-border bg-background px-2.5 py-1 text-[11px] font-medium text-brand transition-colors hover:border-brand/40 hover:bg-brand-muted"
                    >
                      {isExpanded ? hideDetailLabel : detailLabel}
                      <ChevronDown
                        className={"size-3.5 transition-transform " + (isExpanded ? "rotate-180" : "")}
                      />
                    </button>
                  )}
                </div>
                {hasDetails && isExpanded && (
                  <>
                    <pre className="mt-3 max-h-80 overflow-y-auto scroll-thin whitespace-pre-wrap rounded-lg border border-border/60 bg-background p-4 font-sans text-[12.5px] leading-relaxed text-foreground/85">
                      {loc(m.details)}
                    </pre>
                    {tdsPdfs.includes(m.model) && (
                      <a
                        href={withBasePath(`/tds/${m.model}-en.pdf`)}
                        download
                        className="mt-2 inline-flex w-fit items-center gap-1.5 rounded-md border border-brand bg-brand-muted px-2.5 py-1 text-[11px] font-medium text-brand transition-colors hover:bg-brand hover:text-background"
                      >
                        {t("cta.getTds")} · PDF
                      </a>
                    )}
                  </>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export function ProductsPage() {
  const { target, navigate } = useNav();
  const { t, loc } = useT();

  const initialIdx = React.useMemo(() => {
    if (!target) return 0;
    const i = products.findIndex((p) => p.code === target);
    return i >= 0 ? i : 0;
  }, [target]);

  const [active, setActive] = React.useState(initialIdx);
  React.useEffect(() => setActive(initialIdx), [initialIdx]);

  const product = products[active];
  const Icon = PRODUCT_ICONS[product.code] ?? Shield;

  return (
    <>
      {/* Page header */}
      <PageHeader
        index={t("pp.index")}
        eyebrow={t("pp.eyebrow")}
        title={
          <>
            {t("pp.title1")}
            <br />
            <span className="text-brand">{t("pp.title2")}</span>
          </>
        }
        description={t("pp.desc")}
      />

      {/* Product selector tabs */}
      <Section className="!py-8 lg:!py-10">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
          {products.map((p, i) => {
            const PIcon = PRODUCT_ICONS[p.code] ?? Shield;
            const isActive = i === active;
            return (
              <button
                key={p.code}
                onClick={() => setActive(i)}
                className={
                  "group flex flex-col items-start gap-2 rounded-lg border p-4 text-left transition-all " +
                  (isActive
                    ? "border-brand bg-brand-muted shadow-lg"
                    : "border-border bg-card hover:border-brand/40")
                }
              >
                <span
                  className={
                    "grid size-9 place-items-center rounded-md border transition-colors " +
                    (isActive
                      ? "border-brand bg-brand text-brand-foreground"
                      : "border-border text-muted-foreground group-hover:text-brand")
                  }
                >
                  <PIcon className="size-4" />
                </span>
                <span
                  className={
                    "font-mono text-[10px] tracking-widest " +
                    (isActive ? "text-brand" : "text-muted-foreground")
                  }
                >
                  {p.code}
                </span>
                <span
                  className={
                    "text-[13px] font-semibold leading-tight " +
                    (isActive ? "text-foreground" : "text-foreground/80")
                  }
                >
                  {loc(p.title)}
                </span>
              </button>
            );
          })}
        </div>
      </Section>

      {/* Active product detail */}
      <Section className="!pt-0" id={product.code}>
        <div className="grid gap-10 lg:grid-cols-12 lg:items-start">
          {/* Image + category stats + features */}
          <div className="lg:col-span-7">
            <Reveal key={product.code}>
              <div className="relative aspect-[4/3] overflow-hidden rounded-xl border border-border">
                <Image
                  src={withBasePath(product.image)}
                  alt={loc(product.title)}
                  fill
                  sizes="(max-width: 1024px) 100vw, 58vw"
                  className="object-cover"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-ink/70 via-transparent to-transparent" />
                <div className="absolute left-4 top-4 flex items-center gap-2">
                  <span className="rounded-full bg-brand px-3 py-1 font-mono text-[11px] font-bold tracking-wider text-brand-foreground">
                    {product.code}
                  </span>
                </div>
                <div className="absolute bottom-4 left-4 right-4">
                  <div className="flex items-center gap-2 text-white">
                    <Icon className="size-5 text-brand" />
                    <span className="text-lg font-bold">{loc(product.title)}</span>
                  </div>
                </div>
              </div>

              {/* Category headline stats (4 quick specs from catalog) */}
              <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
                {product.categorySpecs.map((cs) => (
                  <div
                    key={cs.label.en}
                    className="rounded-lg border border-border bg-card p-3 text-center"
                  >
                    <div
                      dir="auto"
                      className="font-mono text-[15px] font-bold text-brand"
                    >
                      {cs.value}
                    </div>
                    <div className="mt-0.5 text-[11px] leading-tight text-muted-foreground">
                      {loc(cs.label)}
                    </div>
                  </div>
                ))}
              </div>
            </Reveal>

            {/* Features */}
            <div className="mt-6 grid gap-3 sm:grid-cols-2">
              {product.features.map((f) => (
                <div
                  key={f.en}
                  className="flex items-start gap-2.5 rounded-lg border border-border bg-card p-3.5"
                >
                  <Check className="mt-0.5 size-4 shrink-0 text-brand" />
                  <span className="text-[13px] leading-snug text-foreground/90">{loc(f)}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Specs + description */}
          <div className="lg:col-span-5">
            <Reveal key={product.code + "-detail"}>
              <span className="font-mono text-[11px] tracking-widest text-brand">
                {product.code} {t("pp.specSheet")}
              </span>
              <h2 className="mt-2 text-2xl font-bold tracking-tight text-foreground sm:text-[1.75rem]">
                {loc(product.title)}
              </h2>
              <p className="mt-3 text-[14px] leading-relaxed text-muted-foreground">
                {loc(product.description)}
              </p>

              {/* Spec table */}
              <div className="mt-6 rounded-xl border border-border bg-card p-5">
                <div className="flex items-center justify-between border-b border-border/60 pb-2.5">
                  <span className="font-mono text-[11px] tracking-widest text-muted-foreground">
                    {t("pp.technicalData")}
                  </span>
                  <span className="font-mono text-[10px] text-brand">REV.2026</span>
                </div>
                <div className="mt-1">
                  {product.specs.map((s) => (
                    <SpecRow key={s.label.en} label={loc(s.label)} value={s.value} />
                  ))}
                </div>
              </div>

              {/* Applications */}
              <div className="mt-5">
                <span className="font-mono text-[11px] tracking-widest text-muted-foreground">
                  {t("pp.applications")}
                </span>
                <div className="mt-2.5 flex flex-wrap gap-2">
                  {product.applications.map((a) => (
                    <span
                      key={a.en}
                      className="inline-flex items-center rounded-full border border-border bg-background px-3 py-1 text-[12px] text-foreground/90"
                    >
                      {loc(a)}
                    </span>
                  ))}
                </div>
              </div>

              {/* Featured product models (expandable) */}
              <ModelList
                models={product.models}
                title={t("pp.featuredModels")}
                expandLabel={t("pp.expandModels")}
                collapseLabel={t("pp.collapseModels")}
                detailLabel={t("pp.viewDetail")}
                hideDetailLabel={t("pp.hideDetail")}
              />

              {/* CTAs */}
              <div className="mt-6 flex flex-wrap gap-3">
                <BrandButton onClick={() => navigate("contact")}>
                  {t("cta.requestQuote")} <ArrowRight className="size-4" />
                </BrandButton>
                <BrandButton variant="outline" onClick={() => navigate("contact")}>
                  <Download className="size-4" /> {t("cta.getTds")}
                </BrandButton>
                {product.code === "CAT-05" && (
                  <BrandButton
                    variant="outline"
                    onClick={() => {
                      const el = document.getElementById("cat05-colours");
                      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
                    }}
                  >
                    <Palette className="size-4" /> {t("pc.colourJump")}
                  </BrandButton>
                )}
              </div>
            </Reveal>
          </div>
        </div>
      </Section>

      {/* Colour cards live inside the architectural wall coatings category
          (CAT-05) — this is their only home, the full library. */}
      {product.code === "CAT-05" && (
        <>
          <Section className="!pt-0">
            <Reveal key="cat05-colours">
              <div id="cat05-colours" className="rounded-xl border border-border bg-card/40 p-5 sm:p-7">
                <SectionHeading
                  eyebrow={t("pc.colourEyebrow")}
                  title={t("pc.colourTitle")}
                  description={t("pc.colourDesc")}
                />
                <ColourCardIndex className="mt-7" />
                <div className="mt-7">
                  <ColourCardBrowser />
                </div>
                <ColourCardSeriesTable className="mt-8 border-t border-border/60 pt-6" />
              </div>
            </Reveal>
          </Section>

          {/* Sample request band + how the codes work */}
          <Section className="border-t border-border bg-card/40">
            <div className="grid gap-10 lg:grid-cols-12 lg:items-start">
              <div className="lg:col-span-7">
                <SectionHeading
                  eyebrow={t("cc.sampleEyebrow")}
                  title={t("cc.sampleTitle")}
                />
                <p className="mt-4 max-w-xl text-[14.5px] leading-relaxed text-muted-foreground">
                  {t("cc.sampleDesc")}
                </p>
                <p className="mt-3 max-w-xl text-[12.5px] leading-relaxed text-muted-foreground/80">
                  {t("cc.sourceNote")}
                </p>
                <div className="mt-6 flex flex-wrap gap-3">
                  <BrandButton onClick={() => navigate("contact")}>
                    {t("cta.requestQuote")} <ArrowRight className="size-4" />
                  </BrandButton>
                </div>
              </div>

              <div className="lg:col-span-5">
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="rounded-xl border border-border bg-background p-5">
                    <Palette className="size-5 text-brand" />
                    <div className="mt-3 text-[13px] font-semibold text-foreground">
                      {t("cc.code")}
                    </div>
                    <div className="mt-1 text-[12px] leading-relaxed text-muted-foreground">
                      {t("cc.codeDesc")}
                    </div>
                  </div>
                  <div className="rounded-xl border border-border bg-background p-5">
                    <PackageCheck className="size-5 text-brand" />
                    <div className="mt-3 text-[13px] font-semibold text-foreground">
                      {t("cc.name")}
                    </div>
                    <div className="mt-1 text-[12px] leading-relaxed text-muted-foreground">
                      {t("cc.nameDesc")}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </Section>
        </>
      )}

      {/* All-products quick nav */}
      <Section className="border-t border-border bg-card/40">
        <SectionHeading
          eyebrow={t("pp.fullCatalogEyebrow")}
          title={t("pp.fullCatalogTitle")}
        />
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {products.map((p, i) => {
            const PIcon = PRODUCT_ICONS[p.code] ?? Shield;
            return (
              <button
                key={p.code}
                onClick={() => {
                  setActive(i);
                  if (typeof window !== "undefined") {
                    window.scrollTo({ top: 0, behavior: "smooth" });
                  }
                }}
                className="group flex items-center gap-4 overflow-hidden rounded-lg border border-border bg-background p-3 text-left transition-all hover:border-brand/40 hover:shadow-md"
              >
                <div className="relative size-16 shrink-0 overflow-hidden rounded-md">
                  <Image
                    src={withBasePath(p.image)}
                    alt={loc(p.title)}
                    fill
                    sizes="64px"
                    className="object-cover transition-transform duration-500 group-hover:scale-110"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-ink/60 to-transparent" />
                  <span className="absolute bottom-1 left-1 grid size-6 place-items-center rounded bg-ink/70 text-brand backdrop-blur">
                    <PIcon className="size-3.5" />
                  </span>
                </div>
                <div className="min-w-0 flex-1">
                  <div className="font-mono text-[10px] tracking-widest text-brand">
                    {p.code}
                  </div>
                  <div className="truncate text-[14px] font-semibold text-foreground">
                    {loc(p.title)}
                  </div>
                  <div className="truncate text-[11px] text-muted-foreground">
                    {loc(p.short)}
                  </div>
                </div>
                <ChevronRight className="ml-auto size-4 shrink-0 text-muted-foreground transition-transform group-hover:translate-x-1 group-hover:text-brand" />
              </button>
            );
          })}
        </div>
      </Section>
    </>
  );
}
