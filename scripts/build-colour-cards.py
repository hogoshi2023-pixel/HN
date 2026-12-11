# -*- coding: utf-8 -*-
"""Build the HONG NGUYEN colour-card library from the local Maydos mirror.

Source (read-only) : maydos-painting-web/data/**  +  maydos-painting-web/remote/**
Output              :
  HN-main/public/data/colour-cards.json                   all swatches, by series
  HN-main/public/images/colour-cards/<slug>/<code>.jpg    texture swatches (512px)
  HN-main/src/lib/colour-cards.ts                          series metadata only

Every vendor string is dropped: series / effect names are replaced by HONG
NGUYEN's own naming, and vendor codes (MYK*, CSA*, ZSA*, 6D/9D, colorCode,
paintCode) are replaced by HONG NGUYEN series codes.

Run:  python scripts/build-colour-cards.py
"""
import json
import os
import re
import shutil
import sys

from PIL import Image

MIRROR = r'G:\program\Scrapling-0.4.9\新建文件夹\maydos-painting-web'
HN = r'G:\program\Scrapling-0.4.9\新建文件夹\HN-site-live\HN-main'
LISTS = os.path.join(MIRROR, 'data', 'lists')
DETAILS = os.path.join(MIRROR, 'data')
REMOTE = os.path.join(
    MIRROR, 'remote', 'appletbg.maydos.com.cn', 'public', 'getPhotoByFilename')
OUT_DATA = os.path.join(HN, 'public', 'data', 'colour-cards')
OUT_IMG = os.path.join(HN, 'public', 'images', 'colour-cards')
OUT_IMG_LARGE = os.path.join(HN, 'public', 'images', 'colour-cards-large')
OUT_TS = os.path.join(HN, 'src', 'lib', 'colour-cards.ts')

THUMB = 512
JPEG_Q = 80

