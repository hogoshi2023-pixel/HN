import type { LStr } from "./i18n";

/**
 * HONG NGUYEN colour-card library — series metadata.
 *
 * The full swatch dataset (1 200+ texture swatches) lives in
 * public/data/colour-cards/<slug>.json and is fetched on demand, so the
 * first-paint bundle stays small.
 *
 * Rebuilt by scripts/build-colour-cards.py — do not edit by hand.
 */

export type ColourGroup = "stone" | "texture";

export type TextureCard = {
  kind: "texture";
  code: string;
  name: LStr;
  image: string;
  /** Full-resolution original, shown in the lightbox. */
  imageLarge: string;
  /** Pixel size of the original photo. */
  w: number;
  h: number;
  effect: LStr;
};

export type ColourCard = TextureCard;

export type ColourCardSeriesMeta = {
  slug: string;
  group: ColourGroup;
  code: string;
  title: LStr;
  desc: LStr;
  count: number;
};

export const COLOUR_GROUPS: { id: ColourGroup; label: LStr; code: string }[] = [
  { id: "stone", label: { en: "Exterior Stone-Effect", zh: "外墙仿石质感", vi: "Sơn đá ngoài trời", es: "Efecto piedra para exteriores", ar: "تأثير الحجر للواجهات الخارجية" }, code: "HN-ST" },
  { id: "texture", label: { en: "Interior Texture Finishes", zh: "室内质感漆", vi: "Sơn kết cấu trong nhà", es: "Texturas de interior", ar: "تشطيبات الملمس الداخلية" }, code: "HN-TX" },
];

