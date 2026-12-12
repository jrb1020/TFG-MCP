"""Cliente mínimo de la API REST de GitHub.

Interpreta la URL de un repositorio, consulta la API y traduce los errores de GitHub
a excepciones propias. No depende de MCP, para poder probarlo y reutilizarlo por separado.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from types import TracebackType
from typing import Any

import httpx2

GITHUB_API_URL = "https://api.github.com"
# Versión fijada: sin cabecera, GitHub usaría la 2022-11-28 por defecto.
GITHUB_API_VERSION = "2026-03-10"
TIMEOUT_SECONDS = 10.0

# Acepta https://github.com/owner/repo con ".git", barra final o ruta extra (/tree/main…).
# El nombre del repositorio es perezoso (+?) para no incluir ".git".
_REPO_URL = re.compile(
    r"^https?://(?:www\.)?github\.com/"
    r"(?P<owner>[A-Za-z0-9-]+)/"
    r"(?P<name>[A-Za-z0-9._-]+?)"
    r"(?:\.git)?"
    r"(?:[/?#].*)?$"
)


class InvalidRepoUrlError(ValueError):
    """La cadena recibida no es la URL de un repositorio de GitHub."""


class GitHubError(Exception):
    """Error al consultar GitHub. El mensaje se puede mostrar tal cual al usuario."""


class RepoNotFoundError(GitHubError):
    """El repositorio no existe o es privado: GitHub responde 404 en ambos casos."""


class RateLimitError(GitHubError):
    """Se ha agotado la cuota de la API de GitHub."""

    def __init__(self, message: str, reset_at: datetime | None) -> None:
        super().__init__(message)
        self.reset_at = reset_at


@dataclass(frozen=True)
class RepoRef:
    """Repositorio de GitHub identificado por propietario y nombre."""

    owner: str
    name: str

    @property
    def full_name(self) -> str:
        return f"{self.owner}/{self.name}"


def parse_repo_url(url: str) -> RepoRef:
    """Extrae propietario y nombre de una URL de GitHub.

    Raises:
        InvalidRepoUrlError: si la URL no es de un repositorio de GitHub.
    """
    match = _REPO_URL.match(url.strip())
    if match is None:
        raise InvalidRepoUrlError(
            f"«{url}» no es la URL de un repositorio de GitHub. "
            "Formato esperado: https://github.com/propietario/repositorio"
        )
    return RepoRef(owner=match["owner"], name=match["name"])


class GitHubClient:
    """Cliente asíncrono de la API REST de GitHub. Se usa con ``async with``."""

    def __init__(
        self,
        token: str | None = None,
        *,
        transport: httpx2.AsyncBaseTransport | None = None,
    ) -> None:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": GITHUB_API_VERSION,
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"
        # transport solo se usa en los tests, para simular GitHub sin red.
        self._http = httpx2.AsyncClient(
            base_url=GITHUB_API_URL,
            headers=headers,
            timeout=TIMEOUT_SECONDS,
            transport=transport,
        )

    @classmethod
    def from_env(cls) -> GitHubClient:
        """Crea el cliente con el token de ``GITHUB_TOKEN``, si está definido."""
        return cls(token=os.environ.get("GITHUB_TOKEN") or None)

    async def __aenter__(self) -> GitHubClient:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self._http.aclose()

    async def get_repo(self, repo: RepoRef) -> dict[str, Any]:
        """Datos del repositorio tal como los devuelve ``GET /repos/{owner}/{repo}``.

        Raises:
            RepoNotFoundError, RateLimitError, GitHubError.
        """
        response = await self._get(f"/repos/{repo.owner}/{repo.name}")
        data: dict[str, Any] = response.json()
        return data

    async def _get(self, path: str) -> httpx2.Response:
        try:
            response = await self._http.get(path)
        except httpx2.TimeoutException as exc:
            raise GitHubError(
                f"GitHub no ha respondido en {TIMEOUT_SECONDS:.0f} segundos."
            ) from exc
        except httpx2.RequestError as exc:
            raise GitHubError(f"No se ha podido conectar con GitHub: {exc}") from exc
        _raise_for_error(response)
        return response


def _raise_for_error(response: httpx2.Response) -> None:
    """Lanza la excepción que corresponda si la respuesta de GitHub es un error."""
    if response.is_success:
        return

    status = response.status_code
    headers = response.headers

    if status == 404:
        raise RepoNotFoundError(
            "El repositorio no existe o es privado (GitHub no distingue ambos casos)."
        )

    if status in (403, 429):
        if headers.get("x-ratelimit-remaining") == "0":
            reset_at = _parse_epoch(headers.get("x-ratelimit-reset"))
            when = f" Se renueva a las {reset_at:%H:%M} UTC." if reset_at else ""
            raise RateLimitError(
                f"Se ha agotado la cuota de la API de GitHub.{when} "
                "Con un token (GITHUB_TOKEN) la cuota es mucho mayor.",
                reset_at=reset_at,
            )
        if "retry-after" in headers:
            raise RateLimitError(
                "GitHub ha limitado temporalmente las peticiones. "
                f"Hay que esperar {headers['retry-after']} segundos.",
                reset_at=None,
            )

    raise GitHubError(f"GitHub ha respondido con el código {status}: {_github_message(response)}")


def _parse_epoch(value: str | None) -> datetime | None:
    """Convierte segundos Unix (texto) a ``datetime`` en UTC; ``None`` si no es válido."""
    if value is None or not value.isdigit():
        return None
    return datetime.fromtimestamp(int(value), tz=UTC)


def _github_message(response: httpx2.Response) -> str:
    """Campo ``message`` del cuerpo de error de GitHub, o la frase de estado HTTP."""
    try:
        body = response.json()
    except ValueError:
        return response.reason_phrase
    message = body.get("message") if isinstance(body, dict) else None
    return message if isinstance(message, str) else response.reason_phrase