# --------------------------------------------------------------------------
# HONG NGUYEN series (vendor names removed)
# --------------------------------------------------------------------------
SERIES = [
    # ---- exterior stone-effect ------------------------------------------
    dict(slug='natural-stone', group='stone', code='HN-ST01',
         title=dict(en='Natural Stone Effect', zh='天然石纹', vi='Hiệu ứng đá tự nhiên',
                    es='Efecto piedra natural', ar='تأثير الحجر الطبيعي'),
         desc=dict(en='Aggregated mineral stone-effect — the classic textured finish for exterior façades.',
                   zh='骨料型天然石质感涂料——外墙立面最经典的质感做法。',
                   vi='Sơn đá tự nhiên dạng hạt khoáng — lớp hoàn thiện kết cấu kinh điển cho mặt tiền ngoài trời.',
                   es='Efecto piedra con árido mineral — el acabado texturizado clásico para fachadas exteriores.',
                   ar='تأثير حجري بحصى معدني — التشطيب الكلاسيكي ذي الملمس للواجهات الخارجية.')),
    dict(slug='six-tone-stone', group='stone', code='HN-ST02',
         title=dict(en='Six-Tone Stone', zh='六色仿石', vi='Sơn đá sáu sắc',
                    es='Piedra de seis tonos', ar='حجر بستة ألوان'),
         desc=dict(en='Fine multi-colour aggregate that reads as natural stone from a distance and as texture up close.',
                   zh='细腻多色骨料，远看如天然石材，近看呈现丰富肌理。',
                   vi='Cốt liệu nhiều màu mịn: nhìn xa như đá tự nhiên, nhìn gần thấy rõ bề mặt.',
                   es='Árido multicolor fino que a distancia se ve como piedra natural y de cerca como textura.',
                   ar='حصى متعدد الألوان ناعم يبدو من بعيد كحجر طبيعي ومن قريب كملمس.')),
    dict(slug='long-life-stone', group='stone', code='HN-ST03',
         title=dict(en='Long-Life Stone', zh='长效仿石', vi='Sơn đá bền lâu',
                    es='Piedra de larga duración', ar='حجر طويل العمر'),
         desc=dict(en='A high-adhesion stone system formulated for exposed walls and harsh weather cycles.',
                   zh='高附着石质体系，针对外墙暴露面与恶劣气候循环配方设计。',
                   vi='Hệ đá bám tốt, thiết kế cho tường hở và chu kỳ khí hậu khắc nghiệt.',
                   es='Sistema de piedra de alta adherencia formulado para muros expuestos y ciclos climáticos severos.',
                   ar='نظام حجري عالي التصاق مصمم للجدران المكشوفة ودورات الطقس القاسية.')),
    dict(slug='mirror-water', group='stone', code='HN-ST04',
         title=dict(en='Mirror Water-Spray', zh='镜面水包水', vi='Sơn phun nước gương',
                    es='Multicolor con efecto espejo', ar='ألوان متعددة بتأثير مرآتي'),
         desc=dict(en='Water-spray multicolour with a mirrored float effect — depth without the weight of real stone.',
                   zh='水包水多彩工艺搭配镜面浮雕效果——无需真石材重量亦有景深感。',
                   vi='Phun nước đa màu với hiệu ứng nổi gương — chiều sâu mà không nặng như đá thật.',
                   es='Multicolor por pulverización con efecto espejo flotante — profundidad sin el peso de la piedra real.',
                   ar='ألوان متعددة بالرش مع تأثير المرآة — عمق بلا وزن الحجر الحقيقي.')),
    dict(slug='crystal-stone', group='stone', code='HN-ST05',
         title=dict(en='Crystal Stone', zh='臻晶仿石', vi='Đá tinh thể',
                    es='Piedra cristalina', ar='حجر بلوري'),
         desc=dict(en='Fine crystal aggregate with a tight, glossy stone face for premium façades.',
                   zh='细腻晶粒骨料，饰面致密光亮，适合高端外墙项目。',
                   vi='Hạt tinh thể mịn với bề mặt đá chặt và bóng, hợp mặt tiền cao cấp.',
                   es='Árido cristalino fino con una superficie de piedra compacta y brillante para fachadas premium.',
                   ar='حصى بلوري ناعم بسطح حجري متماسك ولامع للواجهات الفاخرة.')),
    dict(slug='crown-crystal', group='stone', code='HN-ST06',
         title=dict(en='Crown Crystal', zh='冠晶仿石', vi='Đá pha lê vương miện',
                    es='Cristal corona', ar='كريستال التاج'),
         desc=dict(en='Crown-grade crystal finish — the premium tier of the stone-effect range.',
                   zh='冠级晶面质感——仿石系列中的高端档位。',
                   vi='Hoàn thiện pha lê cấp cao — phân khúc cao cấp của dòng sơn đá.',
                   es='Acabado cristalino de calidad corona — el nivel superior de la gama de efecto piedra.',
                   ar='تشطيب بلوري بمستوى التاج — الفئة الفاخرة من مجموعة تأثير الحجر.')),
    dict(slug='machined-crystal', group='stone', code='HN-ST07',
         title=dict(en='Machined Crystal', zh='金工晶仿石', vi='Đá pha lê cơ khí',
                    es='Cristal mecanizado', ar='كريستال مصنّع'),
         desc=dict(en='Sawn crystal pattern for contemporary, engineered elevation designs.',
                   zh='切割晶面纹样，适配现代工程化立面设计。',
                   vi='Hoa văn pha lê cưa cho thiết kế mặt tiền hiện đại theo phong cách công nghiệp.',
                   es='Patrón cristalino aserrado para diseños de alzado contemporáneos e industriales.',
                   ar='نقشة كريستالية منصفّرة لتصاميم واجهات معاصرة ومصمّمة هندسياً.')),
    dict(slug='jade-stone', group='stone', code='HN-ST08',
         title=dict(en='Jade Texture', zh='玉石肌理', vi='Vân ngọc',
                    es='Textura jade', ar='ملمس اليشم'),
         desc=dict(en='Jade-toned aggregate with a soft sheen — subtle luxury for residential elevations.',
                   zh='玉石调骨料带柔和光泽——为住宅立面带来不张扬的质感。',
                   vi='Cốt liệu tông ngọc trai với ánh nhẹ — sang trọng tinh tế cho mặt tiền nhà ở.',
                   es='Árido en tonos jade con un brillo suave — lujo discreto en alzados residenciales.',
                   ar='حصى بدرجات اليشم مع بريق ناعم — فخامة هادئة للواجهات السكنية.')),
    dict(slug='multi-tone', group='stone', code='HN-ST09',
         title=dict(en='Multi-Tone Stone', zh='多色仿石', vi='Sơn đá đa sắc',
                    es='Piedra multicolor', ar='حجر متعدد الألوان'),
         desc=dict(en='Blended multi-colour aggregates for elevation designs that need more depth than a single shade.',
                   zh='混色骨料方案，为需要比单一色号更深层次的立面设计准备。',
                   vi='Cốt liệu trộn nhiều màu cho thiết kế mặt tiền cần chiều sâu hơn một tông màu đơn.',
                   es='Áridos multicolor mezclados para diseños de alzado que necesitan más profundidad que un solo tono.',
                   ar='حصى متعدد الألوان مخلوط لتصاميم واجهات تحتاج عمقاً أكبر من درجة لونية واحدة.')),
    dict(slug='washed-stone', group='stone', code='HN-ST10',
         title=dict(en='Washed Stone Texture', zh='洗石肌理', vi='Vân đá rửa nước',
                    es='Textura de piedra lavada', ar='ملمس الحجر المغسول'),
         desc=dict(en='Washed-stone rendering in fine, medium and coarse grain — the flecked face of exposed aggregate.',
                   zh='水洗石质感，分细砂、中砂与粗砂三种颗粒面层。',
                   vi='Kỹ thuật đá rửa nước với hạt mịn, trung và thô — tái tạo bề mặt lấm tấm của bê tống lộ đá.',
                   es='Revoco de piedra lavada en grano fino, medio y grueso — la cara moteada del árido expuesto.',
                   ar='تلبيسة حجر مغسول بحبيبات ناعمة ومتوسطة وخشنة — الوجه المرقّط للحصى المكشوف.')),

    # ---- interior texture / decorative ----------------------------------
    dict(slug='metallic', group='texture', code='HN-TX01',
         title=dict(en='Metallic Finish', zh='金属质感', vi='Hoàn thiện kim loại',
                    es='Acabado metálico', ar='تشطيب معدني'),
         desc=dict(en='Metallic and pearlescent effects that shift with the light.',
                   zh='随光线变化的金属与珠光效果。',
                   vi='Hiệu ứng kim loại và ngọc trai thay đổi theo ánh sáng.',
                   es='Efectos metálicos y perlados que cambian con la luz.',
                   ar='تأثيرات معدنية ولؤلؤية تتغيّر مع الضوء.')),
    dict(slug='solid-texture', group='texture', code='HN-TX02',
         title=dict(en='Solid Texture', zh='纯色质感', vi='Kết cấu màu đặc',
                    es='Textura de color sólido', ar='ملمس اللون الصلب'),
         desc=dict(en='Solid-colour texture coats — matte depth and soft-touch surfaces.',
                   zh='纯色质感涂层——哑光厚度与柔和触感表面。',
                   vi='Sơn kết cấu màu đặc — bề dày mờ và bề mặt mềm mại.',
                   es='Capas de textura de color sólido — profundidad mate y superficies de tacto suave.',
                   ar='طبقات ملمس بلون صلب — عمق مطفي وأسطح بملمس ناعم.')),
    dict(slug='crystal-texture', group='texture', code='HN-TX03',
         title=dict(en='Crystal Texture', zh='晶石质感', vi='Kết cấu tinh thể',
                    es='Textura cristalina', ar='ملمس كريستالي'),
         desc=dict(en='Crystal and diamond finishes with a hard, luminous stone face.',
                   zh='晶石与钻石质感，饰面坚硬通透。',
                   vi='Hoàn thiện tinh thể và kim cương với bề mặt đá cứng sáng.',
                   es='Acabados cristalinos y de diamante con una superficie de piedra dura y luminosa.',
                   ar='تشطيبات كريستالية وألماسية بسطح حجري صلب ومتوهج.')),
    dict(slug='art-stone', group='texture', code='HN-TX04',
         title=dict(en='Artistic Stone', zh='艺术石纹', vi='Đá nghệ thuật',
                    es='Piedra artística', ar='حجر فني'),
         desc=dict(en='Microcement, sintered-stone and mineral-plaster effects for statement interiors.',
                   zh='微水泥、岩板石与矿物灰泥质感，用于打造主视觉室内空间。',
                   vi='Hiệu ứng xi măng vi, đá tấm và vữa khoáng cho nội thất nổi bật.',
                   es='Efectos de microcemento, piedra sinterizada y enlucido mineral para interiores con carácter.',
                   ar='تأثيرات الميكروسمنت والحجر المضغوط والجبس المعدني للديكورات الداخلية ذات الحضور.')),
    dict(slug='texture-finish', group='texture', code='HN-TX05',
         title=dict(en='Textured Finish', zh='肌理质感', vi='Hoàn thiện nổi bề mặt',
                    es='Acabado texturizado', ar='تشطيب ذو ملمس'),
         desc=dict(en='Shell, sand and shadow-play textures with a hand-applied feel.',
                   zh='贝壳、砂粒与皮影肌理，呈现手工涂抹的触感。',
                   vi='Kết cấu vỏ sò, cát và múa rối bóng với cảm giác cầm tay thủ công.',
                   es='Texturas de concha, arena y juego de sombras con acabado de aplicación manual.',
                   ar='ملمسات الصدف والرمل وظلال اللعب بإحساس التطبيق اليدوي.')),
]

