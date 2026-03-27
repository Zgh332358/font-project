# storage/font_storage.py
from pathlib import Path
from typing import Optional, BinaryIO
import uuid
from datetime import datetime


class FontStorage:
    """Simple file-based storage for generated fonts."""

    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save(self, font_data: bytes, task_id: str,
             format: str = "otf", metadata: Optional[dict] = None) -> Path:
        """Save font file."""
        task_dir = self.base_dir / task_id
        task_dir.mkdir(exist_ok=True)

        filename = f"font.{format}"
        font_path = task_dir / filename
        font_path.write_bytes(font_data)

        # Save metadata if provided
        if metadata:
            import json
            meta_path = task_dir / "metadata.json"
            meta_path.write_text(json.dumps(metadata, indent=2, default=str))

        return font_path

    def load(self, task_id: str, format: str = "otf") -> Optional[bytes]:
        """Load font file."""
        font_path = self.base_dir / task_id / f"font.{format}"
        if font_path.exists():
            return font_path.read_bytes()
        return None

    def get_path(self, task_id: str, format: str = "otf") -> Path:
        """Get path to font file."""
        return self.base_dir / task_id / f"font.{format}"

    def delete(self, task_id: str) -> bool:
        """Delete all files for a task."""
        task_dir = self.base_dir / task_id
        if task_dir.exists():
            import shutil
            shutil.rmtree(task_dir)
            return True
        return False

    def exists(self, task_id: str, format: str = "otf") -> bool:
        """Check if font exists."""
        return self.get_path(task_id, format).exists()


class FileCache:
    """Simple file-based cache."""

    def __init__(self, cache_dir: Path):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get(self, key: str) -> Optional[bytes]:
        """Get cached value."""
        cache_file = self._key_to_path(key)
        if cache_file.exists():
            return cache_file.read_bytes()
        return None

    def set(self, key: str, value: bytes, ttl_seconds: Optional[int] = None):
        """Set cached value."""
        cache_file = self._key_to_path(key)
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_bytes(value)

    def invalidate(self, key: str) -> bool:
        """Remove from cache."""
        cache_file = self._key_to_path(key)
        if cache_file.exists():
            cache_file.unlink()
            return True
        return False

    def clear(self):
        """Clear all cache."""
        import shutil
        if self.cache_dir.exists():
            shutil.rmtree(self.cache_dir)
            self.cache_dir.mkdir()

    def _key_to_path(self, key: str) -> Path:
        """Convert key to file path (simple hash)."""
        import hashlib
        key_hash = hashlib.md5(key.encode()).hexdigest()[:8]
        return self.cache_dir / key_hash[:2] / key_hash[2:4] / key_hash
