# api/routes/preview.py
from fastapi import APIRouter, Depends, HTTPException
from pathlib import Path

from api.dependencies import get_storage
from storage.font_storage import FontStorage

router = APIRouter(prefix="/preview", tags=["preview"])


@router.get("/{task_id}")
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
