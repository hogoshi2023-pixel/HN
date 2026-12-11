"use client";

import { products } from "./data";
import { withBasePath } from "./images";
import type { LStr, Locale } from "./i18n";
import type { ColourGroup } from "./colour-cards";

/**
 * Which HONG NGUYEN catalogue models each colour-card category serves.
 *
 * The colour library is the finish range of CAT-05 (Architectural Wall
 * Coatings): the stone-effect range is the textured facade system, and the
 * interior texture finishes are supplied as custom-engineered products per
 * project.
 *
 * Only models whose technical description in the catalogue supports the
 * claim are listed here — do not add a model without a matching TDS.
 */
export type ColourCardModelLink = {
  /** HONG NGUYEN model codes (empty for custom-engineered ranges). */
  models: string[];
  label: LStr;
};

export const COLOUR_CARD_MODELS: Record<ColourGroup, ColourCardModelLink> = {
  stone: {
    models: ["HN-AR-803"],
    label: {
      en: "Textured stone-effect facade system",
      zh: "仿石外墙系统",
      vi: "Hệ mặt tiền đá kết cấu",
      es: "Sistema de fachada de piedra texturizada",
      ar: "نظام واجهة حجرية ذات ملمس",
    },
  },
  texture: {
    models: [],
    label: {
      en: "Custom-engineered texture system",
      zh: "定制工程质感漆体系",
      vi: "Hệ kết cấu chế tạo riêng",
      es: "Sistema de texturas a medida",
      ar: "نظام ملمس هندسي مخصص",
    },
  },
};

/** Short model names for tooltips, taken from the live product catalogue. */
export function colourCardModelNames(models: string[]): Record<string, LStr> {
  const cat = products.find((p) => p.code === "CAT-05");
  const out: Record<string, LStr> = {};
  for (const code of models) {
    const m = cat?.models.find((mm) => mm.model === code);
    out[code] = m ? m.desc : { en: code, zh: code, vi: code };
  }
  return out;
}

/** Deep link to the static model page (/en/products/hn-ar-801/). */
export function colourCardModelHref(locale: Locale, model: string): string {
  return withBasePath(`/${locale}/products/${model.toLowerCase()}/`);
}
