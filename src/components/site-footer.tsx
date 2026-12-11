"use client";

import Image from "next/image";
import { MessageCircle, Globe, ChevronRight } from "lucide-react";
import { company, exportRegions } from "@/lib/data";
import { useNav, type PageId } from "@/lib/nav-store";
import { useT } from "@/lib/i18n";
import { withBasePath } from "@/lib/images";
import { BrandButton } from "@/components/brand-button";
import { ContactBadge } from "@/components/contact-badge";

const PRODUCT_LINKS: { labelKey: string; target?: string; page?: PageId }[] = [
  { labelKey: "CAT-01", target: "CAT-01" },
  { labelKey: "CAT-02", target: "CAT-02" },
  { labelKey: "CAT-03", target: "CAT-03" },
  { labelKey: "CAT-04", target: "CAT-04" },
  { labelKey: "CAT-05", target: "CAT-05" },
  { labelKey: "CAT-06", target: "CAT-06" },
];

const COMPANY_LINKS: { labelKey: string; page: PageId }[] = [
  { labelKey: "footer.about", page: "about" },
  { labelKey: "footer.cases", page: "cases" },
  { labelKey: "footer.solutions", page: "solutions" },
  { labelKey: "footer.news", page: "news" },
  { labelKey: "footer.faq", page: "faq" },
  { labelKey: "footer.contact", page: "contact" },
];