BY_SLUG = {s['slug']: s for s in SERIES}

# domestic (stone-paint) catalogue family -> series slug
DOM_MAP = {
    '真石漆': 'natural-stone',
    '6D美石漆': 'six-tone-stone',
    '9D久石漆': 'long-life-stone',
    '镜面多彩': 'mirror-water',
    '臻晶石': 'crystal-stone',
    '荣耀冠晶石': 'crown-crystal',
    '金工冠晶石': 'machined-crystal',
    '昆仑玉石': 'jade-stone',
}

# export catalogue: (seriesb, product) -> series slug
OVER_MAP = {
    ('真石漆', '真石漆'): 'natural-stone',
    ('水包砂', 'CSA'): 'multi-tone',
    ('水包砂', '其他'): 'multi-tone',
    ('水包砂', '6D美石漆'): 'six-tone-stone',
    ('水包砂', '9D久石漆'): 'long-life-stone',
    ('水包砂', '臻晶石'): 'crystal-stone',
    ('水包砂', '荣耀冠晶石'): 'crown-crystal',
    ('水包砂', '金工冠晶石'): 'machined-crystal',
    ('水包砂', '昆仑玉石'): 'jade-stone',
    ('镜面多彩（水包水）', 'CSA'): 'mirror-water',
    ('水洗石', 'Washed Stone Fine Sand'): 'washed-stone',
    ('水洗石', 'Washed Stone Medium Sand'): 'washed-stone',
    ('水洗石', 'Washed Stone Coarse Sand'): 'washed-stone',
}

# washed-stone grain label (vendor product -> HN label)
GRAIN_LABEL = {
    'Washed Stone Fine Sand': dict(en='Fine Sand', zh='细砂', vi='Hạt mịn', es='Arena fina', ar='رمل ناعم'),
    'Washed Stone Medium Sand': dict(en='Medium Sand', zh='中砂', vi='Hạt trung', es='Arena media', ar='رمل متوسط'),
    'Washed Stone Coarse Sand': dict(en='Coarse Sand', zh='粗砂', vi='Hạt thô', es='Arena gruesa', ar='رمل خشن'),
}

# interior texture effect families (vendor product -> HONG NGUYEN naming)
EFFECTS = {
    '金属': {
        '珠光砂绒': dict(en='Pearl Sand Grain', zh='珠光砂纹', vi='Vân cát ngọc trai', es='Grano de perla', ar='حبيبات لؤلؤية'),
        '天鹅绒': dict(en='Velvet Finish', zh='绒面质感', vi='Bề mặt nhung', es='Acabado terciopelo', ar='تشطيب مخملي'),
        '金属砂绒': dict(en='Metallic Sand Grain', zh='金属砂纹', vi='Vân cát kim loại', es='Grano metálico', ar='حبيبات معدنية'),
        '丝绸': dict(en='Silk Lustre', zh='丝光质感', vi='Ánh lụa', es='Brillo sedoso', ar='لمعة حريرية'),
        '莫伦特': dict(en='Gilded Sand Grain', zh='鎏金砂纹', vi='Vân cát ánh kim', es='Grano dorado', ar='حبيبات مذهّبة'),
        '莫伦特2代': dict(en='Gilded Sand Grain', zh='鎏金砂纹', vi='Vân cát ánh kim', es='Grano dorado', ar='حبيبات مذهّبة'),
        '幻晶砂': dict(en='Iridescent Crystal Grain', zh='幻光晶砂', vi='Vân tinh thể óng ánh', es='Grano cristalino iridiscente', ar='حبيبات بلورية متقزحة'),
    },
    '纯色': {
        '奢颜': dict(en='Soft Lustre Matte', zh='柔光哑面', vi='Ánh mờ mềm', es='Mate de brillo suave', ar='مطفأ بلمعة ناعمة'),
        '小羊皮': dict(en='Suede Finish', zh='麂皮质感', vi='Bề mặt da nhung', es='Acabado ante', ar='ملمس الجلد السويدي'),
        '肤感': dict(en='Skin Feel', zh='肌肤触感', vi='Cảm giác da', es='Tacto piel', ar='ملمس البشرة'),
        '瓷釉': dict(en='Glaze Lustre', zh='釉面光泽', vi='Ánh men sứ', es='Brillo de esmalte', ar='لمعة الطلاء الزجاجي'),
    },
    '晶石': {
        '微晶石': dict(en='Micro Crystal Texture', zh='微晶石纹', vi='Vân vi thạch', es='Textura microcristalina', ar='ملمس بلوري دقيق'),
        '臻晶钻': dict(en='Lustre Crystal', zh='曜晶石纹', vi='Vân tinh thể ánh sáng', es='Cristal brillante', ar='كريستال لامع'),
        '雅晶石': dict(en='Refined Crystal', zh='净晶石纹', vi='Vân tinh thể trong', es='Cristal refinado', ar='كريستال نقي'),
        '晶钻石': dict(en='Crystal Diamond', zh='晶钻纹理', vi='Vân kim cương', es='Textura diamante', ar='ملمس الألماس البلوري'),
        '陶晶钻': dict(en='Ceramic Crystal', zh='陶晶石纹', vi='Vân tinh thể gốm', es='Cristal cerámico', ar='كريستال خزفي'),
    },
    '肌理': {
        '贝壳岩': dict(en='Shell Texture', zh='贝壳肌理', vi='Vân vỏ sò', es='Textura de concha', ar='ملمس الصدف'),
        '瑞丽卡': dict(en='Sand Grain Texture', zh='沙粒肌理', vi='Vân hạt cát', es='Textura de grano de arena', ar='ملمس حبيبات الرمل'),
        '沙滩质感': dict(en='Fine Sand Texture', zh='细砂肌理', vi='Vân cát mịn', es='Textura de arena fina', ar='ملمس الرمل الناعم'),
        '皮影': dict(en='Shadow Grain Texture', zh='光影肌理', vi='Vân bóng đổ', es='Textura de sombras', ar='ملمس الظل'),
    },
    '艺术石材': {
        '无机微水泥': dict(en='Mineral Microcement', zh='矿物微水泥', vi='Xi măi vi khoáng', es='Microcemento mineral', ar='ميكروسمنت معدني'),
        '岩板石': dict(en='Sintered Stone Texture', zh='岩板石纹', vi='Vân đá tấm', es='Textura de piedra sinterizada', ar='ملمس الحجر المضغوط'),
        '微水泥': dict(en='Microcement Texture', zh='微水泥肌理', vi='Vân xi măng vi', es='Textura de microcemento', ar='ملمس الميكروسمنت'),
        '无机灰泥': dict(en='Mineral Plaster', zh='矿物灰泥', vi='Vữa khoáng', es='Enlucido mineral', ar='جبس معدني'),
        '无机灰泥(细砂)': dict(en='Mineral Plaster Fine', zh='矿物灰泥(细砂)', vi='Vữa khoáng mịn', es='Enlucido mineral fino', ar='جبس معدني ناعم'),
    },
}

