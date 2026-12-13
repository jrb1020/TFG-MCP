"""Servidor MCP del TFG: expone a un LLM tools para consultar repositorios de GitHub."""

from datetime import datetime
from typing import Annotated, Any, Self

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

from tfg_mcp.github import GitHubClient, GitHubError, InvalidRepoUrlError, parse_repo_url

mcp = MCPServer("tfg-mcp")


class RepoSummary(BaseModel):
    """Datos básicos de un repositorio, tal como los devuelve la tool."""

    full_name: str = Field(description="Propietario y nombre, en formato owner/repo.")
    url: str = Field(description="URL del repositorio en GitHub.")
    description: str | None = Field(description="Descripción del repositorio, si tiene.")
    created_at: datetime = Field(description="Fecha de creación del repositorio (UTC).")
    pushed_at: datetime | None = Field(description="Fecha del último push (UTC).")
    language: str | None = Field(description="Lenguaje principal según GitHub.")
    size_kb: int = Field(description="Tamaño del repositorio en KB, según GitHub.")
    license_id: str | None = Field(description="Identificador SPDX de la licencia, si tiene.")
    topics: list[str] = Field(description="Temas (topics) del repositorio.")
    is_fork: bool = Field(description="Si el repositorio es un fork de otro.")

    @classmethod
    def from_github(cls, data: dict[str, Any]) -> Self:
        """Construye el resumen a partir de la respuesta de ``GET /repos/{owner}/{repo}``."""
        license_info = data.get("license") or {}
        return cls(
            full_name=data["full_name"],
            url=data["html_url"],
            description=data.get("description"),
            created_at=data["created_at"],
            pushed_at=data.get("pushed_at"),
            language=data.get("language"),
            size_kb=data["size"],
            license_id=license_info.get("spdx_id"),
            topics=data.get("topics", []),
            is_fork=data["fork"],
        )


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=True))
async def get_repo_summary(
    url: Annotated[
        str, Field(description="URL del repositorio, p. ej. https://github.com/owner/repo")
    ],
) -> RepoSummary:
    """Devuelve los datos básicos de un repositorio de GitHub a partir de su URL."""
    try:
        repo = parse_repo_url(url)
        async with GitHubClient.from_env() as github:
            data = await github.get_repo(repo)
    except (InvalidRepoUrlError, GitHubError) as exc:
        raise ToolError(str(exc)) from exc
    return RepoSummary.from_github(data)


def main() -> None:
    """Arranca el servidor por stdio. Lo ejecuta el comando ``tfg-mcp``."""
    mcp.run()
