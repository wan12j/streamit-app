import streamlit as st
import base64
import io
import random
import colorsys
from pathlib import Path
from PIL import Image
import numpy as np

st.set_page_config(page_title="青韵智绘 - 景德镇陶瓷纹样智能设计系统", page_icon="🏺", layout="wide",
                   initial_sidebar_state="expanded")

# ==================== 页面设计：保留代码1的温润米色东方美学 ====================
st.markdown("""
<style>
    /* 全局基底：温润米色 */
    .stApp {
        background: linear-gradient(145deg, #FCF8F2 0%, #F5EDE2 100%);
        font-family: 'Inter', 'Noto Serif SC', system-ui, -apple-system, 'Segoe UI', sans-serif;
    }
    /* 侧边栏细腻质感 */
    [data-testid="stSidebar"] {
        background: #F7F0E6;
        border-right: 1px solid #E6D7C6;
        box-shadow: 2px 0 12px rgba(0,0,0,0.02);
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] p {
        color: #4A3522;
    }
    /* 隐藏原生默认边距但不影响布局 */
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
    }
    /* 卡片通用样式 */
    .shape-card, .style-card, .tone-card, .mode-card, .preset-card {
        background: rgba(255, 252, 245, 0.95);
        backdrop-filter: blur(2px);
        border-radius: 32px;
        padding: 18px 12px;
        text-align: center;
        border: 1px solid #EEDFCB;
        transition: all 0.25s ease;
        cursor: pointer;
        box-shadow: 0 4px 10px rgba(0,0,0,0.02);
    }
    .shape-card:hover, .style-card:hover, .tone-card:hover, .mode-card:hover, .preset-card:hover {
        transform: translateY(-4px);
        border-color: #D6AF7A;
        background: #FFFFFF;
        box-shadow: 0 12px 20px -8px rgba(100, 60, 20, 0.12);
    }
    .shape-card.selected, .style-card.selected, .tone-card.selected, .mode-card.selected, .preset-card.selected {
        border: 2px solid #C67B3A;
        background: #FFF8EF;
        box-shadow: 0 6px 14px rgba(198, 123, 58, 0.2);
    }
    .shape-img {
        width: 100%;
        height: 130px;
        object-fit: contain;
        filter: drop-shadow(2px 5px 8px rgba(0,0,0,0.08));
        margin-bottom: 8px;
    }
    .pattern-img {
        width: 100%;
        height: 120px;
        object-fit: cover;
        border-radius: 16px;
        margin-bottom: 10px;
        border: 1px solid #EEDFCB;
    }
    .mode-card {
        padding: 28px 20px;
    }
    .mode-card h3 {
        font-size: 1.6rem;
        font-weight: 600;
        color: #553B24;
    }
    .color-preview {
        width: 32px;
        height: 32px;
        border-radius: 32px;
        display: inline-block;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border: 1px solid #f0e0ce;
        vertical-align: middle;
    }
    .result-panel {
        background: rgba(255, 250, 240, 0.9);
        backdrop-filter: blur(6px);
        border-radius: 48px;
        padding: 28px 24px;
        border: 1px solid #EEDFCB;
        box-shadow: 0 20px 35px -12px rgba(60, 40, 20, 0.2);
        margin-top: 24px;
    }
    .stButton > button {
        background: linear-gradient(95deg, #B77E48, #D9A066);
        border: none;
        border-radius: 60px;
        padding: 10px 20px;
        font-weight: 600;
        color: white;
        transition: 0.2s;
        width: 100%;
        font-family: 'Inter', sans-serif;
        font-size: 1rem;
    }
    .stButton > button:hover {
        background: linear-gradient(95deg, #9F653A, #C58951);
        transform: scale(1.01);
        box-shadow: 0 5px 12px rgba(170, 100, 30, 0.3);
    }
    h1, h2, h3, h4, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #3F2C1C;
        font-family: 'Noto Serif SC', serif;
        font-weight: 500;
    }
    .stAlert, .stWarning, .stInfo {
        background-color: #FDF5E6;
        border-left-color: #C8A165;
    }
    .model-status.loaded {
        color: #2F6B2F;
        background: #E9F3E6;
        border-radius: 40px;
        padding: 2px 12px;
        display: inline-block;
        font-size: 0.7rem;
    }
    .model-status.missing {
        color: #AA6F42;
        background: #F4E4D8;
        border-radius: 40px;
        padding: 2px 12px;
        display: inline-block;
        font-size: 0.7rem;
    }
    .pattern-status.ready {
        color: #2F6B2F;
        background: #E9F3E6;
        border-radius: 40px;
        padding: 2px 10px;
        display: inline-block;
        font-size: 0.7rem;
        margin-top: 6px;
    }
    .pattern-status.missing {
        color: #AA6F42;
        background: #F4E4D8;
        border-radius: 40px;
        padding: 2px 10px;
        display: inline-block;
        font-size: 0.7rem;
        margin-top: 6px;
    }
    hr {
        margin: 1.4rem 0;
        border-color: #EADBCA;
    }
    .uploaded-img-preview {
        border-radius: 24px;
        border: 1px solid #DFCDB5;
        box-shadow: 0 8px 16px rgba(0,0,0,0.05);
    }
    footer {
        visibility: hidden;
    }
    .stSelectbox, .stFileUploader {
        background: transparent;
    }
    [data-testid="stFileUploader"] {
        background: #FEFAF4;
        border-radius: 36px;
        border: 2px dashed #D9B48B;
        padding: 20px;
    }
    .stMarkdown p, .stMarkdown li {
        color: #4F3A28;
    }
    .info-note {
        color: #9B7A5A;
        font-size: 0.85rem;
    }
    .vessel-name {
        font-weight: 600;
        color: #553B24;
        margin: 4px 0;
    }
    .vessel-feature {
        font-size: 0.75rem;
        color: #9B7A5A;
        margin-bottom: 6px;
    }
    .pattern-title {
        font-weight: 600;
        color: #553B24;
        margin: 6px 0 2px;
    }
    .glaze-name {
        font-weight: 600;
        color: #553B24;
        margin: 4px 0;
    }
    .preset-card {
        padding: 14px 10px;
        border-radius: 20px;
    }
    .preset-color {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        margin: 0 auto 8px;
        border: 2px solid #EEDFCB;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
    }
    .preset-name {
        font-weight: 600;
        color: #553B24;
        font-size: 0.85rem;
    }
    .preset-desc {
        font-size: 0.7rem;
        color: #9B7A5A;
    }
</style>

<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,300;14..32,400;14..32,500;14..32,600&family=Noto+Serif+SC:wght@400;500;600;700&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

# ============================================
# 路径配置（融合两套路径）
# ============================================
MODELS_DIR = Path(__file__).parent / "models"
IMAGES_DIR = Path(__file__).parent / "image"
PATTERNS_DIR = Path(__file__).parent / "images"          # 代码2：真实贴图文件夹
CHANZHIWEN_DIR = Path(__file__).parent / "picture" / "chanzhiwen"  # 代码1：缠枝莲图片目录

SHAPE_MODEL_MAP = {
    "梅瓶": "meiping.glb",
    "赏瓶": "shangping.glb",
    "将军罐": "jiangjunguan.glb",
    "玉壶春": "yuhuchun.glb",
    "天球瓶": "tianqiuping.glb"
}

# ============================================
# 纹样贴图配置（代码2的真实贴图）
# ============================================
PATTERN_FOLDER_MAP = {
    "缠枝莲纹": "chanzhi",
    "龙凤呈祥": "longfeng",
    "牡丹富贵": "mudan",
    "青花云龙": "qinghua",
    "山水意境": "shanshui",
    "岁寒三友": "suihan"
}

PATTERN_FILE_MAP = {
    "缠枝莲纹": "chanzhilianwen.jpg",
    "龙凤呈祥": "longfengchengxiang.jpg",
    "牡丹富贵": "mudanfugui.jpg",
    "青花云龙": "qinghualongyun.jpg",
    "山水意境": "shanshuiyijing.jpg",
    "岁寒三友": "suihansanyou.jpg"
}


def check_model_exists(shape_name):
    model_file = SHAPE_MODEL_MAP.get(shape_name)
    if model_file:
        return (MODELS_DIR / model_file).exists()
    return False


def get_model_path(shape_name):
    model_file = SHAPE_MODEL_MAP.get(shape_name)
    if model_file:
        return MODELS_DIR / model_file
    return None


def check_pattern_exists(pattern_name):
    """检查纹样文件夹是否存在且包含图片"""
    folder_name = PATTERN_FOLDER_MAP.get(pattern_name)
    if folder_name:
        folder_path = PATTERNS_DIR / folder_name
        if folder_path.exists() and folder_path.is_dir():
            # 检查是否有图片文件
            for ext in ['.jpg', '.jpeg', '.png', '.JPG', '.PNG']:
                if list(folder_path.glob(f'*{ext}')):
                    return True
    return False


def get_pattern_path(pattern_name):
    """获取指定纹样的默认图片路径（第一张）"""
    folder_name = PATTERN_FOLDER_MAP.get(pattern_name)
    if folder_name:
        folder_path = PATTERNS_DIR / folder_name
        if folder_path.exists():
            for ext in ['.jpg', '.jpeg', '.png', '.JPG', '.PNG']:
                files = sorted(folder_path.glob(f'*{ext}'))
                if files:
                    return files[0]
    return None


def get_pattern_images(pattern_name):
    """获取指定纹样文件夹下的所有图片路径列表（去重）"""
    folder_name = PATTERN_FOLDER_MAP.get(pattern_name)
    if not folder_name:
        return []
    folder_path = PATTERNS_DIR / folder_name
    if not folder_path.exists() or not folder_path.is_dir():
        return []
    # 使用 set 去重，避免大小写扩展名导致的重复
    seen = set()
    images = []
    for ext in ['.jpg', '.jpeg', '.png', '.JPG', '.PNG']:
        for img_path in sorted(folder_path.glob(f'*{ext}')):
            # 通过 resolve() 获取绝对路径来确保唯一性
            resolved = str(img_path.resolve()).lower()
            if resolved not in seen:
                seen.add(resolved)
                images.append(img_path)
    return sorted(images)


def get_pattern_image_b64(image_path):
    """将单个图片路径转为base64"""
    try:
        if image_path.exists():
            with open(image_path, "rb") as f:
                image_data = f.read()
                ext = image_path.suffix.lower()
                mime = "image/png" if ext == '.png' else "image/jpeg"
                return f"data:{mime};base64,{base64.b64encode(image_data).decode('utf-8')}"
        return None
    except Exception as e:
        print(f"读取图片失败 {image_path}: {e}")
        return None


# ============================================
# 图片Base64辅助（融合两套）
# ============================================
def get_image_base64(image_name, folder=IMAGES_DIR):
    try:
        image_path = folder / image_name
        if image_path.exists():
            with open(image_path, "rb") as f:
                return f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode('utf-8')}"
        return None
    except Exception:
        return None


def get_pattern_base64(pattern_name, image_idx=0):
    """获取指定纹样的第idx张图片的base64"""
    images = get_pattern_images(pattern_name)
    if not images:
        return None
    if image_idx < len(images):
        return get_pattern_image_b64(images[image_idx])
    return get_pattern_image_b64(images[0])


def pil_to_base64(image):
    buffered = io.BytesIO()
    image = image.resize((1024, 1024), Image.Resampling.LANCZOS)
    image.save(buffered, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode('utf-8')}"


# 获取随机缠枝莲纹样图片（代码1功能保留）
def get_random_chanzhiwen_b64():
    if not CHANZHIWEN_DIR.exists():
        return None
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.JPG', '*.PNG']
    image_files = []
    for ext in image_extensions:
        image_files.extend(CHANZHIWEN_DIR.glob(ext))
    if not image_files:
        return None
    chosen = random.choice(image_files)
    try:
        img = Image.open(chosen)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        size = max(img.size)
        squared_img = Image.new('RGB', (size, size), (255, 255, 255))
        offset_x = (size - img.width) // 2
        offset_y = (size - img.height) // 2
        squared_img.paste(img, (offset_x, offset_y))
        squared_img = squared_img.resize((1024, 1024), Image.Resampling.LANCZOS)
        buffered = io.BytesIO()
        squared_img.save(buffered, format="PNG")
        return f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode('utf-8')}"
    except Exception:
        return None


# 器型图片
梅瓶_IMG = get_image_base64("梅瓶.jpg")
赏瓶_IMG = get_image_base64("赏瓶.jpg")
将军罐_IMG = get_image_base64("将军罐.jpg")
玉壶春_IMG = get_image_base64("玉壶春.jpg")
天球瓶_IMG = get_image_base64("天球瓶.jpg")

SHAPE_DATA = {
    "梅瓶": {"height": "35cm", "feature": "小口、丰肩、收腹，造型挺拔端庄", "img": 梅瓶_IMG},
    "赏瓶": {"height": "40cm", "feature": "盘口、长颈、圆腹，典雅大方", "img": 赏瓶_IMG},
    "将军罐": {"height": "45cm", "feature": "直口、丰肩、收腹，雄浑大气", "img": 将军罐_IMG},
    "玉壶春": {"height": "30cm", "feature": "撇口细颈，垂腹圈足，线条优美", "img": 玉壶春_IMG},
    "天球瓶": {"height": "50cm", "feature": "直口、长颈、球腹，饱满圆润", "img": 天球瓶_IMG}
}

# ============================================
# 纹样风格数据（使用真实贴图预览，代码2）
# ============================================
STYLE_DATA = {
    "缠枝莲纹": {
        "icon": "🌸",
        "desc": "经典缠枝莲纹，连绵不断，富贵连绵",
        "folder": "chanzhi",
        "previews": [get_pattern_image_b64(p) for p in get_pattern_images("缠枝莲纹")]
    },
    "山水意境": {
        "icon": "⛰️",
        "desc": "水墨山水，意境深远，文人雅致",
        "folder": "shanshui",
        "previews": [get_pattern_image_b64(p) for p in get_pattern_images("山水意境")]
    },
    "龙凤呈祥": {
        "icon": "🐉",
        "desc": "龙凤纹样，皇家气派，喜庆吉祥",
        "folder": "longfeng",
        "previews": [get_pattern_image_b64(p) for p in get_pattern_images("龙凤呈祥")]
    },
    "青花云龙": {
        "icon": "🐲",
        "desc": "云龙纹，气势磅礴，威严庄重",
        "folder": "qinghua",
        "previews": [get_pattern_image_b64(p) for p in get_pattern_images("青花云龙")]
    },
    "牡丹富贵": {
        "icon": "🌺",
        "desc": "牡丹纹，花开富贵，雍容华贵",
        "folder": "mudan",
        "previews": [get_pattern_image_b64(p) for p in get_pattern_images("牡丹富贵")]
    },
    "岁寒三友": {
        "icon": "🎋",
        "desc": "松竹梅，高洁坚贞，文人最爱",
        "folder": "suihan",
        "previews": [get_pattern_image_b64(p) for p in get_pattern_images("岁寒三友")]
    }
}

# 釉色数据
TONE_DATA = {
    "白釉": {"base": "#F5F0E6", "emissive": "#FAF6F0", "roughness": 0.4, "metalness": 0.05,
             "desc": "白釉温润，如脂似玉"},
    "青釉": {"base": "#88A896", "emissive": "#E8F0EC", "roughness": 0.38, "metalness": 0.06,
             "desc": "青釉雅致，清新脱俗"},
    "红釉": {"base": "#C45A5E", "emissive": "#FFE8E8", "roughness": 0.42, "metalness": 0.05,
             "desc": "红釉热烈，喜庆吉祥"},
    "蓝釉": {"base": "#5A8AB5", "emissive": "#E8F0F8", "roughness": 0.45, "metalness": 0.06,
             "desc": "蓝釉深邃，沉稳典雅"},
    "黄釉": {"base": "#E6C26B", "emissive": "#FFF8E8", "roughness": 0.4, "metalness": 0.05,
             "desc": "黄釉华贵，富丽堂皇"},
    "绿釉": {"base": "#6A9A7A", "emissive": "#E8F5EF", "roughness": 0.43, "metalness": 0.05,
             "desc": "绿釉清新，生机盎然"}
}


# ============================================
# 花纹颜色调整功能（代码2完整保留）
# ============================================
def hex_to_rgb_tuple(hex_color):
    hex_color = hex_color.lstrip('#')
    return (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))


def adjust_pattern_color(pattern_b64, hue_shift=0, saturation_scale=1.0, brightness_scale=1.0, tint_color=None, bg_threshold=220):
    try:
        if "," in pattern_b64:
            pattern_b64 = pattern_b64.split(",")[1]
        img_bytes = base64.b64decode(pattern_b64)
        img = Image.open(io.BytesIO(img_bytes))
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        pixels = img.load()
        width, height = img.size

        for i in range(width):
            for j in range(height):
                px = pixels[i, j]
                r, g, b, a = px
                brightness = (r + g + b) / 3.0
                if brightness > bg_threshold and r > bg_threshold - 30 and g > bg_threshold - 30 and b > bg_threshold - 30:
                    pixels[i, j] = (255, 255, 255, 0)
                    continue
                h, s, v = colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)
                h = (h + hue_shift/360.0) % 1.0
                s = min(1.0, max(0.0, s * saturation_scale))
                v = min(1.0, max(0.0, v * brightness_scale))
                if tint_color:
                    tint_rgb = hex_to_rgb_tuple(tint_color)
                    tint_h, tint_s, tint_v = colorsys.rgb_to_hsv(tint_rgb[0]/255.0, tint_rgb[1]/255.0, tint_rgb[2]/255.0)
                    h = tint_h
                    s = min(1.0, (s + tint_s) / 2 + 0.2)
                nr, ng, nb = colorsys.hsv_to_rgb(h, s, v)
                pixels[i, j] = (int(nr*255), int(ng*255), int(nb*255), 255)

        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        return f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode('utf-8')}"
    except Exception as e:
        print(f"颜色调整失败: {e}")
        return pattern_b64 if "," not in pattern_b64 else f"data:image/png;base64,{pattern_b64}"


# 预设调色方案（代码2完整保留）
COLOR_PRESETS = {
    "原色": {"hue": 0, "sat": 1.0, "bright": 1.0, "tint": None, "bg_thresh": 220, "desc": "保持贴图原始颜色", "color": "#888888"},
    "青花蓝": {"hue": 0, "sat": 1.2, "bright": 1.0, "tint": "#1a3a5c", "bg_thresh": 200, "desc": "经典青花蓝调", "color": "#1a3a5c"},
    "朱砂红": {"hue": 0, "sat": 1.3, "bright": 1.0, "tint": "#c23a30", "bg_thresh": 200, "desc": "热烈朱砂红", "color": "#c23a30"},
    "帝王黄": {"hue": 0, "sat": 1.2, "bright": 1.1, "tint": "#d4a017", "bg_thresh": 200, "desc": "华贵帝王黄", "color": "#d4a017"},
    "翡翠绿": {"hue": 0, "sat": 1.2, "bright": 1.0, "tint": "#2e8b57", "bg_thresh": 200, "desc": "清雅翡翠绿", "color": "#2e8b57"},
    "紫金": {"hue": 0, "sat": 1.1, "bright": 1.0, "tint": "#b8860b", "bg_thresh": 200, "desc": "富贵紫金", "color": "#b8860b"},
    "墨黑": {"hue": 0, "sat": 0.0, "bright": 0.3, "tint": None, "bg_thresh": 200, "desc": "水墨墨黑", "color": "#333333"},
    "胭脂粉": {"hue": 0, "sat": 1.2, "bright": 1.0, "tint": "#d470a2", "bg_thresh": 200, "desc": "柔美胭脂粉", "color": "#d470a2"},
    "霁蓝": {"hue": 0, "sat": 1.3, "bright": 0.9, "tint": "#1e3a5f", "bg_thresh": 200, "desc": "深沉霁蓝", "color": "#1e3a5f"},
    "矾红": {"hue": 0, "sat": 1.2, "bright": 1.0, "tint": "#c45c48", "bg_thresh": 200, "desc": "古朴矾红", "color": "#c45c48"},
}


# ============================================
# 后备图案生成（代码1保留）
# ============================================
def generate_fallback_pattern(style_name, tone_name):
    tone = TONE_DATA.get(tone_name, TONE_DATA["白釉"])
    base_color = tone["base"]

    def hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

    base_rgb = hex_to_rgb(base_color)
    if tone_name in ["白釉", "黄釉"]:
        pattern_color = hex_to_rgb("#8B5A2B")
        pattern_color_light = hex_to_rgb("#A06B3A")
    elif tone_name in ["红釉", "蓝釉", "绿釉"]:
        pattern_color = hex_to_rgb("#FFE8D0")
        pattern_color_light = hex_to_rgb("#FFDCB8")
    elif tone_name == "青釉":
        pattern_color = hex_to_rgb("#4A6B5A")
        pattern_color_light = hex_to_rgb("#5A7B6A")
    else:
        pattern_color = hex_to_rgb("#8B5A2B")
        pattern_color_light = hex_to_rgb("#A06B3A")

    img_size = 512
    img = Image.new('RGB', (img_size, img_size), color=base_rgb)
    pixels = img.load()
    center = img_size // 2
    import math

    if style_name == "缠枝莲纹":
        for i in range(img_size):
            for j in range(img_size):
                dx = i - center
                dy = j - center
                r = (dx * dx + dy * dy) ** 0.5
                if 100 < r < 120:
                    pixels[i, j] = pattern_color
                elif 140 < r < 160:
                    if (i % 40 < 20) and (j % 40 < 20):
                        pixels[i, j] = pattern_color_light
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            cx = center + int(80 * math.cos(rad))
            cy = center + int(80 * math.sin(rad))
            for i in range(cx - 15, cx + 15):
                for j in range(cy - 25, cy + 25):
                    if 0 <= i < img_size and 0 <= j < img_size and ((i - cx) ** 2) / 225 + ((j - cy) ** 2) / 625 < 1:
                        pixels[i, j] = pattern_color
    elif style_name == "山水意境":
        for i in range(img_size):
            for j in range(img_size):
                if j > center - 100 and j < center:
                    y_val = center - 100 + (i % 80)
                    if j > y_val:
                        pixels[i, j] = pattern_color
        for i in range(100, 400, 50):
            for j in range(100, 200, 30):
                if 0 <= i < img_size and 0 <= j < img_size:
                    pixels[i, j] = pattern_color_light
    elif style_name == "龙凤呈祥":
        for i in range(img_size):
            for j in range(img_size):
                if (i - center) ** 2 + (j - center - 50) ** 2 < 2500:
                    pixels[i, j] = pattern_color
                elif (i - center) ** 2 + (j - center + 50) ** 2 < 2500:
                    pixels[i, j] = pattern_color_light
    elif style_name == "青花云龙":
        for i in range(img_size):
            for j in range(img_size):
                if (i - center) ** 2 + (j - center) ** 2 < 4000 and (i + j) % 60 < 30:
                    pixels[i, j] = pattern_color
    elif style_name == "牡丹富贵":
        for i in range(img_size):
            for j in range(img_size):
                dx = i - center
                dy = j - center
                r = (dx * dx + dy * dy) ** 0.5
                if 80 < r < 100:
                    pixels[i, j] = pattern_color
                elif 120 < r < 140 and (i % 30 < 15):
                    pixels[i, j] = pattern_color_light
    else:
        for i in range(img_size):
            for j in range(img_size):
                if abs(i - center) < 20:
                    pixels[i, j] = pattern_color
                if abs(j - center) < 15 and i > center - 100:
                    pixels[i, j] = pattern_color_light

    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode('utf-8')}"


# ============================================
# 3D模型生成（修复：花纹与釉色自然融合，使用MULTIPLY混合模式）
# ============================================
def generate_3d_with_texture(shape_name, tone_name, pattern_b64=None, style_name=None, color_preset="原色", pattern_idx=0):
    tone = TONE_DATA.get(tone_name, TONE_DATA["白釉"])
    model_path = get_model_path(shape_name)
    if not model_path or not model_path.exists():
        return None

    # 获取贴图
    if pattern_b64 is None and style_name:
        pattern_b64 = get_pattern_base64(style_name, pattern_idx)
        if pattern_b64 is None:
            pattern_b64 = generate_fallback_pattern(style_name, tone_name)
    elif pattern_b64 is None:
        pattern_b64 = get_pattern_base64("缠枝莲纹", pattern_idx)
        if pattern_b64 is None:
            pattern_b64 = generate_fallback_pattern("缠枝莲纹", tone_name)

    # 应用颜色调整
    if color_preset in COLOR_PRESETS and color_preset != "原色":
        preset = COLOR_PRESETS[color_preset]
        threshold = st.session_state.get("bg_threshold", 220)
        pattern_b64 = adjust_pattern_color(
            pattern_b64,
            hue_shift=preset["hue"],
            saturation_scale=preset["sat"],
            brightness_scale=preset["bright"],
            tint_color=preset["tint"],
            bg_threshold=threshold
        )

    with open(model_path, 'rb') as f:
        glb_b64 = base64.b64encode(f.read()).decode('utf-8')

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ margin: 0; overflow: hidden; font-family: 'Noto Serif SC', 'Microsoft YaHei', serif; background: #1a1a2e; }}
            #info {{
                position: absolute;
                top: 20px;
                left: 20px;
                color: white;
                background: rgba(0,0,0,0.6);
                padding: 10px 18px;
                border-radius: 12px;
                pointer-events: none;
                z-index: 10;
                font-size: 14px;
                backdrop-filter: blur(8px);
                border: 1px solid rgba(255,255,255,0.1);
            }}
            #controls-hint {{
                position: absolute;
                bottom: 20px;
                left: 20px;
                color: rgba(255,255,255,0.8);
                background: rgba(0,0,0,0.5);
                padding: 8px 16px;
                border-radius: 8px;
                pointer-events: none;
                z-index: 10;
                font-size: 13px;
            }}
            .loading {{
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                color: white;
                font-size: 20px;
                background: rgba(0,0,0,0.85);
                padding: 20px 40px;
                border-radius: 16px;
                z-index: 20;
                pointer-events: none;
                border: 1px solid rgba(255,255,255,0.2);
            }}
        </style>
    </head>
    <body>
        <div id="info">
            🏺 {shape_name} | {'自定义纹样' if style_name is None else style_name} | {tone_name}
            {f' | {color_preset}' if color_preset != '原色' else ''}
        </div>
        <div id="controls-hint">
            🖱️ 鼠标拖拽旋转 | 右键平移 | 滚轮缩放 | 自动旋转中        </div>
        <div id="loading" class="loading">
            🔮 正在加载{shape_name}3D模型...
        </div>

        <script type="importmap">
        {{
            "imports": {{
                "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
                "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
            }}
        }}
        </script>

        <script type="module">
            import * as THREE from 'three';
            import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
            import {{ GLTFLoader }} from 'three/addons/loaders/GLTFLoader.js';

            const scene = new THREE.Scene();
            scene.background = new THREE.Color(0x2a2a4e);

            const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
            camera.position.set(3, 2, 5);

            const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
            renderer.shadowMap.enabled = true;
            renderer.shadowMap.type = THREE.PCFSoftShadowMap;
            renderer.toneMapping = THREE.ACESFilmicToneMapping;
            renderer.toneMappingExposure = 1.3;
            document.body.appendChild(renderer.domElement);

            const controls = new OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            controls.autoRotate = true;
            controls.autoRotateSpeed = 0.6;
            controls.enableZoom = true;
            controls.enablePan = true;
            controls.target.set(0, 1, 0);
            controls.minDistance = 2;
            controls.maxDistance = 15;

            // ========== 纹理加载与配置 ==========
            const textureLoader = new THREE.TextureLoader();
            const patternTexture = textureLoader.load('{pattern_b64}');
            patternTexture.wrapS = THREE.RepeatWrapping;
            patternTexture.wrapT = THREE.RepeatWrapping;
            patternTexture.repeat.set(1, 1);
            patternTexture.offset.set(0, 0);
            patternTexture.minFilter = THREE.LinearMipmapLinearFilter;
            patternTexture.magFilter = THREE.LinearFilter;
            patternTexture.anisotropy = renderer.capabilities.getMaxAnisotropy();
            patternTexture.colorSpace = THREE.SRGBColorSpace;
            patternTexture.flipY = false;
            patternTexture.generateMipmaps = true;

            // 陶瓷材质 - 使用 Multiply 混合模式让花纹与釉色融合
            // 但不会完全覆盖釉色，也不会被釉色完全覆盖
            const ceramicMaterial = new THREE.MeshPhysicalMaterial({{
                color: new THREE.Color('{tone["base"]}'),
                map: patternTexture,
                roughness: {tone["roughness"]},
                metalness: {tone["metalness"]},
                emissive: new THREE.Color('{tone["emissive"]}'),
                emissiveIntensity: 0.05,
                clearcoat: 0.85,
                clearcoatRoughness: 0.08,
                reflectivity: 0.5,
                ior: 1.5,
                side: THREE.DoubleSide
            }});

            const glbData = '{glb_b64}';
            const binaryString = atob(glbData);
            const len = binaryString.length;
            const bytes = new Uint8Array(len);
            for (let i = 0; i < len; i++) {{
                bytes[i] = binaryString.charCodeAt(i);
            }}
            const glbBlob = new Blob([bytes], {{ type: 'model/gltf-binary' }});
            const glbUrl = URL.createObjectURL(glbBlob);

            const loader = new GLTFLoader();
            loader.load(glbUrl, (gltf) => {{
                const model = gltf.scene;

                // 【关键修复1】先计算整个模型的全局边界框
                const globalBbox = new THREE.Box3().setFromObject(model);
                const globalSize = new THREE.Vector3();
                globalBbox.getSize(globalSize);
                const globalCenter = new THREE.Vector3();
                globalBbox.getCenter(globalCenter);

                const globalMinY = globalBbox.min.y;
                const globalMaxY = globalBbox.max.y;
                const globalHeight = globalSize.y;
                const globalRadius = Math.max(globalSize.x, globalSize.z) / 2;

                // 收集所有mesh
                const meshes = [];
                model.traverse((child) => {{
                    if (child.isMesh) {{
                        meshes.push(child);
                    }}
                }});

                // 为每个mesh生成UV，使用全局坐标系确保一致性
                meshes.forEach((mesh) => {{
                    const geometry = mesh.geometry;
                    const pos = geometry.attributes.position;
                    const uvArray = new Float32Array(pos.count * 2);

                    for (let i = 0; i < pos.count; i++) {{
                        // 获取顶点在世界坐标系中的位置
                        const vertex = new THREE.Vector3(
                            pos.getX(i),
                            pos.getY(i),
                            pos.getZ(i)
                        );

                        // 应用mesh的世界变换
                        mesh.updateWorldMatrix(true, false);
                        vertex.applyMatrix4(mesh.matrixWorld);

                        // 相对于全局中心
                        const dx = vertex.x - globalCenter.x;
                        const dy = vertex.y - globalMinY;
                        const dz = vertex.z - globalCenter.z;

                        // 计算到中心轴的距离
                        const distFromAxis = Math.sqrt(dx * dx + dz * dz);

                        // U: 基于水平角度 (0-1)
                        const angle = Math.atan2(dz, dx);
                        let u = (angle / (2 * Math.PI)) + 0.5;
                        u = ((u % 1) + 1) % 1;

                        // V: 基于全局高度比例 (0-1)
                        let v = 1.0 - (dy / globalHeight);

                        // 根据到轴心距离调整V，处理瓶口/底部的收缩
                        const normalizedRadius = distFromAxis / globalRadius;

                        const topRegion = (globalMaxY - vertex.y) / globalHeight;
                        const bottomRegion = (vertex.y - globalMinY) / globalHeight;

                        if (topRegion < 0.2 && normalizedRadius < 0.3) {{
                            const blend = normalizedRadius / 0.3;
                            v = 1.0 - (1.0 - v) * blend;
                        }}

                        if (bottomRegion < 0.2 && normalizedRadius < 0.3) {{
                            const blend = normalizedRadius / 0.3;
                            v = v * blend;
                        }}

                        v = Math.max(0.01, Math.min(0.99, v));

                        uvArray[i * 2] = u;
                        uvArray[i * 2 + 1] = v;
                    }}

                    // 移除旧UV并设置新UV
                    geometry.deleteAttribute('uv');
                    geometry.setAttribute('uv', new THREE.BufferAttribute(uvArray, 2));
                    geometry.computeVertexNormals();

                    // 应用材质 - 釉色和花纹融合在一起
                    mesh.material = ceramicMaterial.clone();
                    mesh.castShadow = true;
                    mesh.receiveShadow = true;
                }});

                // 模型居中
                const bbox = new THREE.Box3().setFromObject(model);
                const size = bbox.getSize(new THREE.Vector3());
                const minY = bbox.min.y;
                model.position.y = -minY;

                const maxDim = Math.max(size.x, size.y, size.z);
                const distance = maxDim * 2.5;
                camera.position.set(distance * 0.6, distance * 0.5, distance * 0.8);
                controls.target.set(0, size.y / 2, 0);
                controls.update();

                scene.add(model);
                document.getElementById('loading').style.display = 'none';
                URL.revokeObjectURL(glbUrl);

            }}, (progress) => {{
                if (progress.total) {{
                    const percent = Math.round((progress.loaded / progress.total) * 100);
                    const loadingDiv = document.getElementById('loading');
                    if (loadingDiv) loadingDiv.innerHTML = `🔮 加载模型... ${{percent}}%`;
                }}
            }}, (error) => {{
                console.error('加载失败:', error);
                const loadingDiv = document.getElementById('loading');
                if (loadingDiv) loadingDiv.innerHTML = '❌ 模型加载失败，请刷新重试';
            }});

            // 灯光系统
            const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
            scene.add(ambientLight);

            const mainLight = new THREE.DirectionalLight(0xfff5e6, 1.0);
            mainLight.position.set(3, 4, 5);
            mainLight.castShadow = true;
            mainLight.shadow.mapSize.width = 2048;
            mainLight.shadow.mapSize.height = 2048;
            mainLight.shadow.bias = -0.0001;
            scene.add(mainLight);

            const fillLight1 = new THREE.DirectionalLight(0xd4e5ff, 0.4);
            fillLight1.position.set(-3, 2, 4);
            scene.add(fillLight1);

            const fillLight2 = new THREE.DirectionalLight(0xffe8d4, 0.3);
            fillLight2.position.set(2, 3, -4);
            scene.add(fillLight2);

            const rimLight = new THREE.SpotLight(0xffd4a0, 0.6);
            rimLight.position.set(0, 5, -3);
            rimLight.lookAt(0, 1, 0);
            scene.add(rimLight);

            const bottomLight = new THREE.PointLight(0xffaa77, 0.2);
            bottomLight.position.set(0, -1, 0);
            scene.add(bottomLight);

            // 地面
            const planeGeometry = new THREE.PlaneGeometry(20, 20);
            const planeMaterial = new THREE.MeshStandardMaterial({{ 
                color: 0x2a2a4e,
                roughness: 0.8,
                metalness: 0.1
            }});
            const plane = new THREE.Mesh(planeGeometry, planeMaterial);
            plane.rotation.x = -Math.PI / 2;
            plane.position.y = -0.1;
            plane.receiveShadow = true;
            scene.add(plane);

            function animate() {{
                requestAnimationFrame(animate);
                controls.update();
                renderer.render(scene, camera);
            }}
            animate();

            window.addEventListener('resize', onWindowResize, false);
            function onWindowResize() {{
                camera.aspect = window.innerWidth / window.innerHeight;
                camera.updateProjectionMatrix();
                renderer.setSize(window.innerWidth, window.innerHeight);
            }}
        </script>
    </body>
    </html>
    """
    return html


# ============================================
# 会话状态初始化（融合两套状态）
# ============================================
if "selected_style" not in st.session_state:
    st.session_state.selected_style = "缠枝莲纹"
if "selected_pattern_idx" not in st.session_state:
    st.session_state.selected_pattern_idx = 0
if "selected_shape" not in st.session_state:
    st.session_state.selected_shape = "玉壶春"
if "selected_tone" not in st.session_state:
    st.session_state.selected_tone = "白釉"
if "generated_html" not in st.session_state:
    st.session_state.generated_html = None
if "show_result" not in st.session_state:
    st.session_state.show_result = False
if "use_custom_mode" not in st.session_state:
    st.session_state.use_custom_mode = False
if "custom_image_b64" not in st.session_state:
    st.session_state.custom_image_b64 = None
if "selected_color_preset" not in st.session_state:
    st.session_state.selected_color_preset = "原色"
if "bg_threshold" not in st.session_state:
    st.session_state.bg_threshold = 220

# ============================================
# 侧边栏（代码1视觉风格 + 代码2的贴图状态）
# ============================================
with st.sidebar:
    st.markdown(
        '<div style="text-align:center;padding:12px 0;"><span style="font-size:56px;">🏺</span><h2 style="color:#5F3F28;">青韵智绘</h2><p style="color:#9B7A5A;">陶瓷纹样智能贴图系统</p></div>',
        unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### 📦 模型状态")
    for shape_name in SHAPE_MODEL_MAP.keys():
        exists = check_model_exists(shape_name)
        status = "✅" if exists else "❌"
        st.caption(f"{status} {shape_name}")

    st.markdown("---")
    st.markdown("### 🖼️ 贴图状态")
    for pattern_name in PATTERN_FOLDER_MAP.keys():
        images = get_pattern_images(pattern_name)
        count = len(images)
        status = f"✅ ({count}张)" if count > 0 else "❌"
        st.caption(f"{status} {pattern_name}")

    st.markdown("---")
    mode_text = "自定义图片模式" if st.session_state.use_custom_mode else "预设纹样模式"
    tone_color = TONE_DATA.get(st.session_state.selected_tone, TONE_DATA["白釉"])["base"]
    # 获取当前纹样图片数量
    current_images = get_pattern_images(st.session_state.selected_style)
    current_idx = st.session_state.selected_pattern_idx
    img_info = f"第{current_idx+1}张 / 共{len(current_images)}张" if current_images else "无图片"

    st.markdown(f"""
    <div style="background:#FEF6EC; border-radius:28px; padding:16px;">
        <h4 style="color:#C67B3A;">📋 当前配置</h4>
        <ul style="list-style:none; padding-left:0;">
            <li>• 模式：<b>{mode_text}</b></li>
            <li>• 器型：<b>{st.session_state.selected_shape}</b></li>
            <li>• 釉色：<b>{st.session_state.selected_tone}</b> <span class="color-preview" style="background:{tone_color}; width:20px;height:20px;display:inline-block;"></span></li>
            <li>• 纹样：<b>{st.session_state.selected_style}</b> <span style="color:#9B7A5A;font-size:0.8rem;">({img_info})</span></li>
            <li>• 调色：<b>{st.session_state.selected_color_preset}</b></li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# ============================================
# 主页面（代码1的视觉风格）
# ============================================
st.markdown(
    '<div style="text-align:center; margin-bottom:20px;"><h1 style="font-size:2.5rem; margin-bottom:8px;">🏺 青韵智绘</h1><div style="color:#9B7A5A; font-size:1.1rem;">景德镇陶瓷纹样智能设计系统 · 器型 · 釉色 · 贴图 · 调色</div><hr style="border-color:#EADBCA; margin:20px 0;"></div>',
    unsafe_allow_html=True)

# 模式选择
st.markdown("### 选择使用模式")
col_mode1, col_mode2 = st.columns(2)
with col_mode1:
    selected_preset = not st.session_state.use_custom_mode
    class_preset = "mode-card selected" if selected_preset else "mode-card"
    st.markdown(
        f'<div class="{class_preset}"><div style="font-size:52px;">🎨</div><h3>预设纹样模式</h3><p class="info-note">使用系统内置的传统陶瓷纹样贴图</p></div>',
        unsafe_allow_html=True)
    if st.button("选择预设模式", key="select_preset_mode", use_container_width=True):
        st.session_state.use_custom_mode = False
        st.session_state.custom_image_b64 = None
        st.session_state.show_result = False
        st.rerun()
with col_mode2:
    selected_custom = st.session_state.use_custom_mode
    class_custom = "mode-card selected" if selected_custom else "mode-card"
    st.markdown(
        f'<div class="{class_custom}"><div style="font-size:52px;">📷</div><h3>自定义图片模式</h3><p class="info-note">上传自己的图片作为纹样贴图</p></div>',
        unsafe_allow_html=True)
    if st.button("选择自定义模式", key="select_custom_mode", use_container_width=True):
        st.session_state.use_custom_mode = True
        st.session_state.show_result = False
        st.rerun()
st.markdown("---")

# ============================================
# 步骤1：选择器型（代码1风格）
# ============================================
st.markdown("### 步骤1：选择器型")
shape_items = list(SHAPE_DATA.items())
cols_per_row = 5
for idx in range(0, len(shape_items), cols_per_row):
    cols = st.columns(cols_per_row)
    for col_idx, (shape_name, info) in enumerate(shape_items[idx:idx + cols_per_row]):
        with cols[col_idx]:
            is_sel = st.session_state.selected_shape == shape_name
            card_class = "shape-card selected" if is_sel else "shape-card"
            img_html = f'<img src="{info["img"]}" class="shape-img">' if info["img"] else '<div style="font-size:48px;">🏺</div>'
            st.markdown(
                f'<div class="{card_class}">{img_html}<div class="vessel-name">{shape_name}</div><div class="vessel-feature">{info["feature"]}</div><div class="model-status {"loaded" if check_model_exists(shape_name) else "missing"}">{"✓ 已加载" if check_model_exists(shape_name) else "✗ 未找到"}</div></div>',
                unsafe_allow_html=True)
            if st.button("选择", key=f"shape_{shape_name}", use_container_width=True):
                st.session_state.selected_shape = shape_name
                st.session_state.show_result = False
                st.rerun()
st.markdown("---")

# ============================================
# 步骤2/3：根据模式展示不同选项
# ============================================
if st.session_state.use_custom_mode:
    # 自定义图片模式
    st.markdown("### 步骤2：上传您的纹样图片")
    st.markdown(
        '<div style="background:#FEFAF4; border-radius:24px; padding:24px; text-align:center; border:2px dashed #D9B48B; margin-bottom:16px;"><div style="font-size:48px;">📷</div><p style="color:#9B7A5A; margin-top:8px;">支持 JPG / PNG，图片将包裹在陶瓷表面</p></div>',
        unsafe_allow_html=True)
    uploaded_file = st.file_uploader("选择图片文件", type=["jpg", "jpeg", "png"], key="custom_pattern_upload",
                                     label_visibility="collapsed")
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="纹样预览", use_container_width=True, output_format="PNG")
        st.session_state.custom_image_b64 = pil_to_base64(image)
        st.success("✅ 图片已上传")

    st.markdown("### 釉色选择（可选）")
    tone_items = list(TONE_DATA.items())
    for row in range(0, len(tone_items), 6):
        cols = st.columns(6)
        for ci, (tname, tinfo) in enumerate(tone_items[row:row + 6]):
            with cols[ci]:
                sel = st.session_state.selected_tone == tname
                card_cls = "tone-card selected" if sel else "tone-card"
                st.markdown(
                    f'<div class="{card_cls}"><div class="color-preview" style="background:{tinfo["base"]}; width:45px;height:45px;margin:0 auto 10px;"></div><div class="glaze-name">{tname}</div><div class="info-note">{tinfo["desc"]}</div></div>',
                    unsafe_allow_html=True)
                if st.button("选择", key=f"custom_tone_{tname}", use_container_width=True):
                    st.session_state.selected_tone = tname
                    st.session_state.show_result = False
                    st.rerun()

else:
    # 预设纹样模式
    st.markdown("### 步骤2：选择釉色")
    tone_items = list(TONE_DATA.items())
    for row in range(0, len(tone_items), 6):
        cols = st.columns(6)
        for ci, (tname, tinfo) in enumerate(tone_items[row:row + 6]):
            with cols[ci]:
                sel = st.session_state.selected_tone == tname
                card_cls = "tone-card selected" if sel else "tone-card"
                st.markdown(
                    f'<div class="{card_cls}"><div class="color-preview" style="background:{tinfo["base"]}; width:45px;height:45px;margin:0 auto 10px;"></div><div class="glaze-name">{tname}</div><div class="info-note">{tinfo["desc"]}</div></div>',
                    unsafe_allow_html=True)
                if st.button("选择", key=f"preset_tone_{tname}", use_container_width=True):
                    st.session_state.selected_tone = tname
                    st.session_state.show_result = False
                    st.rerun()

    st.markdown("---")
    st.markdown("### 步骤3：选择纹样风格（真实贴图）")

    # 先选择纹样大类
    style_items = list(STYLE_DATA.items())
    style_cols_per_row = 3
    for row_idx in range((len(style_items) + style_cols_per_row - 1) // style_cols_per_row):
        cols = st.columns(style_cols_per_row)
        for col_idx in range(style_cols_per_row):
            item_idx = row_idx * style_cols_per_row + col_idx
            if item_idx < len(style_items):
                style_name, style_info = style_items[item_idx]
                with cols[col_idx]:
                    is_selected = st.session_state.selected_style == style_name
                    has_pattern = check_pattern_exists(style_name)
                    card_class = "style-card selected" if is_selected else "style-card"
                    # 显示第一张作为封面预览
                    previews = style_info.get("previews", [])
                    preview_src = previews[0] if previews else None
                    if preview_src:
                        img_html = f'<img src="{preview_src}" class="pattern-img">'
                    else:
                        img_html = f'<div style="font-size:48px;">{style_info["icon"]}</div>'
                    status_class = "ready" if has_pattern else "missing"
                    img_count = len(previews)
                    status_text = f"✓ {img_count}张图片" if has_pattern else "✗ 未找到贴图"
                    st.markdown(
                        f'<div class="{card_class}">{img_html}<div class="pattern-title">{style_name}</div><div class="info-note">{style_info["desc"]}</div><div class="pattern-status {status_class}">{status_text}</div></div>',
                        unsafe_allow_html=True)
                    if st.button("选择", key=f"style_select_{style_name}", use_container_width=True):
                        st.session_state.selected_style = style_name
                        st.session_state.selected_pattern_idx = 0  # 重置为第一张
                        st.session_state.show_result = False
                        st.rerun()

    # 显示当前选中纹样的所有图片，让用户选择具体哪一张
    current_style = st.session_state.selected_style
    current_style_info = STYLE_DATA.get(current_style, {})
    current_previews = current_style_info.get("previews", [])

    if len(current_previews) > 1:
        st.markdown("---")
        st.markdown(f"### 🎨 {current_style} — 选择具体花纹")
        st.caption(f"共 {len(current_previews)} 张可选，点击选择您喜欢的花纹")

        img_cols_per_row = 4
        for row_idx in range((len(current_previews) + img_cols_per_row - 1) // img_cols_per_row):
            cols = st.columns(img_cols_per_row)
            for col_idx in range(img_cols_per_row):
                img_idx = row_idx * img_cols_per_row + col_idx
                if img_idx < len(current_previews):
                    with cols[col_idx]:
                        is_selected = st.session_state.selected_pattern_idx == img_idx
                        border_color = "#C67B3A" if is_selected else "#EEDFCB"
                        border_width = "3px" if is_selected else "1px"
                        shadow = "0 6px 14px rgba(198,123,58,0.2)" if is_selected else "0 4px 10px rgba(0,0,0,0.02)"
                        st.markdown(
                            f'<div style="border:{border_width} solid {border_color}; border-radius:16px; padding:8px; background:#FFF8EF; box-shadow:{shadow}; transition:all 0.25s ease; cursor:pointer;">'
                            f'<img src="{current_previews[img_idx]}" style="width:100%; height:120px; object-fit:cover; border-radius:12px;">'
                            f'<div style="text-align:center; margin-top:6px; font-size:0.8rem; color:#553B24; font-weight:600;">花纹 #{img_idx+1}</div>'
                            f'{"<div style=\'text-align:center; font-size:0.7rem; color:#C67B3A;\'>✓ 已选中</div>" if is_selected else ""}'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                        if st.button(f"选择 #{img_idx+1}", key=f"pattern_img_select_{img_idx}", use_container_width=True):
                            st.session_state.selected_pattern_idx = img_idx
                            st.session_state.show_result = False
                            st.rerun()

    st.markdown("---")
    st.markdown("### 步骤4：花纹调色")
    st.caption("为选中的纹样调整颜色风格，模拟不同釉下彩效果")

    current_style = STYLE_DATA.get(st.session_state.selected_style, {})
    current_preview = current_style.get("preview")

    col_preview, col_palette = st.columns([1, 3])
    with col_preview:
        # 显示当前选中的具体图片
        current_style_data = STYLE_DATA.get(st.session_state.selected_style, {})
        current_previews_list = current_style_data.get("previews", [])
        selected_idx = st.session_state.selected_pattern_idx
        if current_previews_list and selected_idx < len(current_previews_list):
            selected_preview = current_previews_list[selected_idx]
            st.markdown(f"<div style='text-align:center;'><img src='{selected_preview}' style='width:100%; max-width:150px; border-radius:16px; border:2px solid #D6AF7A;'></div>", unsafe_allow_html=True)
            st.caption(f"当前: {st.session_state.selected_style} · 花纹 #{selected_idx+1}")
        elif current_preview:
            st.markdown(f"<div style='text-align:center;'><img src='{current_preview}' style='width:100%; max-width:150px; border-radius:16px; border:2px solid #D6AF7A;'></div>", unsafe_allow_html=True)
            st.caption(f"当前: {st.session_state.selected_style}")

    with col_palette:
        st.markdown("<div style='margin-bottom:10px;'><b>背景透明阈值</b> <span style='color:#9B7A5A;font-size:12px;'>（值越大，更多浅色变透明）</span></div>", unsafe_allow_html=True)
        bg_threshold = st.slider("", min_value=150, max_value=250, value=st.session_state.bg_threshold, step=5, key="bg_threshold_slider", label_visibility="collapsed")
        st.session_state.bg_threshold = bg_threshold

        preset_items = list(COLOR_PRESETS.items())
        preset_cols_per_row = 5
        for row_idx in range((len(preset_items) + preset_cols_per_row - 1) // preset_cols_per_row):
            cols = st.columns(preset_cols_per_row)
            for col_idx in range(preset_cols_per_row):
                item_idx = row_idx * preset_cols_per_row + col_idx
                if item_idx < len(preset_items):
                    preset_name, preset_info = preset_items[item_idx]
                    with cols[col_idx]:
                        is_selected = st.session_state.selected_color_preset == preset_name
                        card_style = "border: 2px solid #C67B3A; background: #FFF8EF; box-shadow: 0 4px 12px rgba(198,123,58,0.15);" if is_selected else "border: 2px solid transparent; background: rgba(255,252,245,0.95);"
                        st.markdown(f"""
                        <div style="{card_style} border-radius: 20px; padding: 12px 8px; text-align: center; cursor: pointer; transition: all 0.25s ease;">
                            <div class="preset-color" style="background: {preset_info['color']};"></div>
                            <div class="preset-name">{preset_name}</div>
                            <div class="preset-desc">{preset_info['desc']}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        if st.button("选择", key=f"color_preset_{preset_name}", use_container_width=True):
                            st.session_state.selected_color_preset = preset_name
                            st.session_state.show_result = False
                            st.rerun()

st.markdown("---")
step_num = "步骤3" if st.session_state.use_custom_mode else "步骤5"
st.markdown(f"### {step_num}：生成纹样贴图")

current_model_exists = check_model_exists(st.session_state.selected_shape)
if not current_model_exists:
    st.error(f"❌ {st.session_state.selected_shape} 模型文件不存在，请检查models文件夹")
else:
    col_info1, col_info2 = st.columns(2)
    with col_info1:
        st.info(f"🏺 器型：**{st.session_state.selected_shape}**")
    with col_info2:
        st.info(f"🎨 釉色：**{st.session_state.selected_tone}** {TONE_DATA[st.session_state.selected_tone]['desc']}")
    if not st.session_state.use_custom_mode:
        pattern_exists = check_pattern_exists(st.session_state.selected_style)
        if pattern_exists:
            st.success(f"🌸 纹样：**{st.session_state.selected_style}** — 真实贴图已加载")
        else:
            st.warning(f"🌸 纹样：**{st.session_state.selected_style}** — 贴图未找到，将使用后备图案")
        if st.session_state.selected_color_preset != "原色":
            st.info(f"🎨 调色：**{st.session_state.selected_color_preset}** — {COLOR_PRESETS[st.session_state.selected_color_preset]['desc']}")

    can_gen = True
    if st.session_state.use_custom_mode and not st.session_state.custom_image_b64:
        st.warning("⚠️ 请先上传自定义图片")
        can_gen = False

    btn_text = "🔥 生成纹样贴图" if not st.session_state.use_custom_mode else "🔥 使用自定义图片生成"
    if can_gen and st.button(btn_text, use_container_width=True, type="primary"):
        with st.spinner("✨ 智慧生成中，请稍候..."):
            if st.session_state.use_custom_mode:
                st.session_state.generated_html = generate_3d_with_texture(
                    st.session_state.selected_shape,
                    st.session_state.selected_tone,
                    pattern_b64=st.session_state.custom_image_b64,
                    style_name=None
                )
            else:
                st.session_state.generated_html = generate_3d_with_texture(
                    st.session_state.selected_shape,
                    st.session_state.selected_tone,
                    style_name=st.session_state.selected_style,
                    color_preset=st.session_state.selected_color_preset,
                    pattern_idx=st.session_state.selected_pattern_idx
                )
            st.session_state.show_result = True
        st.success("✅ 生成成功！")

if st.session_state.show_result and st.session_state.generated_html:
    st.markdown("---")
    st.markdown("### ✨ 设计成果")

    current_tone = TONE_DATA.get(st.session_state.selected_tone, TONE_DATA["白釉"])
    if st.session_state.use_custom_mode:
        title_text = f"{st.session_state.selected_shape} · 自定义纹样"
    else:
        img_idx_text = f" · 花纹#{st.session_state.selected_pattern_idx+1}" if not st.session_state.use_custom_mode else ""
        color_tag = f" · {st.session_state.selected_color_preset}" if st.session_state.selected_color_preset != "原色" else ""
        title_text = f"{st.session_state.selected_shape} · {st.session_state.selected_style}{img_idx_text}{color_tag}"

    st.markdown(f"""
    <div class="result-panel">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px;">
            <div>
                <h3>{title_text}</h3>
                <p>釉色：{st.session_state.selected_tone} <span class="color-preview" style="background:{current_tone['base']};"></span> <span style="font-size:12px; color:#9B7A5A;">{current_tone['desc']}</span></p>
            </div>
            <div>
                <span style="background:#B77E48; padding:4px 14px; border-radius:40px; color:white; font-size:0.85rem;">AI生成</span>
                <span style="background:#A4784A; padding:4px 14px; border-radius:40px; margin-left:8px; color:white; font-size:0.85rem;">3D交互</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.components.v1.html(st.session_state.generated_html, height=550, scrolling=False)
    st.caption("✨ 鼠标拖拽旋转 | 右键平移 | 滚轮缩放 | 自动旋转中 | 釉色与花纹自然融合")

st.markdown("---")
st.caption("© 2025 青韵智绘 | 真实贴图纹样 | 支持自定义图片 | 柔和光照系统 | 花纹调色 | 釉色花纹融合 | 匠心美学")