# Stone-paint finish names -> EN / VI (colour designations, not brand names)
STONE_NAMES = {
    '三峡红': ('Sanxia Red', 'Đỏ Tam Giác'),
    '东方红': ('Oriental Red', 'Đỏ Phương Đông'),
    '东石白': ('Dongshi White', 'Trắng Đông Thạch'),
    '中国棕': ('China Brown', 'Nâu Trung Quốc'),
    '中式白麻': ('Chinese-Style White Grain', 'Trắng Hạt Trung Quốc'),
    '中式纯白': ('Chinese-Style Pure White', 'Trắng Tinh Trung Quốc'),
    '丹巴花': ('Danba Flower', 'Hoa Đanba'),
    '五莲红': ('Wulian Red', 'Đỏ Ngũ Liên'),
    '元帅红': ('Marshal Red', 'Đỏ Nguyên Soái'),
    '冰晶白麻': ('Ice Crystal White Grain', 'Trắng Hạt Băng Tinh'),
    '冰晶石': ('Ice Crystal', 'Đá Băng Tinh'),
    '凝脂玉': ('Rich Jade', 'Ngọc Mịn'),
    '南山青': ('Nanshan Green', 'Xanh Nam Sơn'),
    '卡其花': ('Khaki Flower', 'Hoa Khaki'),
    '卡麦黄': ('Kammai Yellow', 'Vàng Kammai'),
    '古韵棕': ('Ancient Charm Brown', 'Nâu Cổ Vẻ'),
    '和硕红': ('Heshuo Red', 'Đỏ Hợp Thạch'),
    '咖啡棕': ('Coffee Brown', 'Nâu Cà Phê'),
    '品质欧泊': ('Fine Opal', 'Ngọc Opal'),
    '啡点白': ('Coffee Dot White', 'Trắng Đốm Cà Phê'),
    '墨冰花': ('Ink Ice Bloom', 'Hoa Băng Mực'),
    '大浪白': ('Big Wave White', 'Trắng Sóng Lớn'),
    '天山红': ('Tianshan Red', 'Đỏ Thiên Sơn'),
    '天山黄': ('Tianshan Yellow', 'Vàng Thiên Sơn'),
    '安溪红': ('Anxi Red', 'Đỏ Anxi'),
    '山东白麻': ('Shandong White Grain', 'Trắng Hạt Sơn Đông'),
    '山锈石': ('Mountain Rust Stone', 'Đá Gỉ Núi'),
    '山青石': ('Mountain Green Stone', 'Đá Núi Xanh'),
    '巴厝白': ('Bazuo White', 'Trắng Ba Cuò'),
    '揭阳红': ('Jieyang Red', 'Đỏ Chiêu Dương'),
    '新中灰': ('New Chinese Grey', 'Xám Trung Quốc Mới'),
    '新中白': ('New Chinese White', 'Trắng Trung Quốc Mới'),
    '新中白麻': ('New Chinese White Grain', 'Trắng Hạt Trung Quốc Mới'),
    '新疆棕麻': ('Xinjiang Brown Grain', 'Nâu Hạt Tân Cương'),
    '映锈红': ('Reflective Rust Red', 'Đỏ Gỉ Phản Chiếu'),
    '暖阳黄': ('Warm Sun Yellow', 'Vàng Nắng Ấm'),
    '枫叶红': ('Maple Red', 'Đỏ Lá Đào'),
    '梨花白': ('Pear Blossom White', 'Trắng Hoa Lê'),
    '永定红': ('Yongding Red', 'Đỏ Vĩnh Định'),
    '沙特红': ('Saudi Red', 'Đỏ Ả Rập'),
    '洒金麻': ('Spangled Gold Grain', 'Hạt Vàng Rắc'),
    '流金麻': ('Flowing Gold Grain', 'Hạt Vàng Chảy'),
    '深咖': ('Dark Coffee', 'Cà Phê Đậm'),
    '灰白石': ('Grey White Stone', 'Đá Xám Trắng'),
    '灰麻石': ('Grey Grain Stone', 'Đá Xám Hạt'),
    '爵士白': ('Jazz White', 'Trắng Jazz'),
    '珍珠花': ('Pearl Flower', 'Hoa Ngọc Trai'),
    '珍珠麻': ('Pearl Grain', 'Hạt Ngọc Trai'),
    '白冰玉': ('White Ice Jade', 'Ngọc Băng Trắng'),
    '白月光': ('White Moonlight', 'Trắng Ánh Trăng'),
    '白玉金': ('White Jade Gold', 'Vàng Ngọc Bạch'),
    '白珠麻': ('White Pearl Grain', 'Hạt Trai Trắng'),
    '白麻石': ('White Grain Stone', 'Đá Trắng Hạt'),
    '皇室棕': ('Royal Brown', 'Nâu Hoàng Gia'),
    '皇家金': ('Royal Gold', 'Vàng Hoàng Gia'),
    '石井锈': ('Stone Well Rust', 'Gỉ Giếng Đá'),
    '石林灰麻': ('Stone Forest Grey Grain', 'Hạt Xám Đá Lâm'),
    '石林白': ('Stone Forest White', 'Trắng Đá Lâm'),
    '石棉红': ('Asbestos Red', 'Đỏ Amian'),
    '福鼎黑': ('Fuding Black', 'Đen Phúc Đỉnh'),
    '糖白玉': ('Sugar White Jade', 'Ngọc Trắng Đường'),
    '红锈石': ('Red Rust Stone', 'Đá Gỉ Đỏ'),
    '纯白': ('Pure White', 'Trắng Tinh'),
    '经典灰': ('Classic Grey', 'Xám Cổ Điển'),
    '经典白麻': ('Classic White Grain', 'Trắng Hạt Cổ Điển'),
    '绣山红': ('Embroidered Mountain Red', 'Đỏ Núi Thêu'),
    '罗兰红': ('Roland Red', 'Đỏ Roland'),
    '罗源红': ('Luoyuan Red', 'Đỏ Luoyuan'),
    '羊脂白玉': ('Mutton Fat White Jade', 'Ngọc Trắng Mỡ Dê'),
    '翠青玉': ('Jade Green', 'Ngọc Lục Thanh'),
    '芝麻灰': ('Sesame Grey', 'Xám Mè'),
    '芝麻白': ('Sesame White', 'Trắng Mè'),
    '苍山石': ('Cangshan Stone', 'Đá Cangshan'),
    '英国棕': ('British Brown', 'Nâu Anh'),
    '蔷薇辉石': ('Rhodonite', 'Đá Hoa Hồng'),
    '虎皮绣': ('Tiger Stripe Embroidery', 'Thêu Vân Hổ'),
    '虎皮黄': ('Tiger Stripe Yellow', 'Vàng Vân Hổ'),
    '虾红': ('Shrimp Red', 'Đỏ Tôm'),
    '西丽红': ('Xili Red', 'Đỏ Tây Lệ'),
    '西施红': ('Xishi Red', 'Đỏ Tây Thi'),
    '酒金麻': ('Wine Gold Grain', 'Hạt Vàng Rượu'),
    '金丝玉': ('Golden Silk Jade', 'Ngọc Vàng Tơ'),
    '金菊麻': ('Golden Chrysanthemum Grain', 'Hạt Cúc Vàng'),
    '铅笔灰': ('Pencil Grey', 'Xám Bút Chì'),
    '锈井红': ('Rust Well Red', 'Đỏ Giếng Gỉ'),
    '锈石红': ('Rust Stone Red', 'Đỏ Đá Gỉ'),
    '锦绣红': ('Brocade Red', 'Đỏ Thêu Kim'),
    '锦锈红': ('Brocade Rust Red', 'Đỏ Gỉ Thêu Kim'),
    '青山石': ('Green Mountain Stone', 'Đá Núi Xanh'),
    '青瑶玉': ('Green Jade', 'Ngọc Lam Ngọc'),
    '青麻白': ('Green Grain White', 'Trắng Hạt Xanh'),
    '香灰红': ('Incense Ash Red', 'Đỏ Tro Hương'),
    '魔力咖': ('Magic Coffee', 'Cà Phê Ma Thuật'),
    '黄玫瑰': ('Yellow Rose', 'Hoa Hồng Vàng'),
    '黄金麻': ('Golden Grain', 'Vàng Hạt'),
    '黄锈石': ('Yellow Rust Stone', 'Đá Gỉ Vàng'),
    '龙舌兰': ('Agave', 'Thùa Tiêu'),
}

