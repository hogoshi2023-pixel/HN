import type { Metadata } from "next";
import { Inter, Inter_Tight, JetBrains_Mono, Noto_Sans_Arabic } from "next/font/google";
import "./globals.css";
import { Toaster } from "@/components/ui/toaster";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin", "vietnamese"],
  display: "swap",
});

/** 标题字体:与 Inter 同源但更紧致,大字号下更有工业感 */
const interTight = Inter_Tight({
  variable: "--font-inter-tight",
  subsets: ["latin", "vietnamese"],
  weight: ["600", "700"],
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  variable: "--font-jetbrains",
  subsets: ["latin", "vietnamese"],
  display: "swap",
});

/** 阿语页面此前回退到系统字体,这里给一份统一的 Noto Sans Arabic */
const notoArabic = Noto_Sans_Arabic({
  variable: "--font-noto-arabic",
  subsets: ["arabic"],
  display: "swap",
});

/** 静态导出到 GitHub Pages 子路径 /HN/ 时，metadata 里的图标路径不会被 Next
 *  自动加 basePath（只有 <img>/<script> 资源会），所以这里手动补前缀，
 *  否则浏览器会去域名根目录找 /favicon.ico 而 404。本地 dev 没有该变量 → 前缀为空。 */
const BASE_PATH = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

export const metadata: Metadata = {
  metadataBase: new URL("https://hogoshi2023-pixel.github.io/HN"),
  title: "HONG NGUYEN Industrial Coatings — Coating Systems Exporter from Foshan, China",
  description:
    "HONG NGUYEN — Chinese exporter of industrial coating systems: anti-corrosion, high-temperature, epoxy floor and architectural paints, sourced from ISO 9001 certified plants. OEM/ODM, RAL/Pantone colour matching, full export documentation, worldwide shipping.",
  keywords: [
    "industrial paint supplier China",
    "anti-corrosion coating",
    "epoxy floor paint",
    "high-temperature paint",
    "exterior wall paint",
    "OEM paint manufacturer",
    "B2B coating export",
    "HONG NGUYEN",
  ],
  authors: [{ name: "HONG NGUYEN Co., Ltd." }],
  icons: {
    icon: [
      { url: `${BASE_PATH}/favicon.ico`, sizes: "any" },
      { url: `${BASE_PATH}/icon.png`, type: "image/png", sizes: "512x512" },
    ],
    apple: [{ url: `${BASE_PATH}/apple-icon.png`, sizes: "180x180" }],
  },
  alternates: {
    canonical: "https://hogoshi2023-pixel.github.io/HN/",
  },
  openGraph: {
    title: "HONG NGUYEN Industrial Coatings",
    description:
      "Industrial coating systems exported from Foshan, China — anti-corrosion, high-temperature, epoxy floor and architectural paints. OEM/ODM, colour matching, full export documentation.",
    url: "https://hogoshi2023-pixel.github.io/HN/",
    siteName: "HONG NGUYEN",
    type: "website",
    images: [{ url: "https://hogoshi2023-pixel.github.io/HN/images/hero.jpg", width: 1200, height: 630, alt: "HONG NGUYEN industrial coatings" }],
  },
  twitter: {
    card: "summary_large_image",
    title: "HONG NGUYEN Industrial Coatings",
    description: "Coating systems exporter from Foshan, China — anti-corrosion, high-temperature, epoxy floor and architectural paints.",
    images: ["https://hogoshi2023-pixel.github.io/HN/images/hero.jpg"],
  },
};

/** 站点级结构化数据：Organization + WebSite（所有页面共用） */
const ORG_JSONLD = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://hogoshi2023-pixel.github.io/HN/#org",
      name: "HONG NGUYEN Industrial Coatings",
      url: "https://hogoshi2023-pixel.github.io/HN/",
      logo: "https://hogoshi2023-pixel.github.io/HN/icon.png",
      description:
        "Chinese exporter of industrial coating systems — anti-corrosion, high-temperature, epoxy floor and architectural paints sourced from ISO 9001 certified plants.",
      address: {
        "@type": "PostalAddress",
        addressLocality: "Shunde, Foshan",
        addressRegion: "Guangdong",
        addressCountry: "CN",
      },
      contactPoint: {
        "@type": "ContactPoint",
        contactType: "sales",
        email: "hogoshi2023@gmail.com",
        telephone: "+86-131-7420-8290",
      },
    },
    {
      "@type": "WebSite",
      "@id": "https://hogoshi2023-pixel.github.io/HN/#site",
      url: "https://hogoshi2023-pixel.github.io/HN/",
      name: "HONG NGUYEN Industrial Coatings",
      publisher: { "@id": "https://hogoshi2023-pixel.github.io/HN/#org" },
      inLanguage: ["en", "zh", "vi", "es", "ar"],
    },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body
        className={`${inter.variable} ${interTight.variable} ${jetbrainsMono.variable} ${notoArabic.variable} font-sans antialiased bg-background text-foreground`}
      >
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(ORG_JSONLD) }} />
        {children}
        <Toaster />
      </body>
    </html>
  );
}
