# api/routes/font.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from typing import Set, Optional
import json
from pathlib import Path

from api.models.schemas import (
    FontGenerateRequest,
    FontGenerateResponse,
    TaskStatusResponse,
    ErrorResponse
)
from api.dependencies import get_pipeline, get_storage
from core.pipeline import FontGenerationPipeline
from storage.font_storage import FontStorage

router = APIRouter(prefix="/font", tags=["font"])

# In-memory task storage (would use DB in production)
_tasks: Dict[str, Dict] = {}


@router.post("/generate", response_model=FontGenerateResponse)
async def generate_font(
    request: FontGenerateRequest,
    pipeline: FontGenerationPipeline = Depends(get_pipeline),
    storage: FontStorage = Depends(get_storage)
):
    """
    Generate font from uploaded screenshot.

    - If async=false (default), returns result synchronously.
    - If async=true, returns task_id for polling.
    """
    # For now, we only support synchronous processing
    if request.async:
        # TODO: Implement async task queue
        raise HTTPException(status_code=501, detail="Async processing not yet implemented")

    # Validate charset
    if request.charset == "custom" and not request.custom_chars:
        raise HTTPException(status_code=400, detail="custom_chars required when charset=custom")

    # Determine required character set
    if request.charset == "common":
        # Common Chinese + Latin (simplified)
        required_chars = get_common_charset()
    elif request.charset == "all":
        # Full Unicode ranges (too large for demo)
        raise HTTPException(status_code=400, detail="charset='all' not supported in V1")
    else:
        required_chars = request.custom_chars or set()

    # Check if file is provided (in real implementation, would be from multipart form)
    # For now, this is a placeholder - actual implementation would receive file upload
    raise HTTPException(status_code=501, detail="Direct upload endpoint not yet implemented")


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: str,
    storage: FontStorage = Depends(get_storage)
):
    """Get status of a font generation task."""
    if task_id not in _tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = _tasks[task_id]
    return TaskStatusResponse(
        task_id=task_id,
        status=task["status"],
        created_at=task["created_at"],
        completed_at=task.get("completed_at"),
        progress=task.get("progress"),
        result=task.get("result"),
        error=task.get("error")
    )


@router.get("/{task_id}/download")
async def download_font(
    task_id: str,
    format: str = "otf",
    storage: FontStorage = Depends(get_storage)
):
    """Download generated font file."""
    if not storage.exists(task_id, format):
        raise HTTPException(status_code=404, detail="Font not found")

    font_data = storage.load(task_id, format)
    if not font_data:
        raise HTTPException(status_code=404, detail="Font file not found")

    from fastapi.responses import Response
    media_type = "font/otf" if format == "otf" else "font/ttf"
    return Response(content=font_data, media_type=media_type,
                    headers={"Content-Disposition": f"attachment; filename=font.{format}"})


@router.get("/{task_id}/preview")
async def get_preview(
    task_id: str,
    storage: FontStorage = Depends(get_storage)
):
    """Get font preview image."""
    preview_path = storage.base_dir / task_id / "preview.png"
    if not preview_path.exists():
        raise HTTPException(status_code=404, detail="Preview not found")

    from fastapi.responses import FileResponse
    return FileResponse(str(preview_path))


@router.post("/{task_id}/adjust")
async def adjust_font(
    task_id: str,
    adjustments: Dict[str, Any],
    pipeline: FontGenerationPipeline = Depends(get_pipeline),
    storage: FontStorage = Depends(get_storage)
):
    """
    Manual adjustment and regeneration.

    Allows user to correct OCR errors or adjust metrics.
    """
    if task_id not in _tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    # Load existing data
    task = _tasks[task_id]
    if task["status"] != "completed":
        raise HTTPException(status_code=400, detail="Cannot adjust incomplete task")

    # Apply adjustments (placeholder)
    # Would re-run generation with corrected data

    return {"task_id": task_id, "message": "Adjustment applied (placeholder)"}


@router.get("/", response_model=List[Dict[str, Any]])
async def list_fonts(
    storage: FontStorage = Depends(get_storage)
):
    """List all generated fonts."""
    fonts = []
    for task_dir in storage.base_dir.iterdir():
        if task_dir.is_dir():
            meta_file = task_dir / "metadata.json"
            if meta_file.exists():
                import json
                meta = json.loads(meta_file.read_text())
                fonts.append(meta)
    return fonts


@router.delete("/{task_id}")
async def delete_font(
    task_id: str,
    storage: FontStorage = Depends(get_storage)
):
    """Delete a generated font and its data."""
    if storage.delete(task_id):
        _tasks.pop(task_id, None)
        return {"message": f"Font {task_id} deleted"}
    raise HTTPException(status_code=404, detail="Font not found")


def get_common_charset() -> Set[str]:
    """Get common character set (CJK + Latin)."""
    # Simplified: common 6763 Chinese chars + basic Latin
    # In production, would load from file
    basic_latin = set(chr(i) for i in range(32, 127))  # ASCII printable
    # Placeholder for common Chinese chars
    common_chinese = set("的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严龙飞")

    return basic_latin | common_chinese


def get_all_charset() -> Set[str]:
    """Get full character set (not implemented in V1)."""
    raise NotImplementedError("Full charset not available in V1")
