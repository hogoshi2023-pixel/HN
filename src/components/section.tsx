"use client";

import * as React from "react";
import { cn } from "@/lib/utils";

export function Eyebrow({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <span className={cn("eyebrow text-brand-strong text-[11px]", className)}>
      {children}
    </span>
  );
}

export function SectionHeading({
  index,
  eyebrow,
  title,
  description,
  align = "left",
  className,
}: {
  index?: string;
  eyebrow?: string;
  title: React.ReactNode;
  description?: React.ReactNode;
  align?: "left" | "center";
  className?: string;
}) {
  return (
    <div
      className={cn(
        "max-w-2xl",
        align === "center" && "mx-auto text-center",
        className
      )}
    >
      <div
        className={cn(
          "flex items-center gap-3",
          align === "center" && "justify-center"
        )}
      >
        {index && (
          <span className="inline-flex shrink-0 items-center whitespace-nowrap rounded-full border border-brand/25 bg-brand-muted px-2 py-0.5 font-mono text-[11px] font-medium tracking-widest text-brand-strong">
            {index}
          </span>
        )}
        {eyebrow && (
          <>
            {index && <span className="hidden h-px w-6 shrink-0 bg-brand/40 sm:block" />}
            <Eyebrow>{eyebrow}</Eyebrow>
          </>
        )}
      </div>
      <h2 className="mt-3 text-2xl font-bold tracking-tight text-foreground balance sm:text-[1.75rem] md:text-[2.1rem] md:leading-[1.15]">
        {title}
      </h2>
      {description && (
        <p className="mt-4 text-[15px] leading-relaxed text-muted-foreground pretty">
          {description}
        </p>
      )}
    </div>
  );
}

export function Section({
  children,
  className,
  id,
}: {
  children: React.ReactNode;
  className?: string;
  id?: string;
}) {
  return (
    <section id={id} className={cn("py-10 sm:py-12 lg:py-14", className)}>
      <div className="mx-auto max-w-7xl px-6">{children}</div>
    </section>
  );
}

/**
 * 内页统一头部:与首页 Hero 同一套语言(铜色柔光 + 淡出网格 + 发丝线 + 序号胶囊)。
 * 各内页原本各写一份,版式与字号略有出入,这里收敛成一处。
 */
export function PageHeader({
  index,
  eyebrow,
  title,
  description,
  children,
  className,
}: {
  index?: string;
  eyebrow?: string;
  title: React.ReactNode;
  description?: React.ReactNode;
  children?: React.ReactNode;
  className?: string;
}) {
  return (
    <section
      className={cn(
        "relative overflow-hidden border-b border-border bg-background",
        className
      )}
    >
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(100% 90% at 85% 0%, color-mix(in oklch, var(--brand) 12%, transparent), transparent 60%)",
        }}
      />
      <div className="absolute inset-0 grid-bg grid-bg-fade text-steel opacity-60" />
      <div className="hairline-brand absolute inset-x-0 top-0 h-px" />

      <div className="relative mx-auto max-w-7xl px-6 pt-8 pb-6 sm:pt-10 sm:pb-8 lg:pt-12 lg:pb-10">
        <Reveal>
          <div className="flex items-center gap-3">
            {index && (
              <span className="inline-flex shrink-0 items-center whitespace-nowrap rounded-full border border-brand/25 bg-brand-muted px-2 py-0.5 font-mono text-[11px] font-medium tracking-widest text-brand-strong">
                {index}
              </span>
            )}
            {eyebrow && (
              <>
                {index && (
                  <span className="hidden h-px w-8 shrink-0 bg-brand/50 sm:block" />
                )}
                <Eyebrow>{eyebrow}</Eyebrow>
              </>
            )}
          </div>
        </Reveal>
        <Reveal delay={80}>
          <h1 className="mt-3 max-w-3xl text-3xl font-bold leading-[1.12] tracking-tight text-foreground balance sm:text-4xl lg:text-[2.75rem]">
            {title}
          </h1>
        </Reveal>
        {description && (
          <Reveal delay={160}>
            <p className="mt-4 max-w-2xl text-[15px] leading-relaxed text-muted-foreground pretty sm:text-base">
              {description}
            </p>
          </Reveal>
        )}
        {children}
      </div>
    </section>
  );
}

/** A bordered "spec row" used in technical spec sheets. */export function SpecRow({
  label,
  value,
  mono = true,
}: {
  label: string;
  value: string;
  mono?: boolean;
}) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-border/60 py-2.5 last:border-0">
      <span className="text-[13px] text-muted-foreground">{label}</span>
      {/* dir="auto":阿语等 RTL 页面里,"25 µm – 3 mm (system)" 这类数字+单位会被 bidi 打乱,
          交给浏览器按首个强字符判定方向即可保持原样 */}
      <span
        dir="auto"
        className={cn(
          "text-[13px] font-medium text-foreground text-end",
          mono && "font-mono"
        )}
      >
        {value}
      </span>
    </div>
  );
}

/**
 * Scroll-reveal wrapper:元素进入视口时淡入上移。
 * - 服务端渲染出的内容默认可见,首屏元素挂载即显示 —— 加载过程中不会出现"整页空白";
 * - 只有挂载时位于首屏之外的元素才会先隐藏、等滚动到视口再淡入;
 * - 尊重 prefers-reduced-motion(CSS 侧直接显示)。
 */
export function Reveal({
  children,
  delay = 0,
  className,
}: {
  children: React.ReactNode;
  delay?: number;
  className?: string;
}) {
  const ref = React.useRef<HTMLDivElement>(null);
  const [state, setState] = React.useState<"ssr" | "hidden" | "visible">("ssr");

  React.useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const rect = el.getBoundingClientRect();
    const inFirstScreen = rect.top < window.innerHeight * 0.92;

    if (inFirstScreen || typeof IntersectionObserver === "undefined") {
      setState("visible");
      return;
    }

    setState("hidden");
    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            setState("visible");
            io.disconnect();
            break;
          }
        }
      },
      // threshold 必须用 0(纯可见性):阈值按"元素面积比例"计算,
      // 色卡库这类超万 px 的长区块在手机视口里可见比例永远达不到 0.06,
      // 结果整段永久停在 opacity:0(手机上是一片空白)。-6% 的下边距保留"进入视口再淡入"的手感。
      { rootMargin: "0px 0px -6% 0px", threshold: 0 }
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  return (
    <div
      ref={ref}
      className={cn(
        "reveal",
        state === "hidden" && "is-hidden",
        state === "visible" && "is-visible",
        className
      )}
      style={{ transitionDelay: `${delay}ms` }}
    >
      {children}
    </div>
  );
}

/** Numbered tag chip. */
export function NumberTag({ children }: { children: React.ReactNode }) {
  return (
    <span className="inline-flex h-7 items-center rounded-full border border-brand/30 bg-brand-muted px-2.5 font-mono text-[11px] font-medium text-brand-strong tracking-wider">
      {children}
    </span>
  );
}
