# HONG NGUYEN 独立站（重构版）

Next.js 16 静态导出（GitHub Pages 部署，basePath `/HN`）。2026-10-24 合规重构：中国出口商定位、HN-xxx 对外型号、真实 TDS 参数多语化、虚构内容下架。2026-11-18 增强：五语静态首页、hash 深链、询盘交接加固、self-canonical hreflang、CI 构建。

**五语**：English / 中文 / Tiếng Việt / Español / العربية（阿语自动 RTL；缺译自动回退英文）。

## 开发与构建

```bash
npm install
npm run dev                      # 开发 http://localhost:3000/HN
# GitHub Pages 静态导出（Windows cmd）：
set GH_PAGES=1&& npx next build  # 产物在 out/（254 页）
node scripts/fix-html-lang.mjs   # 构建后必须跑：给各语言页设置 <html lang/dir>
```

## 内容维护（重要）

- **所有产品/公司内容不要直接改 `src/lib/data.ts`**——它是生成文件。
- 单一事实源：`scripts/build-data.mjs`。改产品参数/文案/型号后运行：

```bash
node scripts/build-data.mjs      # 重新生成 src/lib/data.ts
```

- 界面文案（导航/标题/表单）在 `src/lib/i18n.ts`（en/zh/vi 三语 + `src/lib/ui-locales.ts` 的 es/ar 按键译文；新增键可直接内联五语）。

### es/ar 译文管线

- es/ar 全部译文按**英文原文**索引，存于 `scripts/locales-es.mjs` / `scripts/locales-ar.mjs`（生成文件，勿手改）；TDS 长文由 `renderDetails` + 术语词典机械渲染，模板字面量由 `injectLocales` 后处理注入。
- 新增/修改英文文案后，跑 `node scripts/build-data.mjs --dump-strings` 导出待译清单 → 人工/代理翻译 → 合并回 `apply-locales.mjs` 识别的文件 → `node scripts/apply-locales.mjs && node scripts/build-data.mjs`。
- 未翻译的串自动回退英文（与原站行为一致），不会构建失败。

- ⚠️ `build-data.mjs` 里的 `factory` 字段是**内部原厂型号对照，绝不对外**（不写入 data.ts、不进 TDS、不进报价单）。对外型号映射表归档于工作区 `business-roles/factory-liaison/型号映射-HN对外.md`。

## 结构

