# 模块化架构设计

**版本**：v1.0
**日期**：2025-03-27
**状态**：草案

---

## 1. 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                        API 层 (FastAPI)                     │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────────┐  │
│  │ /font/generate │ │ /font/preview │ │ /font/download │  │
│  └─────────────┘  └─────────────┘  └──────────────────┘  │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    Pipeline 编排器                          │
│                  (core/pipeline.py)                        │
│  - 流程控制                                                 │
│  - 模块协调                                                 │
│  - 错误处理                                                 │
└───────────┬──────────────┬──────────────┬──────────────────┘
            │              │              │
    ┌───────▼──────┐ ┌────▼─────┐ ┌────▼─────────────┐
    │  模块1-7     │ │ 存储层    │ │  质量控制层      │
    │ (modules/)   │ │(storage/) │ │(07_quality_control)│
    └──────────────┘ └───────────┘ └───────────────────┘
```

---

## 2. 模块详细设计

### 2.1 模块1：文字检测 (Text Detection)

**位置**：`modules/01_text_detection/`

**职责**：
- 从截图中检测文字区域
- 返回文字区域的 bounding boxes

**接口定义**：
```python
class TextDetector(ABC):
    @abstractmethod
    def detect(self, image: np.ndarray) -> List[BoundingBox]:
        """检测图像中的文字区域"""
        pass

class BoundingBox:
    x: int
    y: int
    width: int
    height: int
    confidence: float
```

**实现方案**：

1. **PaddleOCRDetector**（默认）
   ```python
   from paddleocr import PaddleOCR
   ocr = PaddleOCR(det=True, rec=False)
   result = ocr.det(image)
   ```
   - 优点：准确率高，支持倾斜文字
   - 缺点：模型文件较大（~100MB）

2. **EasyOCRDetector**（备选）
   ```python
   import easyocr
   reader = easyocr.Reader(['ch_sim', 'en'])
   ```
   - 优点：多语言，易用
   - 缺点：略慢于PaddleOCR

3. **ManualBBoxDetector**（fallback）
   - 用户手动框选文字区域
   - 适用于自动检测失败的情况

**输出**：
```json
{
  "text_regions": [
    {"bbox": [x, y, w, h], "confidence": 0.95},
    ...
  ]
}
```

---

### 2.2 模块2：字符分割 (Char Segmentation)

**位置**：`modules/02_char_segmentation/`

**职责**：
- 将每个文字区域切割成单个字符图像
- 保持字符顺序（从左到右，从上到下）

**接口定义**：
```python
class CharSegmenter(ABC):
    @abstractmethod
    def segment(self, image: np.ndarray, bbox: BoundingBox) -> List[CharImage]:
        """分割文字区域为单个字符"""
        pass

class CharImage:
    image: np.ndarray  # 裁剪后的字符图像
    bbox: BoundingBox   # 在原图中的位置
    order: int          # 阅读顺序
```

**实现方案**：

1. **ProjectionSegmenter**（投影法）
   - 适用于字间距均匀的情况
   - 垂直投影，找谷底作为分割点
   - 简单快速

2. **ContourSegmenter**（轮廓法）
   - 提取字符外轮廓
   - 根据轮廓边界框切割
   - 处理粘连：滴水算法（Watershed）

3. **ConnectedComponentsSegmenter**（连通域）
   - 二值化后标记连通域
   - 每个连通域作为一个字符
   - 适合无粘连情况

**推荐策略**：
```python
def auto_segment(image, bbox):
    # 1. 预处理：灰度化、二值化
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV)[1]

    # 2. 尝试轮廓检测
    contours = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    char_boxes = [cv2.boundingRect(c) for c in contours]

    # 3. 如果轮廓数量合理（与预期字符数接近），使用轮廓法
    if is_reasonable_count(len(char_boxes)):
        return sort_by_position(char_boxes)

    # 4. 否则使用投影法
    return projection_segment(binary)
```

---

### 2.3 模块3：字符识别 (OCR)

**位置**：`modules/03_character_recognition/`

**职责**：
- 识别每个字符图像对应的Unicode字符
- 提供手动校正界面（半自动）

**接口定义**：
```python
class CharRecognizer(ABC):
    @abstractmethod
    def recognize(self, char_image: np.ndarray) -> RecognitionResult:
        """识别单个字符"""
        pass

class RecognitionResult:
    char: str           # 识别出的字符
    confidence: float   # 置信度
    alternatives: List[Tuple[str, float]]  # 备选字符