# Stone-paint finish names -> ES / AR (same key set as STONE_NAMES)
STONE_NAMES_LOC = {
    '三峡红': ('Rojo Sanxia', 'أحمر سانشيا'),
    '东方红': ('Rojo Oriental', 'أحمر شرقي'),
    '东石白': ('Blanco Dongshi', 'أبيض دونغشي'),
    '中国棕': ('Marrón Chino', 'بني صيني'),
    '中式白麻': ('Grano Blanco Estilo Chino', 'أبيض حبوب الطراز الصيني'),
    '中式纯白': ('Blanco Puro Estilo Chino', 'أبيض نقي الطراز الصيني'),
    '丹巴花': ('Flor Danba', 'زهرة دانبا'),
    '五莲红': ('Rojo Wulian', 'أحمر ووليان'),
    '元帅红': ('Rojo del Mariscal', 'أحمر المارشال'),
    '冰晶白麻': ('Grano Blanco de Cristal de Hielo', 'أبيض حبوب بلور الجليد'),
    '冰晶石': ('Cristal de Hielo', 'بلور الجليد'),
    '凝脂玉': ('Jade Rico', 'يشم دسم'),
    '南山青': ('Verde Nanshan', 'أخضر نانشان'),
    '卡其花': ('Flor Caqui', 'زهرة خاكي'),
    '卡麦黄': ('Amarillo Kammai', 'أصفر كامي'),
    '古韵棕': ('Marrón de Encanto Antiguo', 'بني سحر قديم'),
    '和硕红': ('Rojo Heshuo', 'أحمر هيشو'),
    '咖啡棕': ('Marrón Café', 'بني قهوة'),
    '品质欧泊': ('Ópalo Fino', 'أوبال فاخر'),
    '啡点白': ('Blanco de Puntos de Café', 'أبيض بنقاط القهوة'),
    '墨冰花': ('Flor de Hielo Tinta', 'زهرة جليد الحبر'),
    '大浪白': ('Blanco de Ola Grande', 'أبيض الموج الكبير'),
    '天山红': ('Rojo Tianshan', 'أحمر تيانشان'),
    '天山黄': ('Amarillo Tianshan', 'أصفر تيانشان'),
    '安溪红': ('Rojo Anxi', 'أحمر آنشي'),
    '山东白麻': ('Grano Blanco de Shandong', 'أبيض حبوب شاندونغ'),
    '山锈石': ('Piedra de Óxido de Montaña', 'حجر صدأ الجبل'),
    '山青石': ('Piedra Verde de Montaña', 'حجر أخضر الجبل'),
    '巴厝白': ('Blanco Bazuo', 'أبيض بازو'),
    '揭阳红': ('Rojo Jieyang', 'أحمر جييانغ'),
    '新中灰': ('Gris Chino Moderno', 'رمادي صيني حديث'),
    '新中白': ('Blanco Chino Moderno', 'أبيض صيني حديث'),
    '新中白麻': ('Grano Blanco Chino Moderno', 'أبيض حبوب صيني حديث'),
    '新疆棕麻': ('Grano Marrón de Xinjiang', 'بني حبوب شينجيانغ'),
    '映锈红': ('Rojo Óxido Reflectante', 'أحمر صدأ عاكس'),
    '暖阳黄': ('Amarillo Sol Cálido', 'أصفر شمس دافئ'),
    '枫叶红': ('Rojo Hoja de Arce', 'أحمر ورقة القيقب'),
    '梨花白': ('Blanco Flor de Pera', 'أبيض زهرة الكمثرى'),
    '永定红': ('Rojo Yongding', 'أحمر يونغدينغ'),
    '沙特红': ('Rojo Saudí', 'أحمر سعودي'),
    '洒金麻': ('Grano Dorado Destellante', 'حبوب ذهبية متلألئة'),
    '流金麻': ('Grano de Oro Fluido', 'حبوب ذهبية انسيابية'),
    '深咖': ('Café Oscuro', 'قهوة داكنة'),
    '灰白石': ('Piedra Gris-Blanca', 'حجر رمادي أبيض'),
    '灰麻石': ('Piedra de Grano Gris', 'حجر حبوب رمادي'),
    '爵士白': ('Blanco Jazz', 'أبيض الجاز'),
    '珍珠花': ('Flor de Perla', 'زهرة اللؤلؤ'),
    '珍珠麻': ('Grano de Perla', 'حبوب اللؤلؤ'),
    '白冰玉': ('Jade Blanco de Hielo', 'يشم أبيض جليدي'),
    '白月光': ('Luz Lunar Blanca', 'ضوء القمر الأبيض'),
    '白玉金': ('Oro de Jade Blanco', 'ذهب اليشم الأبيض'),
    '白珠麻': ('Grano de Perla Blanca', 'حبوب لؤلؤ أبيض'),
    '白麻石': ('Piedra de Grano Blanco', 'حجر حبوب أبيض'),
    '皇室棕': ('Marrón Real', 'بني ملكي'),
    '皇家金': ('Oro Real', 'ذهب ملكي'),
    '石井锈': ('Óxido de Pozo de Piedra', 'صدأ بئر الحجر'),
    '石林灰麻': ('Grano Gris Bosque de Piedras', 'حبوب رمادية غابة الحجر'),
    '石林白': ('Blanco Bosque de Piedras', 'أبيض غابة الحجر'),
    '石棉红': ('Rojo Asbesto', 'أحمر أسبستوس'),
    '福鼎黑': ('Negro Fuding', 'أسود فودينغ'),
    '糖白玉': ('Jade Blanco Azucarado', 'يشم أبيض سكر'),
    '红锈石': ('Piedra de Óxido Rojo', 'حجر صدأ أحمر'),
    '纯白': ('Blanco Puro', 'أبيض نقي'),
    '经典灰': ('Gris Clásico', 'رمادي كلاسيكي'),
    '经典白麻': ('Grano Blanco Clásico', 'حبوب بيضاء كلاسيكية'),
    '绣山红': ('Rojo Montaña Bordado', 'أحمر جبل مطرّز'),
    '罗兰红': ('Rojo Roland', 'أحمر رولان'),
    '罗源红': ('Rojo Luoyuan', 'أحمر لويوان'),
    '羊脂白玉': ('Jade Blanco de Sebo de Oveja', 'يشم أبيض كشحم الخروف'),
    '翠青玉': ('Jade Verde', 'يشم أخضر'),
    '芝麻灰': ('Gris Sésamo', 'رمادي السمسم'),
    '芝麻白': ('Blanco Sésamo', 'أبيض السمسم'),
    '苍山石': ('Piedra Cangshan', 'حجر تشانغشان'),
    '英国棕': ('Marrón Británico', 'بني بريطاني'),
    '蔷薇辉石': ('Rodonita', 'رودونيت'),
    '虎皮绣': ('Bordado a Franjas de Tigre', 'مطرّز بخطوط النمر'),
    '虎皮黄': ('Amarillo a Franjas de Tigre', 'أصفر بخطوط النمر'),
    '虾红': ('Rojo Camarón', 'أحمر الجمبري'),
    '西丽红': ('Rojo Xili', 'أحمر شيلي'),
    '西施红': ('Rojo Xishi', 'أحمر شيشي'),
    '酒金麻': ('Grano de Oro de Vino', 'حبوب ذهبية نبيذية'),
    '金丝玉': ('Jade Seda Dorada', 'يشم حرير ذهبي'),
    '金菊麻': ('Grano de Crisantemo Dorado', 'حبوب أقحوان ذهبي'),
    '铅笔灰': ('Gris Lápiz', 'رمادي القلم'),
    '锈井红': ('Rojo Pozo de Óxido', 'أحمر بئر الصدأ'),
    '锈石红': ('Rojo Piedra de Óxido', 'أحمر حجر الصدأ'),
    '锦绣红': ('Rojo Brocado', 'أحمر مطرّز'),
    '锦锈红': ('Rojo Brocado de Óxido', 'أحمر مطرّز صدئ'),
    '青山石': ('Piedra Montaña Verde', 'حجر الجبل الأخضر'),
    '青瑶玉': ('Jade Verde Esmeralda', 'يشم أخضر زمردي'),
    '青麻白': ('Blanco de Grano Verde', 'أبيض حبوب خضراء'),
    '香灰红': ('Rojo Ceniza de Incenso', 'أحمر رماد البخور'),
    '魔力咖': ('Café Mágico', 'قهوة سحرية'),
    '黄玫瑰': ('Rosa Amarilla', 'وردة صفراء'),
    '黄金麻': ('Grano Dorado', 'حبوب ذهبية'),
    '黄锈石': ('Piedra de Óxido Amarillo', 'حجر صدأ أصفر'),
    '龙舌兰': ('Agave', 'أغاف'),
}

