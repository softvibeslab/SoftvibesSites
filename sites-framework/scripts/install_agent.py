#!/usr/bin/env python3
"""Install an isolated agent bundle; preview by default, never overwrite."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import stat
import sys
from typing import Callable


ROOT = Path(__file__).resolve().parents[1]
AGENTS = ("hermes", "codex", "claude")
BUNDLE_NAME = "sites-framework"

LAUNCHER = """---
name: sites-framework
description: "Framework portable para investigación, diagnóstico, contenido, landing pages, CMS y entregas white label. Usar al iniciar o continuar un proyecto con evidencia, plantillas y verificación local."
---

# Sites Framework

La raíz de esta skill contiene una distribución autocontenida del framework.

1. Leer [instrucciones](AGENTS.md), [arquitectura](docs/ARCHITECTURE.md) y
   [operar-framework](skills/operar-framework/SKILL.md).
2. Ejecutar los comandos desde esta carpeta. Identificar el proyecto de destino
   explícitamente; no guardar datos de clientes dentro del bundle instalado.
3. Seleccionar las skills hijas indicadas por operar-framework y cargar solamente
   sus workflows, plantillas y conocimiento necesarios.
4. Distinguir código, recetas, demostraciones e integraciones externas pendientes.
5. Verificar el resultado y conservar límites y evidencia. Publicaciones,
   despliegues, cobros y contactos externos requieren autorización vigente.

El [README](README.md) documenta los comandos disponibles. La instalación aporta
procedimientos y código local; no configura cuentas, modelos ni servicios externos.
"""

LAUNCHER_UI = """interface:
  display_name: "Sites Framework"
  short_description: "Crear sitios, contenido y entregas verificables"
  default_prompt: "Usa $sites-framework para preparar mi proyecto con evidencia, una base adecuada y verificación."