export const colourCardSeries: ColourCardSeriesMeta[] = [
  {
    slug: "natural-stone",
    group: "stone",
    code: "HN-ST01",
    title: {"en": "Natural Stone Effect", "zh": "天然石纹", "vi": "Hiệu ứng đá tự nhiên", "es": "Efecto piedra natural", "ar": "تأثير الحجر الطبيعي"},
    desc: {"en": "Aggregated mineral stone-effect — the classic textured finish for exterior façades.", "zh": "骨料型天然石质感涂料——外墙立面最经典的质感做法。", "vi": "Sơn đá tự nhiên dạng hạt khoáng — lớp hoàn thiện kết cấu kinh điển cho mặt tiền ngoài trời.", "es": "Efecto piedra con árido mineral — el acabado texturizado clásico para fachadas exteriores.", "ar": "تأثير حجري بحصى معدني — التشطيب الكلاسيكي ذي الملمس للواجهات الخارجية."},
    count: 100,
  },
  {
    slug: "six-tone-stone",
    group: "stone",
    code: "HN-ST02",
    title: {"en": "Six-Tone Stone", "zh": "六色仿石", "vi": "Sơn đá sáu sắc", "es": "Piedra de seis tonos", "ar": "حجر بستة ألوان"},
    desc: {"en": "Fine multi-colour aggregate that reads as natural stone from a distance and as texture up close.", "zh": "细腻多色骨料，远看如天然石材，近看呈现丰富肌理。", "vi": "Cốt liệu nhiều màu mịn: nhìn xa như đá tự nhiên, nhìn gần thấy rõ bề mặt.", "es": "Árido multicolor fino que a distancia se ve como piedra natural y de cerca como textura.", "ar": "حصى متعدد الألوان ناعم يبدو من بعيد كحجر طبيعي ومن قريب كملمس."},
    count: 72,
  },
  {
    slug: "long-life-stone",
    group: "stone",
    code: "HN-ST03",
    title: {"en": "Long-Life Stone", "zh": "长效仿石", "vi": "Sơn đá bền lâu", "es": "Piedra de larga duración", "ar": "حجر طويل العمر"},
    desc: {"en": "A high-adhesion stone system formulated for exposed walls and harsh weather cycles.", "zh": "高附着石质体系，针对外墙暴露面与恶劣气候循环配方设计。", "vi": "Hệ đá bám tốt, thiết kế cho tường hở và chu kỳ khí hậu khắc nghiệt.", "es": "Sistema de piedra de alta adherencia formulado para muros expuestos y ciclos climáticos severos.", "ar": "نظام حجري عالي التصاق مصمم للجدران المكشوفة ودورات الطقس القاسية."},
    count: 30,
  },
  {
    slug: "mirror-water",
    group: "stone",
    code: "HN-ST04",
    title: {"en": "Mirror Water-Spray", "zh": "镜面水包水", "vi": "Sơn phun nước gương", "es": "Multicolor con efecto espejo", "ar": "ألوان متعددة بتأثير مرآتي"},
    desc: {"en": "Water-spray multicolour with a mirrored float effect — depth without the weight of real stone.", "zh": "水包水多彩工艺搭配镜面浮雕效果——无需真石材重量亦有景深感。", "vi": "Phun nước đa màu với hiệu ứng nổi gương — chiều sâu mà không nặng như đá thật.", "es": "Multicolor por pulverización con efecto espejo flotante — profundidad sin el peso de la piedra real.", "ar": "ألوان متعددة بالرش مع تأثير المرآة — عمق بلا وزن الحجر الحقيقي."},
    count: 48,
  },
  {
    slug: "crystal-stone",
    group: "stone",
    code: "HN-ST05",
    title: {"en": "Crystal Stone", "zh": "臻晶仿石", "vi": "Đá tinh thể", "es": "Piedra cristalina", "ar": "حجر بلوري"},
    desc: {"en": "Fine crystal aggregate with a tight, glossy stone face for premium façades.", "zh": "细腻晶粒骨料，饰面致密光亮，适合高端外墙项目。", "vi": "Hạt tinh thể mịn với bề mặt đá chặt và bóng, hợp mặt tiền cao cấp.", "es": "Árido cristalino fino con una superficie de piedra compacta y brillante para fachadas premium.", "ar": "حصى بلوري ناعم بسطح حجري متماسك ولامع للواجهات الفاخرة."},
    count: 30,
  },
  {
    slug: "crown-crystal",
    group: "stone",
    code: "HN-ST06",
    title: {"en": "Crown Crystal", "zh": "冠晶仿石", "vi": "Đá pha lê vương miện", "es": "Cristal corona", "ar": "كريستال التاج"},
    desc: {"en": "Crown-grade crystal finish — the premium tier of the stone-effect range.", "zh": "冠级晶面质感——仿石系列中的高端档位。", "vi": "Hoàn thiện pha lê cấp cao — phân khúc cao cấp của dòng sơn đá.", "es": "Acabado cristalino de calidad corona — el nivel superior de la gama de efecto piedra.", "ar": "تشطيب بلوري بمستوى التاج — الفئة الفاخرة من مجموعة تأثير الحجر."},
    count: 27,
  },
  {
    slug: "machined-crystal",
    group: "stone",
    code: "HN-ST07",
    title: {"en": "Machined Crystal", "zh": "金工晶仿石", "vi": "Đá pha lê cơ khí", "es": "Cristal mecanizado", "ar": "كريستال مصنّع"},
    desc: {"en": "Sawn crystal pattern for contemporary, engineered elevation designs.", "zh": "切割晶面纹样，适配现代工程化立面设计。", "vi": "Hoa văn pha lê cưa cho thiết kế mặt tiền hiện đại theo phong cách công nghiệp.", "es": "Patrón cristalino aserrado para diseños de alzado contemporáneos e industriales.", "ar": "نقشة كريستالية منصفّرة لتصاميم واجهات معاصرة ومصمّمة هندسياً."},
    count: 20,
  },
  {
    slug: "jade-stone",
    group: "stone",
    code: "HN-ST08",
    title: {"en": "Jade Texture", "zh": "玉石肌理", "vi": "Vân ngọc", "es": "Textura jade", "ar": "ملمس اليشم"},
    desc: {"en": "Jade-toned aggregate with a soft sheen — subtle luxury for residential elevations.", "zh": "玉石调骨料带柔和光泽——为住宅立面带来不张扬的质感。", "vi": "Cốt liệu tông ngọc trai với ánh nhẹ — sang trọng tinh tế cho mặt tiền nhà ở.", "es": "Árido en tonos jade con un brillo suave — lujo discreto en alzados residenciales.", "ar": "حصى بدرجات اليشم مع بريق ناعم — فخامة هادئة للواجهات السكنية."},
    count: 19,
  },
  {
    slug: "multi-tone",
    group: "stone",
    code: "HN-ST09",
    title: {"en": "Multi-Tone Stone", "zh": "多色仿石", "vi": "Sơn đá đa sắc", "es": "Piedra multicolor", "ar": "حجر متعدد الألوان"},
    desc: {"en": "Blended multi-colour aggregates for elevation designs that need more depth than a single shade.", "zh": "混色骨料方案，为需要比单一色号更深层次的立面设计准备。", "vi": "Cốt liệu trộn nhiều màu cho thiết kế mặt tiền cần chiều sâu hơn một tông màu đơn.", "es": "Áridos multicolor mezclados para diseños de alzado que necesitan más profundidad que un solo tono.", "ar": "حصى متعدد الألوان مخلوط لتصاميم واجهات تحتاج عمقاً أكبر من درجة لونية واحدة."},
    count: 61,
  },
  {
    slug: "washed-stone",
    group: "stone",
    code: "HN-ST10",
    title: {"en": "Washed Stone Texture", "zh": "洗石肌理", "vi": "Vân đá rửa nước", "es": "Textura de piedra lavada", "ar": "ملمس الحجر المغسول"},
    desc: {"en": "Washed-stone rendering in fine, medium and coarse grain — the flecked face of exposed aggregate.", "zh": "水洗石质感，分细砂、中砂与粗砂三种颗粒面层。", "vi": "Kỹ thuật đá rửa nước với hạt mịn, trung và thô — tái tạo bề mặt lấm tấm của bê tống lộ đá.", "es": "Revoco de piedra lavada en grano fino, medio y grueso — la cara moteada del árido expuesto.", "ar": "تلبيسة حجر مغسول بحبيبات ناعمة ومتوسطة وخشنة — الوجه المرقّط للحصى المكشوف."},
    count: 32,
  },
  {
    slug: "metallic",
    group: "texture",
    code: "HN-TX01",
    title: {"en": "Metallic Finish", "zh": "金属质感", "vi": "Hoàn thiện kim loại", "es": "Acabado metálico", "ar": "تشطيب معدني"},
    desc: {"en": "Metallic and pearlescent effects that shift with the light.", "zh": "随光线变化的金属与珠光效果。", "vi": "Hiệu ứng kim loại và ngọc trai thay đổi theo ánh sáng.", "es": "Efectos metálicos y perlados que cambian con la luz.", "ar": "تأثيرات معدنية ولؤلؤية تتغيّر مع الضوء."},
    count: 272,
  },
  {
    slug: "solid-texture",
    group: "texture",
    code: "HN-TX02",
    title: {"en": "Solid Texture", "zh": "纯色质感", "vi": "Kết cấu màu đặc", "es": "Textura de color sólido", "ar": "ملمس اللون الصلب"},
    desc: {"en": "Solid-colour texture coats — matte depth and soft-touch surfaces.", "zh": "纯色质感涂层——哑光厚度与柔和触感表面。", "vi": "Sơn kết cấu màu đặc — bề dày mờ và bề mặt mềm mại.", "es": "Capas de textura de color sólido — profundidad mate y superficies de tacto suave.", "ar": "طبقات ملمس بلون صلب — عمق مطفي وأسطح بملمس ناعم."},
    count: 215,
  },
  {
    slug: "crystal-texture",
    group: "texture",
    code: "HN-TX03",
    title: {"en": "Crystal Texture", "zh": "晶石质感", "vi": "Kết cấu tinh thể", "es": "Textura cristalina", "ar": "ملمس كريستالي"},
    desc: {"en": "Crystal and diamond finishes with a hard, luminous stone face.", "zh": "晶石与钻石质感，饰面坚硬通透。", "vi": "Hoàn thiện tinh thể và kim cương với bề mặt đá cứng sáng.", "es": "Acabados cristalinos y de diamante con una superficie de piedra dura y luminosa.", "ar": "تشطيبات كريستالية وألماسية بسطح حجري صلب ومتوهج."},
    count: 123,
  },
  {
    slug: "art-stone",
    group: "texture",
    code: "HN-TX04",
    title: {"en": "Artistic Stone", "zh": "艺术石纹", "vi": "Đá nghệ thuật", "es": "Piedra artística", "ar": "حجر فني"},
    desc: {"en": "Microcement, sintered-stone and mineral-plaster effects for statement interiors.", "zh": "微水泥、岩板石与矿物灰泥质感，用于打造主视觉室内空间。", "vi": "Hiệu ứng xi măng vi, đá tấm và vữa khoáng cho nội thất nổi bật.", "es": "Efectos de microcemento, piedra sinterizada y enlucido mineral para interiores con carácter.", "ar": "تأثيرات الميكروسمنت والحجر المضغوط والجبس المعدني للديكورات الداخلية ذات الحضور."},
    count: 111,
  },
  {
    slug: "texture-finish",
    group: "texture",
    code: "HN-TX05",
    title: {"en": "Textured Finish", "zh": "肌理质感", "vi": "Hoàn thiện nổi bề mặt", "es": "Acabado texturizado", "ar": "تشطيب ذو ملمس"},
    desc: {"en": "Shell, sand and shadow-play textures with a hand-applied feel.", "zh": "贝壳、砂粒与皮影肌理，呈现手工涂抹的触感。", "vi": "Kết cấu vỏ sò, cát và múa rối bóng với cảm giác cầm tay thủ công.", "es": "Texturas de concha, arena y juego de sombras con acabado de aplicación manual.", "ar": "ملمسات الصدف والرمل وظلال اللعب بإحساس التطبيق اليدوي."},
    count: 71,
  },
];

export const colourCardTotal = colourCardSeries.reduce(
  (n, s) => n + s.count,
  0
);
