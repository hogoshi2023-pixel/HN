"use client";

import * as React from "react";
import Image from "next/image";
import { Menu, X, Phone, Mail, ChevronRight, MessageCircle } from "lucide-react";
import { BrandButton } from "@/components/brand-button";
import { LanguageSwitcher } from "@/components/language-switcher";
import { useNav, type PageId } from "@/lib/nav-store";
import { useT } from "@/lib/i18n";
import { withBasePath } from "@/lib/images";
import { company } from "@/lib/data";
import { cn } from "@/lib/utils";

const NAV_IDS: PageId[] = [
  "home",
  "products",
  "solutions",
  "cases",
  "about",
  "news",
  "faq",
  "contact",
];

export function SiteHeader() {
  const { page, navigate } = useNav();
  const { t } = useT();
  const [open, setOpen] = React.useState(false);
  const [scrolled, setScrolled] = React.useState(false);

  React.useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const go = (id: PageId) => {
    navigate(id);
    setOpen(false);
  };

  return (
    <header
      className={cn(
        "sticky top-0 z-50 w-full transition-all duration-300",
        scrolled
          ? "bg-background/88 backdrop-blur-xl border-b border-border shadow-[0_14px_34px_-26px_oklch(0.24_0.02_215/0.45)]"
          : "bg-transparent border-b border-transparent"
      )}
    >
      {/* Top utility bar — 实底深石板色,保证小字对比度 */}
      <div className="hidden md:block dark bg-ink text-muted-foreground border-b border-white/10">
        <div className="mx-auto flex h-9 max-w-7xl items-center justify-between px-6 text-[12px]">
          <div className="flex items-center gap-4 whitespace-nowrap font-mono tracking-wider">
            <span className="text-brand">{t("topbar.based")}</span>
            <span aria-hidden className="opacity-40">·</span>
            <span>ISO 9001:2015</span>
            <span aria-hidden className="opacity-40">·</span>
            <span>CE</span>
            <span aria-hidden className="opacity-40">·</span>
            <span>REACH</span>
            <span aria-hidden className="opacity-40">·</span>
            <span>SGS</span>
          </div>
          <div className="flex items-center gap-5">
            <a
              href={`tel:${company.phone.replace(/\s/g, "")}`}
              className="flex items-center gap-1.5 whitespace-nowrap transition-colors hover:text-foreground"
            >
              <Phone className="size-3.5" /> {company.phone}
            </a>
            {/* 1024–1279px 宽度下信息条会折行,WhatsApp 与邮箱只在 xl 以上显示(页脚均有) */}
            <a
              href={`https://wa.me/${company.whatsapp.replace(/\D/g, "")}`}
              target="_blank"
              rel="noopener noreferrer"
              className="hidden items-center gap-1.5 whitespace-nowrap transition-colors hover:text-foreground xl:flex"
            >
              <MessageCircle className="size-3.5" /> {company.whatsapp}
            </a>
            <a
              href={`mailto:${company.email}`}
              className="hidden items-center gap-1.5 whitespace-nowrap transition-colors hover:text-foreground xl:flex"
            >
              <Mail className="size-3.5" /> {company.email}
            </a>
            <LanguageSwitcher />
          </div>
        </div>
      </div>

      {/* Main nav */}
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
        {/* Logo */}
        <button
          onClick={() => go("home")}
          className="group flex items-center gap-3"
          aria-label="HONG NGUYEN home"
        >
          <span className="grid size-10 place-items-center transition-transform group-hover:scale-105">
            <Image
              src={withBasePath("/images/logo-hn.png")}
              alt=""
              width={264}
              height={232}
              className="h-9 w-auto"
              priority
            />
          </span>
          <span className="hidden sm:flex flex-col leading-none">
            <span className="text-[15px] font-bold tracking-tight text-foreground">
              {company.name}
            </span>
            <span className="text-[11px] font-mono text-muted-foreground tracking-widest uppercase">
              {company.cnName}
            </span>
          </span>
        </button>

        {/* Desktop nav */}
        <nav className="hidden lg:flex items-center gap-0.5">
          {NAV_IDS.map((item) => (
            <button
              key={item}
              onClick={() => go(item)}
              className={cn(
                "relative rounded-full px-3.5 py-2 text-[13.5px] font-medium transition-colors",
                page === item
                  ? "text-foreground"
                  : "text-muted-foreground hover:bg-accent/60 hover:text-foreground"
              )}
            >
              {t(`nav.${item}`)}
              {page === item && (
                <span className="absolute inset-x-3.5 -bottom-0.5 h-0.5 rounded-full bg-brand" />
              )}
            </button>
          ))}
        </nav>

        {/* CTA + mobile toggle */}
        <div className="flex items-center gap-2">
          <LanguageSwitcher className="lg:hidden" />
          <BrandButton
            size="sm"
            className="hidden sm:inline-flex"
            onClick={() => go("contact")}
          >
            {t("cta.getQuote")} <ChevronRight className="size-4" />
          </BrandButton>
          <button
            className="lg:hidden grid size-10 place-items-center rounded-md border border-border text-foreground"
            onClick={() => setOpen((v) => !v)}
            aria-label="Toggle menu"
            aria-expanded={open}
          >
            {open ? <X className="size-5" /> : <Menu className="size-5" />}
          </button>
        </div>
      </div>

      {/* Mobile menu */}
      {open && (
        <div className="lg:hidden border-t border-border bg-background/95 backdrop-blur-xl">
          <nav className="mx-auto grid max-w-7xl gap-1 px-6 py-4">
            {NAV_IDS.map((item) => (
              <button
                key={item}
                onClick={() => go(item)}
                className={cn(
                  "flex items-center justify-between rounded-md px-3 py-2.5 text-left text-[15px] font-medium transition-colors",
                  page === item
                    ? "bg-brand-muted text-foreground"
                    : "text-muted-foreground hover:bg-accent hover:text-foreground"
                )}
              >
                {t(`nav.${item}`)}
                <ChevronRight
                  className={cn(
                    "size-4 transition-transform",
                    page === item ? "text-brand translate-x-0.5" : "opacity-40"
                  )}
                />
              </button>
            ))}
            <BrandButton className="mt-2 w-full" onClick={() => go("contact")}>
              {t("cta.getQuote")} <ChevronRight className="size-4" />
            </BrandButton>
          </nav>
        </div>
      )}
    </header>
  );
}
