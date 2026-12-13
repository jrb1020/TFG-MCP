"""Tests del cliente de GitHub, sin red: las respuestas se simulan con MockTransport."""

from collections.abc import Callable
from datetime import UTC, datetime

import httpx2
import pytest

from tfg_mcp.github import (
    GITHUB_API_VERSION,
    GitHubClient,
    GitHubError,
    InvalidRepoUrlError,
    RateLimitError,
    RepoNotFoundError,
    RepoRef,
    parse_repo_url,
)

REPO = RepoRef(owner="jrb1020", name="TFG-MCP")

Handler = Callable[[httpx2.Request], httpx2.Response]


def client_with(handler: Handler, token: str | None = None) -> GitHubClient:
    """Cliente de GitHub cuyas peticiones responde ``handler`` en lugar de la red."""
    return GitHubClient(token, transport=httpx2.MockTransport(handler))


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/jrb1020/TFG-MCP",
        "https://github.com/jrb1020/TFG-MCP.git",
        "https://github.com/jrb1020/TFG-MCP/",
        "https://www.github.com/jrb1020/TFG-MCP/tree/main",
        "  https://github.com/jrb1020/TFG-MCP?tab=readme  ",
    ],
)
def test_parse_repo_url_acepta_variantes(url: str) -> None:
    assert parse_repo_url(url) == REPO


def test_parse_repo_url_conserva_los_puntos_del_nombre() -> None:
    assert parse_repo_url("https://github.com/a/repo.github.io") == RepoRef("a", "repo.github.io")


@pytest.mark.parametrize(
    "url",
    [
        "github.com/jrb1020/TFG-MCP",
        "https://github.com/jrb1020",
        "https://gitlab.com/jrb1020/TFG-MCP",
        "https://evil.com/?x=https://github.com/jrb1020/TFG-MCP",
    ],
)
def test_parse_repo_url_rechaza_lo_que_no_es_un_repo(url: str) -> None:
    with pytest.raises(InvalidRepoUrlError):
        parse_repo_url(url)


@pytest.mark.anyio
async def test_get_repo_envia_las_cabeceras_y_devuelve_los_datos() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        assert request.url.path == "/repos/jrb1020/TFG-MCP"
        assert request.headers["X-GitHub-Api-Version"] == GITHUB_API_VERSION
        assert request.headers["Authorization"] == "Bearer secreto"
        return httpx2.Response(200, json={"full_name": "jrb1020/TFG-MCP"})

    async with client_with(handler, token="secreto") as github:
        assert await github.get_repo(REPO) == {"full_name": "jrb1020/TFG-MCP"}


@pytest.mark.anyio
async def test_sin_token_no_envia_authorization() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        assert "Authorization" not in request.headers
        return httpx2.Response(200, json={})

    async with client_with(handler) as github:
        await github.get_repo(REPO)


@pytest.mark.anyio
async def test_404_es_repositorio_no_encontrado() -> None:
    response = httpx2.Response(404, json={"message": "Not Found"})
    async with client_with(lambda _: response) as github:
        with pytest.raises(RepoNotFoundError):
            await github.get_repo(REPO)


@pytest.mark.anyio
async def test_cuota_agotada_indica_cuando_se_renueva() -> None:
    headers = {"x-ratelimit-remaining": "0", "x-ratelimit-reset": "1796745600"}
    response = httpx2.Response(403, headers=headers)
    async with client_with(lambda _: response) as github:
        with pytest.raises(RateLimitError) as info:
            await github.get_repo(REPO)
    assert info.value.reset_at == datetime.fromtimestamp(1796745600, tz=UTC)


@pytest.mark.anyio
async def test_limite_secundario_indica_cuanto_esperar() -> None:
    response = httpx2.Response(429, headers={"retry-after": "60"})
    async with client_with(lambda _: response) as github:
        with pytest.raises(RateLimitError, match="60 segundos"):
            await github.get_repo(REPO)


@pytest.mark.anyio
async def test_403_sin_cabeceras_de_cuota_no_se_trata_como_cuota() -> None:
    response = httpx2.Response(403, json={"message": "Resource not accessible"})
    async with client_with(lambda _: response) as github:
        with pytest.raises(GitHubError, match="Resource not accessible") as info:
            await github.get_repo(REPO)
    assert not isinstance(info.value, RateLimitError)


@pytest.mark.anyio
async def test_error_sin_json_usa_la_frase_de_estado_http() -> None:
    response = httpx2.Response(502, text="<html>error</html>")
    async with client_with(lambda _: response) as github:
        with pytest.raises(GitHubError, match="Bad Gateway"):
            await github.get_repo(REPO)


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("error", "mensaje"),
    [
        (httpx2.ReadTimeout("timeout"), "no ha respondido"),
        (httpx2.ConnectError("sin red"), "No se ha podido conectar"),
    ],
)
async def test_errores_de_red_se_traducen_a_github_error(
    error: httpx2.RequestError, mensaje: str
) -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        raise error

    async with client_with(handler) as github:
        with pytest.raises(GitHubError, match=mensaje):
            await github.get_repo(REPO)