BRAND_WORDS = ('美涂士', '美涂', 'MAYDOS', 'Maydos', 'maydos')
VENDOR_CODE_RE = re.compile(
    r'(?<![A-Za-z])(DZMYS|MYJS|MYBK|MYC|MYT|MYH|MYK|ZSA|CSA|MCS)[-_]?\d*(?![A-Za-z])',
    re.I)

# pigment formula / pack-weight notes that the vendor embeds in the colour
# name — production data, never part of a HONG NGUYEN colour name:
#   （30#80g/kg）  （11#2g/kg）  （03（8# 2g/Kg)）  （20KG）  8#4g20kg
FORMULA_HINT_RE = re.compile(
    r'\d\s*#'
    r'|\d+(?:\.\d+)?\s*[gG]\s*/\s*\d*\s*[kK]?[gG]'
    r'|\b\d+\s*[kK][gG]\b')
PAREN_RE = re.compile(r'[（(]([^（()）]*)[）)]')
BARE_FORMULA_RE = re.compile(r'\s*\d+\s*#\s*[\d.]*\s*[gG]?\s*/?\s*\d*\s*[kK]?[gG]?\s*')

# application notes kept on the card, translated per language
VARIANT_WORDS = {
    '布纹竖纹': ('vertical linen grain', 'vân vải dọc', 'veta de lino vertical', 'عروق كتان عمودية'),
    '竖纹': ('vertical grain', 'vân dọc', 'veta vertical', 'عروق عمودية'),
    '批涂': ('batch coat', 'lớp phủ', 'capa', 'طبقة'),
    '刷涂': ('brush', 'cọ', 'brocha', 'فرشاة'),
    '喷涂': ('spray', 'phun', 'pulverización', 'رش'),
    '拍涂': ('stipple', 'vỗ', 'estarcido', 'طرق'),
    '双色': ('two-tone', 'hai sắc', 'bicolor', 'لونان'),
    '同色': ('same tone', 'cùng tông', 'mismo tono', 'نفس الدرجة'),
    '酷': ('cool', 'mát', 'frío', 'بارد'),
}


def balance_parens(text):
    """Drop unmatched closing brackets — the vendor data has typos such as
    "可可蛋奶)（02）"."""
    out = []
    depth = 0
    for ch in text or '':
        if ch in '（(':
            depth += 1
        elif ch in '）)':
            if depth == 0:
                continue
            depth -= 1
        out.append(ch)
    return ''.join(out)


def strip_formula(text):
    """Drop vendor pigment formulas / pack weights from a name."""
    t = text or ''
    for _ in range(6):
        def repl(m):
            return '' if FORMULA_HINT_RE.search(m.group(1)) else m.group(0)
        new = PAREN_RE.sub(repl, t)
        if new == t:
            break
        t = new
    return BARE_FORMULA_RE.sub('', t)


def translate_variant(variant):
    """Translate the application notes kept on a card name (en, vi, es, ar)."""
    en = vi = es = ar = variant
    for zh, (e, v, s, a) in VARIANT_WORDS.items():
        if zh in variant:
            en = en.replace(zh, e)
            vi = vi.replace(zh, v)
            es = es.replace(zh, s)
            ar = ar.replace(zh, a)
    return en, vi, es, ar