"""


class InstallError(ValueError):
    """An unsafe or incompatible installation plan."""


@dataclass(frozen=True)
class InstallPlan:
    agent: str
    source: Path
    target: Path
    files: tuple[Path, ...]
    generated: tuple[tuple[str, str], ...]

    def summary(self, installed: bool = False) -> dict:
        return {
            "agent": self.agent,
            "mode": "installed" if installed else "dry-run",
            "target": str(self.target),
            "files_count": len(self.files) + len(self.generated),
            "entrypoint": "SOUL.md" if self.agent == "hermes" else "SKILL.md",
            "runtime_setup": "not_configured",
            "overwrites": False,
        }


def _absolute(path: Path) -> Path:
    return Path(os.path.abspath(path.expanduser()))


def _reject_symlink_chain(path: Path) -> None:
    """Inspect before resolving; a dangling symlink is also disallowed."""
    for component in (path, *path.parents):
        if component.is_symlink():
            raise InstallError(
                f"Ruta con enlace simbólico: {component}. Utiliza una ruta física explícita."
            )


def _default_files(root: Path) -> list[Path]:
    # Shared release allowlist: do not silently fall back to copying the tree.
    try:
        from framework import distribution_files
    except ImportError as exc:
        raise InstallError("Falta scripts/framework.py con distribution_files; bundle incompleto.") from exc
    return distribution_files(root=root)


def _validate_file(root: Path, path: Path) -> Path:
    path = _absolute(path)
    try:
        relative = path.relative_to(root)
    except ValueError as exc:
        raise InstallError(f"Archivo fuera de la distribución: {path}") from exc
    _reject_symlink_chain(path)
    try:
        metadata = path.stat(follow_symlinks=False)
    except OSError as exc:
        raise InstallError(f"No se puede leer el archivo permitido: {relative}") from exc
    if not stat.S_ISREG(metadata.st_mode):
        raise InstallError(f"La distribución contiene un archivo no regular: {relative}")
    return relative


def plan_install(
    agent: str,
    destination: Path,
    *,
    root: Path = ROOT,
    file_lister: Callable[[Path], list[Path]] | None = None,
) -> InstallPlan:
    if agent not in AGENTS:
        raise InstallError(f"Agente no admitido: {agent}")
    root = _absolute(root)
    destination = _absolute(destination)
    _reject_symlink_chain(root)
    _reject_symlink_chain(destination)
    if not root.is_dir():
        raise InstallError("La raíz de la distribución no existe.")
    if destination.exists() and not destination.is_dir():
        raise InstallError("El destino debe ser un directorio.")
    target = destination if agent == "hermes" else destination / BUNDLE_NAME
    _reject_symlink_chain(target)
    if target.exists():
        raise InstallError(f"El destino ya existe; no se sobrescribe: {target}")
    if target == root or root in target.parents or target in root.parents:
        raise InstallError("El destino y la fuente deben ser árboles independientes.")

    candidates = (file_lister or _default_files)(root)
    relative_files = tuple(sorted({_validate_file(root, Path(p)) for p in candidates}))
    required = {
        Path("README.md"), Path("AGENTS.md"), Path("VERSION"),
        Path("docs/ARCHITECTURE.md"), Path("skills/operar-framework/SKILL.md"),
        Path("scripts/framework.py"), Path("distribution.yaml"), Path("SOUL.md"),
    }
    missing = required - set(relative_files)
    if missing:
        raise InstallError("Distribución incompleta: " + ", ".join(map(str, sorted(missing))))
    generated = []
    if agent in ("codex", "claude"):
        generated.extend((("SKILL.md", LAUNCHER), ("agents/openai.yaml", LAUNCHER_UI)))
    record = {
        "bundle_format": 1,
        "agent": agent,
        "version": (root / "VERSION").read_text(encoding="utf-8").strip(),
        "runtime_setup": "not_configured",
    }
    generated.append(("INSTALLATION.json", json.dumps(record, ensure_ascii=False, indent=2) + "\n"))
    collisions = set(relative_files) & {Path(name) for name, _ in generated}
    if collisions:
        raise InstallError("Colisión con archivos del adaptador: " + ", ".join(map(str, collisions)))
    return InstallPlan(agent, root, target, relative_files, tuple(generated))


def _copy_exclusive(source: Path, target: Path) -> None:
    _reject_symlink_chain(source)
    _reject_symlink_chain(target.parent)
    target.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(source, flags)
    with os.fdopen(descriptor, "rb") as src:
        source_mode = os.fstat(src.fileno()).st_mode
        if not stat.S_ISREG(source_mode):
            raise InstallError(f"Archivo fuente no regular: {source.name}")
        with target.open("xb") as dst:
            while chunk := src.read(1024 * 1024):
                dst.write(chunk)
        target.chmod(0o755 if source_mode & 0o111 else 0o644)


def install_plan(plan: InstallPlan) -> None:
    """Claim a fresh destination exclusively; preserve partial output on failure."""
    _reject_symlink_chain(plan.target)
    if plan.target.exists():
        raise InstallError(f"El destino ya existe; no se sobrescribe: {plan.target}")
    # Re-check every source before the first write, even if a plan was prepared earlier.
    for relative in plan.files:
        _validate_file(plan.source, plan.source / relative)
    plan.target.parent.mkdir(parents=True, exist_ok=True)
    plan.target.mkdir(exist_ok=False)
    try:
        for relative in plan.files:
            _copy_exclusive(plan.source / relative, plan.target / relative)
        for name, content in plan.generated:
            target = plan.target / name
            _reject_symlink_chain(target.parent)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8") as stream:
                stream.write(content)
    except Exception as exc:
        raise InstallError(
            f"Instalación incompleta en {plan.target}; se conserva para inspección y no se sobrescribirá al reintentar: {exc}"
        ) from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", required=True, choices=AGENTS)
    parser.add_argument("--dest", required=True, type=Path, help="Destino explícito; no escribe sin --install.")
    parser.add_argument("--install", action="store_true", help="Crear el nuevo bundle/perfil; nunca sobrescribir.")
    args = parser.parse_args(argv)
    try:
        plan = plan_install(args.agent, args.dest)
        if args.install:
            install_plan(plan)
        print(json.dumps(plan.summary(args.install), ensure_ascii=False, indent=2))
    except (InstallError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