```

**实现方案**：

1. **PaddleOCRRecognizer**
   ```python
   from paddleocr import PaddleOCR
   ocr = PaddleOCR(rec=True, det=False)
   result = ocr.ocr(char_image, cls=False)
   ```
   - 优点：支持中英文，准确率高
   - 注意：需要调整输入尺寸（32x320等）

2. **TesseractRecognizer**
   ```python
   import pytesseract
   char = pytesseract.image_to_string(char_image, config='--psm 10')
   ```
   - 优点：纯开源，多语言
   - 缺点：中文字符集有限（需训练）

3. **ManualLabeler**（手动标注）
   - 显示字符图像，用户输入对应字符
   - 用于自动识别失败的情况

**半自动流程**：
```
1. 自动识别所有字符
2. 显示结果列表（图像 + 识别字符）
3. 用户可点击修改错误的字符
4. 保存修正后的字符映射
```

---

### 2.4 模块4：矢量化 (Vectorization)

**位置**：`modules/04_vectorization/`

**职责**：
- 将二值字符图像转换为矢量路径（SVG）
- 保持字形轮廓的平滑和简洁

**接口定义**：
```python
class Vectorizer(ABC):
    @abstractmethod
    def vectorize(self, char_image: np.ndarray) -> SVGPath:
        """位图转矢量"""
        pass

class SVGPath:
    commands: List[SVGCommand]  # 贝塞尔曲线指令
    width: int
    height: int

class SVGCommand:
    type: str  # M/move, L/line, C/curve, Q/quad, Z/close
    points: List[Tuple[float, float]]
```

**实现方案**：

1. **PotraceWrapper**（推荐）
   ```python
   import subprocess
   # 1. 保存为PBM格式（potrace要求）
   cv2.imwrite('temp.pbm', binary_image)

   # 2. 调用potrace
   subprocess.run(['potrace', 'temp.pbm', '-s', '-o', 'temp.svg'])

   # 3. 解析SVG文件
   from xml.etree import ElementTree
   tree = ElementTree.parse('temp.svg')
   path_element = tree.find('.//{http://www.w3.org/2000/svg}path')
   d = path_element.get('d')  # SVG path data
   ```

   **关键参数**：
   ```
   -turd-size    # 忽略小于N像素的区域（去噪）
   -opt-tolerance # 曲线优化容差（越大越平滑，但可能失真）
   -longcurve    # 使用长曲线算法
   ```

2. **OpenCV + 自拟合**
   - 提取轮廓：`contours = cv2.findContours(...)`
   - 用Douglas-Peucker算法简化轮廓
   - 拟合贝塞尔曲线（可参考potrace算法）

3. **pypotrace**（如果可用）
   ```python
   import pypotrace
   bitmap = pypotrace.Bitmap(binary_image)
   path = pypotrace.RasterizedBitmap(bitmap).trace()
   # 直接获取SVG路径
   ```

**预处理建议**：
```python
def preprocess_for_vectorization(char_image):
    # 1. 去噪（中值滤波）
    denoised = cv2.medianBlur(char_image, 3)

    # 2. 二值化（Otsu）
    _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # 3. 可选：骨架化（使笔画宽度一致）
    # skeleton = cv2.ximgproc.thinning(binary)

    return binary
```

---

### 2.5 模块5：字体构建 (Font Construction)

**位置**：`modules/05_font_construction/`

**职责**：
- 将字符的SVG路径导入字体文件
- 设置正确的Unicode编码
- 计算字体度量（ascent, descent, width等）
- 生成OTF/TTF文件

**接口定义**：
```python
class FontBuilder(ABC):
    @abstractmethod
    def build_font(self, glyphs: Dict[str, SVGPath], metrics: FontMetrics,
                   output_format: str = "otf") -> bytes:
        """构建字体文件"""
        pass

class FontMetrics:
    ascent: int
    descent: int
    line_gap: int
    char_width: int  # 等宽字体
    # 或 per-glyph metrics: Dict[str, GlyphMetrics]
