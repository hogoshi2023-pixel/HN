import type { NextConfig } from "next";

const isStaticExport = process.env.GH_PAGES === "1";

const nextConfig: NextConfig = {
  /* GitHub Pages static export.
     GitHub Pages serves at https://<user>.github.io/<repo>/ so we need basePath + assetPrefix. */
  ...(isStaticExport
    ? {
        output: "export" as const,
        basePath: "/HN",
        assetPrefix: "/HN/",
        env: { NEXT_PUBLIC_BASE_PATH: "/HN" },
        images: { unoptimized: true },
        trailingSlash: true,
      }
    : {
        images: { unoptimized: true },
      }),
  typescript: {
    ignoreBuildErrors: true,
  },
  // The floating "N / Insight" dev-tools badge is Next.js' own overlay —
  // it is not part of the site and only exists in `next dev`. Turn it off so
  // local previews look exactly like the built site.
  devIndicators: false,
  reactStrictMode: false,
};

export default nextConfig;
