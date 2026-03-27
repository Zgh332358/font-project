# modules/05_font_construction/__init__.py
from .builder import FontBuilder, FontMetrics
from .fontforge_builder import FontForgeBuilder
from .metrics import calculate_metrics

BUILDERS = {
    "fontforge": FontForgeBuilder,
}


def create_builder(builder_type: str = "fontforge", **kwargs):
    """Factory for creating font builders."""
    if builder_type not in BUILDERS:
        raise ValueError(
            f"Unknown builder: {builder_type}. "
            f"Available: {list(BUILDERS.keys())}"
        )
    return BUILDERS[builder_type](**kwargs)
