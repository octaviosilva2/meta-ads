"""Camada de acesso à Meta Marketing API (mock ou Graph API real)."""

from functools import lru_cache

from ..config import get_settings
from .mock import MockMetaBackend


@lru_cache
def get_backend():
    settings = get_settings()
    if settings.meta_mode == "graph":
        from .graph import GraphMetaBackend

        return GraphMetaBackend(settings)
    return MockMetaBackend()