```

**实现方案**：

1. **FontForgeBuilder**（推荐）
   ```python
   import fontforge

   def build_font_with_fontforge(glyphs, metrics, output_path):
       font = fontforge.font()

       # 设置字体元数据
       font.fontname = "MyFont"
       font.fullname = "MyFont Regular"
       font.familyname = "MyFont"
       font.weight = "Regular"
       font.ascent = metrics.ascent
       font.descent = metrics.descent

       # 导入字形
       for char, svg_path in glyphs.items():
           unicode = ord(char)
           glyph = font.createChar(unicode, char)

           # 导入SVG轮廓
           glyph.importOutlines(svg_path_file)

           # 设置宽度
           glyph.width = metrics.char_width

           # 可选：自动调整左右边距
           glyph.left_side_bearing = 50
           glyph.right_side_bearing = 50

       # 生成字体文件
       font.generate(output_path)
       font.close()
   ```

   **注意事项**：
   - FontForge需要GUI环境（即使是无头模式）
   - 大量字形时可能需要分批处理，避免内存溢出
   - 坐标系统：SVG原点在左上，字体原点在基线左侧

2. **FonttoolsBuilder**（纯Python，高级）
   ```python
   from fontTools.ttLib import TTFont
   from fontTools.ttLib.tables._g_l_y_f import Glyph
   from fontTools.ttLib.tables._h_e_a_d import table__h_e_a_d

   # 手动构建TTF结构（复杂，需要了解字体格式）
   # 适合需要精细控制的情况
   ```

**度量计算**：
```python
def calculate_metrics(char_images):
    """从字符图像计算字体度量"""
    max_ascent = 0
    max_descent = 0
    max_width = 0

    for char, img in char_images.items():
        h, w = img.shape
        # 假设基线在图像底部向上1/4处（经验值）
        baseline = int(h * 0.75)
        ascent = baseline
        descent = h - baseline
        max_ascent = max(max_ascent, ascent)
        max_descent = max(max_descent, descent)
        max_width = max(max_width, w)

    return FontMetrics(
        ascent=max_ascent,
        descent=max_descent,
        line_gap=int(max_ascent * 0.2),
        char_width=max_width
    )
```

---

### 2.6 模块6：字形补全 (Glyph Completion)

**位置**：`modules/06_glyph_completion/`

**职责**：
- 识别截图中未出现但字库需要的字符
- 从外部源获取这些字符的字形
- 保持风格一致性（尽可能）

**接口定义**：
```python
class GlyphCompleter(ABC):
    @abstractmethod
    def complete(self, existing_chars: Set[str],
                 required_chars: Set[str]) -> Dict[str, SVGPath]:
        """补全缺失的字形"""
        pass

class StyleFeatures:
    """字体风格特征"""
    is_serif: bool
    weight: str  # "Light", "Regular", "Bold"
    width: str   # "Condensed", "Normal", "Extended"
    # 更多特征...
```

**实现方案**：

#### 方案B：Google Fonts补全（推荐V1）

```python
class GoogleFontsCompleter:
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.fonts_cache = {}

    def complete(self, existing_chars, required_chars):
        missing = required_chars - existing_chars
        if not missing:
            return {}

        # 1. 分析截图字体的风格
        style = self.analyze_style(existing_chars)

        # 2. 从Google Fonts搜索相似字体
        similar_font = self.find_similar_font(style)

        # 3. 下载字体文件
        ttf_path = self.download_google_font(similar_font)

        # 4. 提取缺失字符的字形
        glyphs = self.extract_glyphs(ttf_path, missing)

        # 5. 转换为SVG路径
        svg_glyphs = {}
        for char, glyph in glyphs.items():
            svg_glyphs[char] = self.glyph_to_svg(glyph)

        return svg_glyphs

    def analyze_style(self, existing_chars):
        """分析字体风格（简化版）"""
        # TODO: 从字符图像提取特征
        # 临时：让用户选择或使用默认值
        return StyleFeatures(
            is_serif=False,  # 无衬线
            weight="Regular",
            width="Normal"
        )

    def find_similar_font(self, style):
        """查询Google Fonts API"""
        import requests
        url = "https://www.googleapis.com/webfonts/v1/webfonts"
        params = {"key": self.api_key, "sort": "popularity"}
        response = requests.get(url, params=params)

        # 筛选匹配风格的字体
        for font in response.json()["items"]:
            if self.matches_style(font, style):
                return font["family"]

        return "Noto Sans"  # fallback

    def extract_glyphs(self, ttf_path, chars):
        """从TTF提取指定字符的字形"""
        from fontTools.ttLib import TTFont
        font = TTFont(ttf_path)

        glyphs = {}
        cmap = font['cmap'].getBestCmap()

        for char in chars:
            code = ord(char)
            if code in cmap:
                glyph_name = cmap[code]
                glyph = font['glyf'][glyph_name] if glyph_name in font['glyf'] else None
                if glyph:
                    glyphs[char] = glyph

        return glyphs
```

**注意事项**：
- Google Fonts API需要API key（免费申请）
- 不是所有汉字都有（Google Fonts的中文字体有限）
- 风格匹配算法需要调优

---

### 2.7 模块7：质量控制 (Quality Control)

**位置**：`modules/07_quality_control/`

**职责**：
- 生成字体预览（大段文字渲染）
- 自动检查字形完整性
- 提供手动调整接口

**接口定义**：
```python
class QualityController:
    def validate(self, font_path: str) -> ValidationReport:
        """验证字体质量"""
        pass

    def generate_preview(self, font_path: str,
                        sample_text: str,
                        output_path: str):
        """生成预览图"""
        pass