- **双层结构**：`/` SPA（8 视图，Zustand 切换 + **URL hash 同步**：`#/contact`、`#/products/CAT-01` 可深链，浏览器前进后退可用）+ **静态多路由 SEO 层**：
  - `/[locale]/` — **五语静态首页**（独立 title/desc/canonical + hreflang + JSON-LD）
  - `/[locale]/products/[model]/` — 48 型号 × 5 语 = 240 页，每页独立 title/description/**self-canonical** + **hreflang 五语互链 + x-default** + Product/Breadcrumb JSON-LD，阿语页 RTL；页内**"询盘此型号" mailto/WhatsApp 按钮**（主题自动带型号）
  - `/[locale]/certs/` — 证书专页 ×5
  - `src/app/sitemap.ts` — 构建时生成 sitemap（59 URL + 300 条 xhtml:link 语言 alternate）；`public/robots.txt` 带 Sitemap 行
- **TDS PDF 下载**：5 个拳头型号（HN-AC-201/302/405、HN-HT-200、HN-FL-101）英文版单页 TDS，`public/tds/`；挂载清单在 build-data 的 `tdsPdfs`（⚠️ 必须与 public/tds/ 实际 PDF 一致，否则按钮 404）
- **联系表单**：mailto 主渠道 + 成功页三兜底（WhatsApp 预填 / 邮件 / 复制文本），`whatsappDigits()` 防字段缺失崩溃，询盘摘要按访客语言本地化——询盘永不静默丢失
- **语言深链**：SPA 支持 `?lang=xx` 覆盖 localStorage 语言（静态页 CTA 用它带语言跳转）
- 注意：多路由静态页的界面文案在 `src/lib/ssr-i18n.ts`（独立于客户端 i18n.ts）

## 品牌标识（HN monogram，2026-12-11）

- 厂区围墙上的 **红 H + 藏蓝 N** 立体标识已抠成透明底 PNG：`public/images/logo-hn.png`（264×232，4× 放大供高清屏）。
- 抠图脚本：`python scripts/build-logo-mark.py <源图> [输出]` —— 按行估算照片背景色，做 alpha 合成（`a = (obs−bg)·(mark−bg)/|mark−bg|²`）并反解颜色，边缘不带浅蓝底色。
- 出现位置：页头（`site-header.tsx`）、页脚（`site-footer.tsx`，深色底垫白底牌，否则藏蓝 N 会糊掉）、静态语言页 `/[locale]/` 与型号页 `/[locale]/products/[model]/` 的页头标识。
- 站点图标：`public/icon.png`（512）、`public/apple-icon.png`（180）、`public/favicon.ico`（16/32/48）；`layout.tsx` 的 `icons` 与 Organization JSON-LD 的 `logo` 都指向新图标。旧的 `favicon.svg` / `logo.svg`（后者是从未被引用的旧标识）已删除。

## 色卡中心（Colour Cards，2026-12-06 新增）

建筑墙面涂料（CAT-05）类目页内的色卡专区：15 个系列、1231 个色号（439 外墙仿石 + 792 室内质感）。
**色卡不占顶部主导航**——只在「产品 → 建筑墙面涂料（CAT-05）」下面进入，CAT-05 页面内嵌的是**全量**色卡库（分类速览条 + 15 系列对照表 + 完整浏览器），不再是 12 张预览。
`#/colours` 独立色卡页已删除（避免两处色卡库并存漂移），全站唯一入口是「产品 → 建筑墙面涂料（CAT-05）」，深链 `#/products/CAT-05`。
通用纯色卡库（HN-Cxx，2000 个色号）已按产品要求整体移除——数据分片、分类入口、系列元数据与型号映射全部不再生成。

- **数据分层**：
  - `src/lib/colour-cards.ts` — **生成文件**，只放系列元数据（slug / 宏源系列名 / 描述 / 数量），由 `scripts/build-colour-cards.py` 产出。
  - `public/data/colour-cards/<slug>.json` — 按系列分片的色卡数据（15 片 + index.json，合计 ~600 KB，含五语文案），前端按需 fetch，首屏包体不膨胀。
  - `public/images/colour-cards/<slug>/<code>.jpg` — 1231 张纹理图，统一压到 512px / q80（31.4 MB）。
  - `public/images/colour-cards-large/<slug>/<code>.{jpg,png}` — **原图字节直出**（1231 张，139.8 MB，保留原始扩展名：281 张是 PNG），点击色卡弹窗用；不重编码（重编码反而更大）。
- **点击放大**：弹出**原图**（源站字节直出，未经二次编码），默认按**原始像素 1:1** 显示，右上角可切「适应窗口」；弹窗内标注原图分辨率。`←/→` 翻页、`Esc` 或点背景关闭。弹窗用 `createPortal` 挂到 `document.body`——色卡浏览器在 `.reveal` 里，它带 `transform`，会让 `position: fixed` 失效。
  - ⚠️ 上游 `getPhotoByFilename` 端点忽略一切尺寸参数、也没有更高分辨率版本，现有文件即该系列的**最大可用分辨率**；部分系列原图本身偏小（`wash-stone` 128×97、`multi-tone` 150×139），要真正大图只能重拍或索取厂家高清图。
- **系列命名与型号**：全部使用宏源自有体系（`HN-STxx` 外墙仿石 / `HN-TXxx` 室内质感），不含任何原厂品牌字样或型号。
- **色卡分类 ↔ 宏源产品型号**（`src/lib/colour-card-models.ts`，手写，勿手改生成物）：
  - `HN-ST` 外墙仿石质感 → `HN-AR-803`（仿石外墙系统）
  - `HN-TX` 室内质感漆 → 无固定型号，**按项目选型**（定制工程质感漆）
  - ⚠️ 只写有 TDS 依据的型号；新增对应关系前先确认该型号技术说明支持该饰面。
- **界面呈现**：`ColourCardIndex`（分类速览条：两分类 + 型号芯片，页头可见）＋ `ColourCardSeriesTable`（15 系列 × 色号数 × 适用型号 对照表）＋ 系列头「适用型号」行；型号芯片深链到 `/{locale}/products/{型号小写}/` 静态页。
- **五语**：系列名/描述、效果族、97 个石漆色名、色相与色调全部补齐 es/ar（生成器内维护）；界面文案 es/ar 内联在 `src/lib/i18n.ts`。
- **重建**：

```bash
python scripts/build-colour-cards.py    # 从本地镜像重新生成色卡数据与图片
python scripts/scan-vendor-traces.py    # 扫描原厂品牌残留，必须 0 hard trace
```

- **校验**：`python scripts/verify-colour-cards.py <url> <outdir>` 截图 + 破图/控制台统计；`python scripts/test-colour-cards-interactions.py` 分组切换 / 系列切换 / 搜索 / 加载更多 / CAT-05 预览回归；`python scripts/shoot-top-fold.py <url> <out.png> [wait] [w] [h]` 量测手机首屏可见内容。
- **扫描器硬指标**（`scan-vendor-traces.py`，必须 0）：品牌词 / 原厂料号（`DZMYS·MYJS·MYBK·MYC·MYT·MYH·MYK·ZSA·CSA·MCS`）/ CDN 文件名 / 原厂专属系列名 / **颜料配方与包装重量**（`30#80g/kg`、`8# 2g/Kg`、`20KG`）/ **非中文字段里出现中文**。
- ⚠️ 纹理卡按实拍图渲染；**屏幕色与实物涂装存在色差**，选型以色号 + A5 实物样板为准。

## 部署（GitHub Actions 构建 main → Pages）

- 源码整树推到 main（替换全部旧文件，清除历史垃圾），push 触发 `.github/workflows/deploy.yml` 自动构建发布。需 Fine-grained PAT（仅本仓库，Contents: Read and write）：

```bash
set GITHUB_TOKEN=github_pat_xxx&& node scripts/deploy-main.mjs
```

- Actions 进度：https://github.com/hogoshi2023-pixel/HN/actions ；线上 2–4 分钟生效。
- 本地想直接发产物（备用）：`set GH_PAGES=1&& npx next build && node scripts/fix-html-lang.mjs && set GITHUB_TOKEN=...&& node scripts/deploy-gh-pages.mjs`（需 Pages 源为 gh-pages 分支）。
- ⚠️ 原仓库历史提交含原厂型号与旧版虚构内容——仓库现为 Public，建议改 Private 或重写历史。
