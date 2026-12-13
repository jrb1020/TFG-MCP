"""Tests de la tool get_repo_summary a través del protocolo MCP, con GitHub simulado."""

from collections.abc import AsyncIterator
from typing import Any

import httpx2
import pytest
from mcp import Client
from mcp.types import CallToolResult, TextContent

from tfg_mcp import server
from tfg_mcp.github import GitHubClient

REPO_URL = "https://github.com/jrb1020/TFG-MCP"

# Subconjunto de la respuesta de GET /repos/{owner}/{repo} con los campos que usa la tool.
GITHUB_REPO: dict[str, Any] = {
    "full_name": "jrb1020/TFG-MCP",
    "html_url": REPO_URL,
    "description": "Servidor MCP para comparar TFG",
    "created_at": "2026-12-04T10:58:00Z",
    "pushed_at": "2026-12-12T19:20:00Z",
    "language": "Python",
    "size": 512,
    "license": {"key": "mit", "spdx_id": "MIT"},
    "topics": ["mcp", "tfg"],
    "fork": False,
}


def fake_github(monkeypatch: pytest.MonkeyPatch, response: httpx2.Response) -> None:
    """Hace que la tool hable con un GitHub simulado que siempre devuelve ``response``."""
    transport = httpx2.MockTransport(lambda _: response)
    monkeypatch.setattr(GitHubClient, "from_env", lambda: GitHubClient(transport=transport))


def text_of(result: CallToolResult) -> str:
    """Texto del primer bloque de contenido del resultado."""
    content = result.content[0]
    assert isinstance(content, TextContent)
    return content.text


@pytest.fixture
async def client() -> AsyncIterator[Client]:
    """Cliente MCP conectado en memoria al servidor."""
    async with Client(server.mcp, raise_exceptions=True) as connected:
        yield connected


@pytest.mark.anyio
async def test_la_tool_se_publica_con_esquema_de_salida_y_de_solo_lectura(client: Client) -> None:
    tools = {tool.name: tool for tool in (await client.list_tools()).tools}
    tool = tools["get_repo_summary"]
    assert tool.output_schema is not None
    assert tool.annotations is not None
    assert tool.annotations.read_only_hint is True


@pytest.mark.anyio
async def test_devuelve_el_resumen_del_repositorio(
    client: Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_github(monkeypatch, httpx2.Response(200, json=GITHUB_REPO))
    result = await client.call_tool("get_repo_summary", {"url": REPO_URL})
    assert not result.is_error
    assert result.structured_content is not None
    assert result.structured_content["full_name"] == "jrb1020/TFG-MCP"
    assert result.structured_content["license_id"] == "MIT"
    assert result.structured_content["is_fork"] is False


@pytest.mark.anyio
async def test_repositorio_sin_licencia_ni_descripcion(
    client: Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = {**GITHUB_REPO, "license": None, "description": None}
    fake_github(monkeypatch, httpx2.Response(200, json=data))
    result = await client.call_tool("get_repo_summary", {"url": REPO_URL})
    assert result.structured_content is not None
    assert result.structured_content["license_id"] is None
    assert result.structured_content["description"] is None


@pytest.mark.anyio
async def test_url_invalida_es_un_error_que_ve_el_modelo(client: Client) -> None:
    result = await client.call_tool("get_repo_summary", {"url": "no es una url"})
    assert result.is_error
    assert "no es la URL de un repositorio" in text_of(result)


@pytest.mark.anyio
async def test_repositorio_inexistente_es_un_error_que_ve_el_modelo(
    client: Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_github(monkeypatch, httpx2.Response(404, json={"message": "Not Found"}))
    result = await client.call_tool("get_repo_summary", {"url": REPO_URL})
    assert result.is_error
    assert "no existe o es privado" in text_of(result)
