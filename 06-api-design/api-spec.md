# API 设计文档

**版本**：v1.0
**日期**：2025-03-27
**基础URL**：`/api/v1`

---

## 1. 接口概览

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/font/generate` | 生成字体 | 可选 |
| GET | `/font/{task_id}` | 查询任务状态 | 可选 |
| GET | `/font/{task_id}/download` | 下载字体文件 | 可选 |
| POST | `/font/{task_id}/adjust` | 手动调整后重新生成 | 可选 |
| GET | `/fonts` | 列出已生成的字体 | 可选 |
| DELETE | `/font/{task_id}` | 删除任务数据 | 可选 |

---

## 2. 详细接口说明

### 2.1 生成字体

**POST** `/font/generate`

**功能**：上传截图，生成字体文件

**请求类型**：`multipart/form-data`

**参数**：

| 字段名 | 类型 | 必填 | 说明 | 示例 |
|--------|------|------|------|------|
| `image` | file | 是 | 截图文件（PNG/JPG） | - |
| `charset` | string | 否 | 字符集类型 | `"common"` / `"all"` / `"custom"` |
| `custom_chars` | string | 条件 | 自定义字符集（JSON字符串） | `"[\"一\",\"二\",\"三\"]"` |
| `format` | string | 否 | 输出格式 | `"otf"`（默认）或 `"ttf"` |
| `auto_complete` | boolean | 否 | 是否自动补全缺失字符 | `true`（默认） |
| `vectorization_quality` | string | 否 | 矢量化质量 | `"high"` / `"balanced"` / `"fast"` |
| `async` | boolean | 否 | 是否异步处理 | `false`（默认） |
| `font_name` | string | 否 | 自定义字体名称 | `"MyCustomFont"` |

**默认值**：
- `charset` = "common"（常用汉字6763 + 基本拉丁96）
- `format` = "otf"
- `auto_complete` = true
- `vectorization_quality` = "balanced"
- `async` = false

**同步响应**（`async=false`）：

```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "completed",
  "font_name": "MyCustomFont",
  "font_url": "/api/v1/font/a1b2c3d4-e5f6-7890-abcd-ef1234567890/download",
  "preview_url": "/api/v1/font/a1b2c3d4-e5f6-7890-abcd-ef1234567890/preview",
  "stats": {
    "total_chars": 6860,
    "recognized_chars": 24,
    "completed_chars": 6860,
    "processing_time": 45.3
  },
  "validation": {
    "is_valid": true,
    "issues": []
  }
}
```

**异步响应**（`async=true`）：

```json
{
  "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "pending",
  "message": "Task queued. Poll /api/v1/font/{task_id} for status."
}
```

**错误响应**：

```json
{
  "error": "InvalidImageError",
  "message": "Uploaded file is not a valid image",
  "details": {
    "file_size": "5MB",
    "max_size": "10MB"
  }
}
```

**状态码**：
- `200`：成功（同步返回结果）
- `202`：已接受（异步返回task_id）
- `400`：请求参数错误
- `413`：文件过大
- `422`：图像无法处理
- `500`：服务器内部错误

---

### 2.2 查询任务状态

**GET** `/font/{task_id}`

**功能**：查询生成任务的进度和结果

**路径参数**：
- `task_id`：任务UUID

**同步任务**（已完成）：
```json
{
  "task_id": "a1b2c3d4...",
  "status": "completed",
  "created_at": "2025-03-27T16:30:00Z",
  "completed_at": "2025-03-27T16:30:45Z",
  "result": {
    "font_url": "/api/v1/font/.../download",
    "preview_url": "/api/v1/font/.../preview",
    "missing_glyphs": []
  }
}
```

**异步任务**（处理中）：
```json
{
  "task_id": "a1b2c3d4...",
  "status": "processing",
  "progress": {
    "stage": "vectorization",
    "current": 45,
    "total": 100,
    "estimated_remaining": 30
  },
  "created_at": "2025-03-27T16:30:00Z"
}
```

**异步任务**（失败）：
```json
{
  "task_id": "a1b2c3d4...",
  "status": "failed",
  "error": {
    "stage": "font_build",
    "message": "FontForge crashed: out of memory",
    "suggestions": [
      "Try with smaller charset",
      "Increase memory limit"
    ]
  }
}
```

**状态说明**：
- `pending`：任务已入队，等待处理
- `processing`：正在处理
- `completed`：已完成
- `failed`：失败

---

### 2.3 下载字体文件

**GET** `/font/{task_id}/download`

**功能**：下载生成的字体文件

**查询参数**：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `format` | string | 否 | 强制指定格式（覆盖原始设置） |

**响应**：
- `Content-Type`：`font/otf` 或 `font/ttf`
- `Content-Disposition`：`attachment; filename="MyFont.otf"`

**示例**：
```
GET /api/v1/font/a1b2c3d4-e5f6-7890-abcd-ef1234567890/download?format=ttf
```

---

### 2.4 生成预览图

**GET** `/font/{task_id}/preview`

**功能**：生成字体的预览图像

**查询参数**：

| 参数 | 类型 | 必填 | 说明 | 默认值 |
|------|------|------|------|--------|
| `text` | string | 否 | 预览文字 | 常用汉字段落 |
| `size` | integer | 否 | 字体大小（px） | 48 |
| `bg_color` | string | 否 | 背景颜色（hex） | `#ffffff` |
| `text_color` | string | 否 | 文字颜色（hex） | `#000000` |

**响应**：
- `Content-Type`：`image/png`
- 直接返回PNG图像