# vendor-only product line names — removed wherever they appear in a source
# string (longest first so "莫伦特2代" is not clipped to "莫伦特")
VENDOR_LINE_NAMES = (
    '6D美石漆', '9D久石漆', '荣耀冠晶石', '金工冠晶石', '昆仑玉石', '镜面多彩',
    '莫伦特2代', '臻晶钻', '陶晶钻', '幻晶砂', '雅晶石', '贝壳岩', '瑞丽卡',
    '臻晶石', '莫伦特', '奢颜',
)

def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def slug_for(code):
    return re.sub(r'[^a-z0-9]+', '-', code.lower()).strip('-')


def sanitize(text):
    """Strip vendor brand words, vendor code prefixes, vendor-only line
    names and vendor pigment formulas from a source string."""
    t = strip_formula(text or '')
    for w in BRAND_WORDS:
        t = t.replace(w, '')
    for w in VENDOR_LINE_NAMES:
        t = t.replace(w, '')
    t = VENDOR_CODE_RE.sub('', t)
    t = re.sub(r'[（(]\s*[）)]', '', t)
    t = balance_parens(t)
    t = re.sub(r'\s{2,}', ' ', t)
    return t.strip(' -·,，、/')


def split_art_name(pname, pcode, effect_zh):
    """Split an interior-texture finish name into (colour, variant_zh, en, vi, es, ar)."""
    raw = sanitize(pname)
    variant = ''
    m = re.search(r'[（(]([^）)]*)[）)]', raw)
    if m:
        variant = m.group(1).strip()
        raw = (raw[:m.start()] + raw[m.end():]).strip()
    m2 = re.match(r'^(.*?)[-–](\d+)$', raw.strip())
    if m2:
        colour = m2.group(1).strip()
        variant = ('%s %s' % (m2.group(2), variant)).strip() if variant else m2.group(2)
    else:
        colour = raw.strip()
    if not variant:
        c = sanitize(pcode or '')
        if '-' in c:
            variant = c.split('-', 1)[1].strip()
    colour = colour.strip(' -·,，、')
    if not colour:
        colour = effect_zh
    v_en, v_vi, v_es, v_ar = translate_variant(variant)
    return colour, variant, v_en, v_vi, v_es, v_ar


def write_texture(src_name, dst_path):
    if os.path.isfile(dst_path) and os.path.getsize(dst_path) > 0:
        return True          # already built — reuse
    src = os.path.join(REMOTE, src_name)
    if not os.path.isfile(src):
        return False
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    try:
        with Image.open(src) as im:
            im = im.convert('RGB')
            if im.width > THUMB or im.height > THUMB:
                im.thumbnail((THUMB, THUMB), Image.LANCZOS)
            im.save(dst_path, 'JPEG', quality=JPEG_Q, optimize=True)
    except Exception as exc:
        print('  !! image failed', src_name, exc)
        return False
    return True


def write_original(src_name, dst_path):
    """Copy the source photo byte-for-byte — this is what the lightbox shows,
    so it must stay the full-resolution original (no re-encode)."""
    if os.path.isfile(dst_path) and os.path.getsize(dst_path) > 0:
        return True          # already built — reuse
    src = os.path.join(REMOTE, src_name)
    if not os.path.isfile(src):
        return False
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    shutil.copyfile(src, dst_path)
    return True


_SIZE_CACHE = {}


def original_size(src_name):
    """Pixel size of the source photo (cached — the lightbox reports it)."""
    if src_name in _SIZE_CACHE:
        return _SIZE_CACHE[src_name]
    src = os.path.join(REMOTE, src_name)
    size = (0, 0)
    if os.path.isfile(src):
        try:
            with Image.open(src) as im:
                size = im.size
        except Exception:
            size = (0, 0)
    _SIZE_CACHE[src_name] = size
    return size