class ValidationReport:
    is_valid: bool
    issues: List[ValidationIssue]
    metrics: Dict[str, float]

class ValidationIssue:
    severity: str  # "error", "warning", "info"
    message: str
    glyph: Optional[str]
```

**功能**：

1. **自动验证**
   - 检查所有必需字符是否都有字形
   - 字形是否有自相交（invalid outline）
   - 轮廓节点数是否过多（性能问题）
   - 度量是否合理（如ascent > 0）

2. **预览生成**
   ```python
   from PIL import Image, ImageDraw, ImageFont

   def generate_preview(font_path, sample_text, output_path):
       font = ImageFont.truetype(font_path, 48)
       img = Image.new('RGB', (1200, 400), color='white')
       draw = ImageDraw.Draw(img)
       draw.text((50, 50), sample_text, font=font, fill='black')
       img.save(output_path)
   ```

3. **手动调整**
   - 可选：启动FontForge让用户编辑
   - 或者提供Web界面简单调整（移动节点）

---

## 3. 核心流程编排

**文件**：`core/pipeline.py`

```python
class FontGenerationPipeline:
    def __init__(self, config: PipelineConfig):
        self.detector = create_detector(config)
        self.segmenter = create_segmenter(config)
        self.recognizer = create_recognizer(config)
        self.vectorizer = create_vectorizer(config)
        self.builder = create_builder(config)
        self.completer = create_completer(config)
        self.validator = QualityController()

    async def generate(self, screenshot: np.ndarray,
                      charset: Set[str],
                      options: GenerationOptions) -> GenerationResult:
        """主流程"""

        # 步骤1：文字检测
        regions = await self.detector.detect(screenshot)

        # 步骤2：字符分割
        all_chars = []
        for region in regions:
            chars = await self.segmenter.segment(screenshot, region)
            all_chars.extend(chars)

        # 步骤3：字符识别（半自动）
        recognized = await self.recognizer.recognize_batch(all_chars)
        # 如果需要人工校正，暂停并等待用户确认

        # 步骤4：矢量化
        svg_glyphs = {}
        for char, char_img in recognized.items():
            svg = await self.vectorizer.vectorize(char_img)
            svg_glyphs[char] = svg

        # 步骤5：计算字体度量
        metrics = calculate_metrics(recognized.keys(), svg_glyphs)

        # 步骤6：字形补全（如果需要）
        if options.auto_complete:
            existing = set(recognized.keys())
            missing = charset - existing
            if missing:
                additional_glyphs = await self.completer.complete(existing, charset)
                svg_glyphs.update(additional_glyphs)

        # 步骤7：构建字体
        font_data = await self.builder.build_font(
            svg_glyphs, metrics, options.format
        )

        # 步骤8：质量验证
        report = self.validator.validate(font_data)

        return GenerationResult(
            font_data=font_data,
            report=report,
            recognized_chars=set(recognized.keys()),
            missing_chars=charset - set(recognized.keys())
        )
```

---

## 4. 数据模型

### 4.1 API Schema

```python
# api/models/schemas.py
from pydantic import BaseModel, Field
from typing import Set, Optional, List

class FontGenerateRequest(BaseModel):
    charset: str = "common"  # "common", "all", "custom"
    custom_chars: Optional[Set[str]] = None
    format: str = "otf"
    auto_complete: bool = True
    vectorization_quality: str = "balanced"  # "high", "balanced", "fast"

class FontGenerateResponse(BaseModel):
    task_id: str
    status: str
    font_url: Optional[str] = None
    preview_url: Optional[str] = None
    missing_glyphs: Optional[List[str]] = None
    validation_report: Optional[ValidationReport] = None

class ValidationReport(BaseModel):
    is_valid: bool
    issues: List[Dict[str, Any]]
    total_glyphs: int
    missing_glyphs: int
