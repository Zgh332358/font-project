# modules/04_vectorization/__init__.py
from .vectorizer import Vectorizer, SVGPath, SVGCommand
from .potrace_wrapper import PotraceWrapper
from .preprocess import preprocess_for_vectorization, deskew

VECTORIZERS = {
    "potrace": PotraceWrapper,
}


def create_vectorizer(vectorizer_type: str = "potrace", **kwargs):
    """Factory for creating vectorizers."""
    if vectorizer_type not in VECTORIZERS:
        raise ValueError(
            f"Unknown vectorizer: {vectorizer_type}. "
            f"Available: {list(VECTORIZERS.keys())}"
        )
    return VECTORIZERS[vectorizer_type](**kwargs)
