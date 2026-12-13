"""Configuración común de los tests."""

import pytest


@pytest.fixture
def anyio_backend() -> str:
    """Ejecuta los tests asíncronos con asyncio."""
    return "asyncio"
