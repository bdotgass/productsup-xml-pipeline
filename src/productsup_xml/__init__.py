"""
Top-level package exports for the ProductsUP XML pipeline.
"""

from .ui import launch_ui
from .pipeline import run_pipeline, PARSER_REGISTRY

__all__ = [
    "launch_ui",
    "run_pipeline",
    "PARSER_REGISTRY",
]