def main():
    os.makedirs(OUT_IMG, exist_ok=True)
    os.makedirs(OUT_IMG_LARGE, exist_ok=True)
    os.makedirs(OUT_DATA, exist_ok=True)

    # ---------- texture swatches -------------------------------------------
    buckets = {s['slug']: [] for s in SERIES}
    stone_rows = load(os.path.join(LISTS, 'stonePaints_list.json'))['rows']
    paint_rows = load(os.path.join(LISTS, 'paints_list.json'))['rows']
    over_rows = load(os.path.join(LISTS, 'paints_oversea_list.json'))['rows']

    raw_buckets = {s['slug']: [] for s in SERIES}

    for r in stone_rows:
        slug = DOM_MAP.get(r.get('series'))
        if slug:
            raw_buckets[slug].append(('domestic', r))
    for r in over_rows:
        if r.get('series') not in ('仿石漆', '水洗石'):
            continue
        slug = OVER_MAP.get((r.get('seriesb'), r.get('product')))
        if slug:
            raw_buckets[slug].append(('export', r))

    tex_src_map = {'金属': 'metallic', '纯色': 'solid-texture', '晶石': 'crystal-texture',
                   '艺术石材': 'art-stone', '肌理': 'texture-finish'}
    for r in paint_rows:
        slug = tex_src_map.get(r.get('series'))
        if slug:
            raw_buckets[slug].append(('interior', r))

    missing = 0
    large_bytes = 0
    for slug, items in raw_buckets.items():
        meta = BY_SLUG[slug]
        cards = []
        for i, (origin, r) in enumerate(items, 1):
            code = '%s-%03d' % (meta['code'], i)
            dst = os.path.join(OUT_IMG, slug, '%s.jpg' % slug_for(code))
            src_name = r.get('fileName') or ''
            if not write_texture(src_name, dst):
                missing += 1
                continue

            # full-resolution original for the lightbox (keeps the real
            # extension — 281 of the source photos are PNG)
            ext = os.path.splitext(src_name)[1].lower() or '.jpg'
            large_name = '%s%s' % (slug_for(code), ext)
            large_dst = os.path.join(OUT_IMG_LARGE, slug, large_name)
            if write_original(src_name, large_dst):
                image_large = '/images/colour-cards-large/%s/%s' % (slug, large_name)
                large_bytes += os.path.getsize(large_dst)
            else:
                image_large = '/images/colour-cards/%s/%s.jpg' % (slug, slug_for(code))

            if origin == 'interior':
                eff = EFFECTS.get(r.get('series'), {}).get(r.get('product')) or dict(
                    en=r.get('product') or '', zh=r.get('product') or '',
                    vi=r.get('product') or '', es=r.get('product') or '',
                    ar=r.get('product') or '')
                colour, vz, ve, vv, ves, var_ar = split_art_name(
                    r.get('paintName'), r.get('paintCode'), eff['zh'])
                name = {
                    'zh': colour + (('（%s）' % vz) if vz else ''),
                    'en': ('%s · %s' % (eff['en'], ve)) if ve else ('%s · %02d' % (eff['en'], i)),
                    'vi': ('%s · %s' % (eff['vi'], vv)) if vv else ('%s · %02d' % (eff['vi'], i)),
                    'es': ('%s · %s' % (eff['es'], ves)) if ves else ('%s · %02d' % (eff['es'], i)),
                    'ar': ('%s · %s' % (eff['ar'], var_ar)) if var_ar else ('%s · %02d' % (eff['ar'], i)),
                }
                effect = eff
            elif origin == 'export' and r.get('seriesb') == '水洗石':
                g = GRAIN_LABEL.get(r.get('product'), dict(
                    en='Sand', zh='砂', vi='Cát', es='Arena', ar='رمل'))
                name = {'zh': '洗石肌理·%s' % g['zh'], 'en': 'Washed Stone · %s' % g['en'],
                        'vi': 'Đá rửa nước · %s' % g['vi'],
                        'es': 'Piedra lavada · %s' % g['es'],
                        'ar': 'حجر مغسول · %s' % g['ar']}
                effect = dict(en='Washed Stone Texture', zh='洗石肌理',
                              vi='Vân đá rửa nước', es='Textura de piedra lavada',
                              ar='ملمس الحجر المغسول')
            else:
                pname = sanitize((r.get('paintName') or '').strip())
                if pname:
                    en_name, vi_name = STONE_NAMES.get(pname, (None, None))
                    es_name, ar_name = STONE_NAMES_LOC.get(pname, (None, None))
                    name = {
                        'zh': pname,
                        'en': en_name or ('%s · %02d' % (meta['title']['en'], i)),
                        'vi': vi_name or ('%s · %02d' % (meta['title']['vi'], i)),
                        'es': es_name or ('%s · %02d' % (meta['title']['es'], i)),
                        'ar': ar_name or ('%s · %02d' % (meta['title']['ar'], i)),
                    }
                else:
                    name = {'zh': '%s %02d' % (meta['title']['zh'], i),
                            'en': '%s · %02d' % (meta['title']['en'], i),
                            'vi': '%s · %02d' % (meta['title']['vi'], i),
                            'es': '%s · %02d' % (meta['title']['es'], i),
                            'ar': '%s · %02d' % (meta['title']['ar'], i)}
                effect = dict(en=meta['title']['en'], zh=meta['title']['zh'],
                              vi=meta['title']['vi'], es=meta['title']['es'],
                              ar=meta['title']['ar'])

            cards.append({
                'kind': 'texture',
                'code': code,
                'name': name,
                'image': '/images/colour-cards/%s/%s.jpg' % (slug, slug_for(code)),
                'imageLarge': image_large,
                'w': original_size(src_name)[0],
                'h': original_size(src_name)[1],
                'effect': effect,
            })
        buckets[slug].extend(cards)

    # ---------- assemble ----------------------------------------------------
    series_out = []
    total = 0
    for s in SERIES:
        cards = buckets[s['slug']]
        series_out.append((s, cards))
        total += len(cards)
        print('%-18s %-8s %4d cards' % (s['slug'], s['group'], len(cards)))
    print('missing images:', missing)
    print('full-size originals: %.1f MB' % (large_bytes / 1048576))

    # per-series shards — the client only loads what it displays
    if os.path.isdir(OUT_DATA):
        shutil.rmtree(OUT_DATA)
    os.makedirs(OUT_DATA, exist_ok=True)
    for s, cards in series_out:
        shard = os.path.join(OUT_DATA, '%s.json' % s['slug'])
        with open(shard, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump({'slug': s['slug'], 'cards': cards}, fh, ensure_ascii=False,
                      separators=(',', ':'))
    with open(os.path.join(OUT_DATA, 'index.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump({'version': '2026-12-06', 'total': total,
                   'series': [{'slug': s['slug'], 'count': len(cards)}
                              for s, cards in series_out]},
                  fh, ensure_ascii=False, separators=(',', ':'))
    shard_total = sum(os.path.getsize(os.path.join(OUT_DATA, f))
                      for f in os.listdir(OUT_DATA))
    print('wrote %d series shards (%.1f KB total)' % (len(series_out), shard_total / 1024))

    # ---------- TS series metadata -----------------------------------------
    lines = [
        'import type { LStr } from "./i18n";',
        '',
        '/**',
        ' * HONG NGUYEN colour-card library — series metadata.',
        ' *',
        ' * The full swatch dataset (1 200+ texture swatches) lives in',
        ' * public/data/colour-cards/<slug>.json and is fetched on demand, so the',
        ' * first-paint bundle stays small.',
        ' *',
        ' * Rebuilt by scripts/build-colour-cards.py — do not edit by hand.',
        ' */',
        '',
        'export type ColourGroup = "stone" | "texture";',
        '',
        'export type TextureCard = {',
        '  kind: "texture";',
        '  code: string;',
        '  name: LStr;',
        '  image: string;',
        '  /** Full-resolution original, shown in the lightbox. */',
        '  imageLarge: string;',
        '  /** Pixel size of the original photo. */',
        '  w: number;',
        '  h: number;',
        '  effect: LStr;',
        '};',
        '',
        'export type ColourCard = TextureCard;',
        '',
        'export type ColourCardSeriesMeta = {',
        '  slug: string;',
        '  group: ColourGroup;',
        '  code: string;',
        '  title: LStr;',
        '  desc: LStr;',
        '  count: number;',
        '};',
        '',
        'export const COLOUR_GROUPS: { id: ColourGroup; label: LStr; code: string }[] = [',
        '  { id: "stone", label: { en: "Exterior Stone-Effect", zh: "外墙仿石质感", vi: "Sơn đá ngoài trời", es: "Efecto piedra para exteriores", ar: "تأثير الحجر للواجهات الخارجية" }, code: "HN-ST" },',
        '  { id: "texture", label: { en: "Interior Texture Finishes", zh: "室内质感漆", vi: "Sơn kết cấu trong nhà", es: "Texturas de interior", ar: "تشطيبات الملمس الداخلية" }, code: "HN-TX" },',
        '];',
        '',
        'export const colourCardSeries: ColourCardSeriesMeta[] = [',
    ]
    for s, cards in series_out:
        lines.append('  {')
        lines.append('    slug: %s,' % json.dumps(s['slug']))
        lines.append('    group: %s,' % json.dumps(s['group']))
        lines.append('    code: %s,' % json.dumps(s['code']))
        lines.append('    title: %s,' % json.dumps(s['title'], ensure_ascii=False))
        lines.append('    desc: %s,' % json.dumps(s['desc'], ensure_ascii=False))
        lines.append('    count: %d,' % len(cards))
        lines.append('  },')
    lines += [
        '];',
        '',
        'export const colourCardTotal = colourCardSeries.reduce(',
        '  (n, s) => n + s.count,',
        '  0',
        ');',
        '',
    ]
    with open(OUT_TS, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(lines))
    print('wrote %s' % OUT_TS)


if __name__ == '__main__':
    sys.exit(main())