export function SiteFooter() {
  const { navigate } = useNav();
  const { t, loc } = useT();

  // Map product code -> localized title from products data (via lazy import to avoid cycle weight)
  const productLabels: Record<string, string> = {
    "CAT-01": loc({ en: "Anti-Corrosion Coatings", zh: "防腐涂料", vi: "Sơn chống ăn mòn" }),
    "CAT-02": loc({ en: "High-Temperature Paints", zh: "耐高温涂料", vi: "Sơn chịu nhiệt cao" }),
    "CAT-03": loc({ en: "Epoxy Floor Systems", zh: "环氧地坪系统", vi: "Hệ sàn epoxy" }),
    "CAT-04": loc({ en: "Weatherproof Topcoats", zh: "耐候面漆", vi: "Sơn phủ chịu thời tiết" }),
    "CAT-05": loc({ en: "Architectural Wall Paints", zh: "建筑墙面涂料", vi: "Sơn tường kiến trúc" }),
    "CAT-06": loc({ en: "Custom Formulations", zh: "定制配方", vi: "Phối chế theo yêu cầu" }),
  };

  const companyLabelMap: Record<string, string> = {
    "footer.about": loc({ en: "About Us", zh: "关于我们", vi: "Giới thiệu" }),
    "footer.cases": loc({ en: "Application Systems", zh: "应用体系", vi: "Hệ thống ứng dụng" }),
    "footer.solutions": loc({ en: "Solutions", zh: "解决方案", vi: "Giải pháp" }),
    "footer.news": loc({ en: "News & Blog", zh: "新闻与博客", vi: "Tin tức & Blog" }),
    "footer.faq": loc({ en: "FAQ", zh: "常见问题", vi: "Câu hỏi" }),
    "footer.contact": loc({ en: "Contact", zh: "联系", vi: "Liên hệ" }),
  };

  return (
    <footer
      className="relative mt-auto border-t border-white/5"
      style={{ background: "var(--footer-bg)", color: "var(--footer-fg)" }}
    >
      {/* 顶部铜色发丝线:与整站品牌色呼应 */}
      <div className="hairline-brand absolute inset-x-0 top-0 h-px" aria-hidden />

      {/* CTA strip */}
      <div className="relative overflow-hidden border-b border-white/8">
        <div
          className="pointer-events-none absolute -right-40 -top-40 size-[520px] rounded-full opacity-[0.13] blur-[120px]"
          style={{ background: "var(--footer-accent)" }}
          aria-hidden
        />
        <div className="relative mx-auto flex max-w-7xl flex-col items-start justify-between gap-5 px-6 py-10 md:flex-row md:items-center">
          <div>
            <p className="eyebrow text-[11px]" style={{ color: "var(--footer-accent-strong)" }}>{t("rq.index")} {t("rq.eyebrow")}</p>
            <h3 className="mt-2 text-xl font-bold tracking-tight text-white balance sm:text-2xl">
              {t("rq.title")}
            </h3>
            <p className="mt-2 max-w-xl text-sm pretty" style={{ color: "var(--footer-fg)" }}>
              {t("rq.desc")}
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <BrandButton size="lg" onClick={() => navigate("contact")}>
              {t("cta.requestFreeQuote")} <ChevronRight className="size-4" />
            </BrandButton>
            <BrandButton
              size="lg"
              variant="inverse"
              onClick={() => navigate("contact")}
            >
              <MessageCircle className="size-4" /> {t("cta.whatsappChat")}
            </BrandButton>
          </div>
        </div>
      </div>

      {/* Main footer */}
      <div className="mx-auto grid max-w-7xl gap-10 px-6 py-12 md:grid-cols-2 lg:grid-cols-12">
        {/* Brand */}
        <div className="lg:col-span-4">
          <div className="flex items-center gap-3">
            {/* 深色底上藏蓝 N 会糊掉,给标识垫一块白底牌 */}
            <span className="grid size-11 place-items-center rounded-md bg-white/95 p-1 shadow-[0_6px_18px_-10px_rgba(0,0,0,0.7)]">
              <Image
                src={withBasePath("/images/logo-hn.png")}
                alt=""
                width={264}
                height={232}
                className="h-full w-auto"
              />
            </span>
            <div className="leading-none">
              <div className="text-[15px] font-bold tracking-tight text-white">
                {company.name}
              </div>
              <div className="text-[11px] font-mono tracking-widest uppercase" style={{ color: "var(--footer-accent)" }}>
                {company.cnName}
              </div>
            </div>
          </div>
          <p className="mt-4 max-w-sm text-sm leading-relaxed">
            {t("brand.premiumDesc")}
          </p>
          <ul className="mt-5 space-y-3 text-sm">
            <li className="flex items-center gap-3.5">
              <ContactBadge kind="pin" />
              <span className="leading-relaxed">{loc(company.address)}</span>
            </li>
            <li className="flex items-center gap-3.5">
              <ContactBadge kind="phone" />
              <a href={`tel:${company.phone.replace(/\s/g, "")}`} className="hover:text-white transition-colors">
                {company.phone}
              </a>
            </li>
            <li className="flex items-center gap-3.5">
              <ContactBadge kind="mail" />
              <a href={`mailto:${company.email}`} className="hover:text-white transition-colors">
                {company.email}
              </a>
            </li>
            <li className="flex items-center gap-3.5">
              <ContactBadge kind="whatsapp" />
              <a
                href={`https://wa.me/${company.whatsapp.replace(/\D/g, "")}`}
                target="_blank"
                rel="noopener noreferrer"
                className="hover:text-white transition-colors"
              >
                {company.whatsapp}
              </a>
            </li>
          </ul>
        </div>

        {/* Products */}
        <div className="lg:col-span-3">
          <h4 className="eyebrow text-[11px]" style={{ color: "var(--footer-accent)" }}>{t("footer.products")}</h4>
          <ul className="mt-4 space-y-2.5 text-sm">
            {PRODUCT_LINKS.map((l) => (
              <li key={l.labelKey}>
                <button
                  onClick={() =>
                    l.page ? navigate(l.page) : navigate("products", l.target)
                  }
                  className="text-left transition-colors hover:text-white"
                >
                  {productLabels[l.labelKey]}
                </button>
              </li>
            ))}
          </ul>
        </div>

        {/* Company */}
        <div className="lg:col-span-2">
          <h4 className="eyebrow text-[11px]" style={{ color: "var(--footer-accent)" }}>{t("footer.company")}</h4>
          <ul className="mt-4 space-y-2.5 text-sm">
            {COMPANY_LINKS.map((l) => (
              <li key={l.page}>
                <button
                  onClick={() => navigate(l.page)}
                  className="text-left transition-colors hover:text-white"
                >
                  {companyLabelMap[l.labelKey]}
                </button>
              </li>
            ))}
          </ul>
        </div>

        {/* Export regions */}
        <div className="lg:col-span-3">
          <h4 className="eyebrow text-[11px] flex items-center gap-2" style={{ color: "var(--footer-accent)" }}>
            <Globe className="size-3.5" /> {t("footer.exportRegions")}
          </h4>
          <ul className="mt-4 grid grid-cols-2 gap-2.5 text-sm">
            {exportRegions.map((r) => (
              <li key={r.en} className="flex items-center gap-1.5">
                <span className="size-1 rounded-full" style={{ background: "var(--footer-accent)" }} />
                {loc(r)}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Bottom bar */}
      <div className="border-t border-white/8">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-3 px-6 py-5 text-[12px] sm:flex-row" style={{ color: "var(--footer-fg)" }}>
          <p>
            © {new Date().getFullYear()} {company.name} Co., Ltd. {t("footer.rights")}
          </p>
          <p className="flex flex-wrap items-center gap-2 font-mono tracking-wider">
            {company.certs.map((c, i) => (
              <span key={c} className="flex items-center gap-2">
                {i > 0 && <span className="opacity-30">·</span>}
                {c}
              </span>
            ))}
          </p>
        </div>
      </div>
    </footer>
  );
}