**示例**：
```
GET /api/v1/font/a1b2c3d4-e5f6-7890-abcd-ef1234567890/preview?size=72&text=测试字体
```

---

### 2.5 手动调整并重新生成

**POST** `/font/{task_id}/adjust`

**功能**：用户修正识别结果或字形轮廓后，重新生成字体

**请求类型**：`application/json`

**请求体**：

```json
{
  "corrections": {
    "字符": {
      "image": "data:image/png;base64,...",  // 可选：上传修正后的字符图像
      "vector_path": "M10,10 L100,100...",   // 可选：直接提供SVG路径
      "width": 600,                          // 可选：调整字符宽度
      "unicode": "0x4E00"                    // 可选：修改Unicode码
    }
  },
  "rebuild_all": false  // true=全部重新构建，false=仅替换修正的字符
}
```

**响应**：
```json
{
  "task_id": "b2c3d4e5-f6a7-8901-bcde-f23456789012",
  "status": "processing",
  "message": "Adjustment applied, regenerating..."
}
```

---

### 2.6 列出已生成的字体

**GET** `/fonts`

**功能**：获取用户已生成的字体列表

**查询参数**：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `page` | integer | 否 | 页码 | 1 |
| `limit` | integer | 否 | 每页数量 | 20 |
| `sort` | string | 否 | 排序字段 | `-created_at` |

**响应**：
```json
{
  "total": 150,
  "page": 1,
  "limit": 20,
  "fonts": [
    {
      "font_id": "uuid",
      "font_name": "MyFont1",
      "format": "otf",
      "char_count": 6860,
      "preview_url": "/api/v1/font/.../preview",
      "download_url": "/api/v1/font/.../download",
      "created_at": "2025-03-27T16:30:00Z",
      "download_count": 5
    }
  ]
}
```

---

### 2.7 删除字体

**DELETE** `/font/{task_id}`

**功能**：删除任务及其关联文件

**响应**：
```json
{
  "deleted": true,
  "task_id": "a1b2c3d4..."
}
```

---

## 3. 错误码说明

| 错误码 | HTTP状态 | 说明 | 建议操作 |
|--------|---------|------|---------|
| `INVALID_IMAGE` | 400 | 图像文件无效 | 检查文件格式 |
| `IMAGE_TOO_LARGE` | 413 | 图像超过大小限制 | 使用<10MB的图片 |
| `NO_TEXT_DETECTED` | 422 | 未检测到文字 | 上传清晰文字截图 |
| `UNSUPPORTED_CHARSET` | 400 | 不支持的字符集 | 使用"common"或"custom" |
| `TASK_NOT_FOUND` | 404 | 任务不存在 | 检查task_id |
| `FONT_FORGE_ERROR` | 500 | 字体构建失败 | 联系管理员 |
| `GOOGLE_FONTS_API_ERROR` | 502 | Google Fonts不可用 | 稍后重试 |
| `INSUFFICIENT_MEMORY` | 500 | 内存不足 | 减少字符数量 |

---

## 4. 限流与认证（可选）

### 4.1 速率限制
- 每个IP：60次/分钟
- 每个用户（如登录）：300次/分钟

### 4.2 认证
V1不强制认证，V2可添加：
- API Key
- JWT Token
- OAuth2

---

## 5. 示例代码

### Python示例

```python
import requests

# 生成字体
with open('screenshot.png', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/font/generate',
        files={'image': f},
        data={
            'charset': 'common',
            'format': 'otf',
            'auto_complete': 'true'
        }
    )

result = response.json()
task_id = result['task_id']

# 轮询等待完成（同步模式下不需要）
import time
while True:
    status = requests.get(f'http://localhost:8000/api/v1/font/{task_id}').json()
    if status['status'] == 'completed':
        break
    time.sleep(2)

# 下载字体
font_url = status['font_url']
font_data = requests.get(font_url).content
with open('MyFont.otf', 'wb') as f:
    f.write(font_data)

# 获取预览
preview = requests.get(status['preview_url']).content
with open('preview.png', 'wb') as f:
    f.write(preview)
```

### JavaScript示例

```javascript
// 生成字体
const formData = new FormData();
formData.append('image', document.getElementById('file').files[0]);
formData.append('charset', 'common');
formData.append('format', 'otf');

const response = await fetch('/api/v1/font/generate', {
  method: 'POST',
  body: formData
});

const result = await response.json();

if (result.status === 'completed') {
  // 下载字体
  const fontUrl = result.font_url;
  // 或预览
  document.getElementById('preview').src = result.preview_url;
}
```

---

## 6. WebSocket（可选）

用于实时推送进度更新（替代轮询）：

```javascript
const ws = new WebSocket(`ws://localhost:8000/ws/tasks/${task_id}`);

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(`Progress: ${data.progress}% - ${data.stage}`);
};
```

---

## 7. OpenAPI/Swagger

FastAPI自动生成，可通过 `/docs` 访问。

额外配置示例：
```python
# api/main.py
app = FastAPI(
    title="Font From Scratch API",
    description="从截图生成字体的REST API",
    version="1.0.0"
)
```

---

## 8. 兼容性考虑

- **CORS**：允许所有源（或配置白名单）
- **内容协商**：支持`Accept: application/json`和`Accept: image/png`
- **缓存**：
  - `Cache-Control: public, max-age=3600` 用于预览图
  - `Cache-Control: no-cache` 用于生成接口
- **压缩**：字体文件启用gzip（如果传输网络）

---

**待补充**：
- [ ] 详细的请求/响应示例（每个端点）
- [ ] 性能指标（P95响应时间、吞吐量）
- [ ] 监控指标（Prometheus格式）