```

---

## 5. 配置管理

**文件**：`core/config.py`

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # 路径配置
    UPLOAD_DIR: str = "./data/uploads"
    OUTPUT_DIR: str = "./data/fonts"
    PREVIEW_DIR: str = "./data/previews"

    # OCR配置
    OCR_ENGINE: str = "paddle"  # "paddle" | "easy" | "tesseract"
    PADDLE_MODEL_DIR: Optional[str] = None

    # 矢量化配置
    VECTORIZATION_QUALITY: str = "balanced"
    POTRACE_TURD_SIZE: int = 2
    POTRACE_OPT_TOLERANCE: float = 0.2

    # FontForge配置
    FONTFORGE_PATH: str = "/usr/bin/fontforge"
    FONT_EM_SIZE: int = 1000  # EM square大小

    # Google Fonts配置
    GOOGLE_FONTS_API_KEY: Optional[str] = None

    # 字体度量模板
    DEFAULT_ASCENT: int = 800
    DEFAULT_DESCENT: int = 200
    DEFAULT_CHAR_WIDTH: int = 600

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## 6. 存储设计

### 6.1 文件系统结构

```
data/
├── uploads/
│   └── {task_id}/
│       ├── original.png        # 原始截图
│       ├── regions.json        # 检测到的文字区域
│       ├── chars/
│       │   ├── 一.png
│       │   ├── 二.png
│       │   └── ...
│       └── recognition.json    # 识别结果（用户校正后）
│
├── svgs/
│   └── {task_id}/
│       ├── 一.svg
│       ├── 二.svg
│       └── ...
│
├── fonts/
│   └── {task_id}/
│       ├── font.otf
│       ├── font.ttf
│       ├── preview.png
│       └── metadata.json
│
└── cache/
    ├── google_fonts/   # 缓存的Google Fonts文件
    └── vectorized/     # 缓存的矢量化结果
```

### 6.2 数据库设计（可选）

```sql
-- 任务记录
CREATE TABLE font_generation_tasks (
    task_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(100),
    original_image_path TEXT,
    status VARCHAR(20),  -- pending, processing, completed, failed
    created_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT
);

-- 字体元数据
CREATE TABLE fonts (
    font_id VARCHAR(36) PRIMARY KEY,
    task_id VARCHAR(36),
    font_name VARCHAR(100),
    format VARCHAR(10),
    file_path TEXT,
    char_count INT,
    download_count INT DEFAULT 0,
    created_at TIMESTAMP
);
```

---

## 7. 错误处理与日志

### 7.1 错误分类

| 类型 | 说明 | 处理策略 |
|------|------|---------|
| **用户错误** | 上传文件格式错误、字符集太大等 | 立即返回400，说明原因 |
| **处理失败** | 某个模块处理失败（如矢量化失败） | 重试机制 → 人工介入 |
| **系统错误** | 依赖服务不可用（如FontForge崩溃） | 记录日志，返回500，告警 |
| **外部依赖** | Google Fonts API不可用 | 降级到本地补全或跳过 |

### 7.2 日志结构

```python
import logging
logger = logging.getLogger(__name__)

# 示例日志
logger.info("Font generation started", extra={
    "task_id": task_id,
    "image_size": image.shape,
    "charset": charset
})

logger.warning("OCR confidence low", extra={
    "task_id": task_id,
    "char": char,
    "confidence": 0.65
})

logger.error("FontForge failed", extra={
    "task_id": task_id,
    "error": str(e),
    "glyph_count": len(glyphs)
})
```

---

## 8. 性能优化建议

1. **异步处理**：
   - 使用 `async/await` 避免阻塞
   - I/O密集型操作（文件读写、网络请求）用异步

2. **缓存策略**：
   - 相同截图 → 缓存结果
   - Google Fonts下载 → 本地缓存
   - 矢量化结果 → 缓存（相同字符图像）

3. **批量处理**：
   - 字符矢量化可并行处理（concurrent.futures）
   - 字体构建批量导入（FontForge性能）

4. **资源管理**：
   - 及时释放图像内存（`del image; gc.collect()`）
   - FontForge对象及时关闭（`font.close()`）

---

## 9. 扩展性考虑

### 9.1 插件化设计

每个模块都通过工厂函数创建，便于替换：

```python
# modules/__init__.py
def create_detector(config) -> TextDetector:
    if config.ocr_engine == "paddle":
        return PaddleOCRDetector()
    elif config.ocr_engine == "easy":
        return EasyOCRDetector()
    else:
        return ManualBBoxDetector()

# 用户可通过配置文件选择实现
```

### 9.2 未来升级方向

- **V2**：集成DeepVecFont进行智能补全
- **V3**：支持Web界面（实时预览、手动编辑）
- **V4**：分布式处理（多个worker处理不同模块）

---

## 待确认事项

- [ ] 是否支持多行文本截图？（目前设计支持）
- [ ] 字符排序算法（RTL/LTR，竖排文字？）
- [ ] 如何处理截图中非文字元素（装饰、图标）？
- [ ] 是否支持彩色字体（COLR/CPAL）？（V1暂不支持）

---

**下一步**：实现核心流程原型（pipeline.py + 各模块的最小实现）
