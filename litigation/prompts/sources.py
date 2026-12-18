"""Source paths for MORNINGSTAR framework content."""

import os
from pathlib import Path


def repo_root() -> Path:
    """Repository root holding framework/ (core, checklists, templates) and courtroom/.

    Resolution order: ``MORNINGSTAR_ROOT`` env var; the source checkout this
    package lives in; the current directory. An installed wheel ships only the
    Python packages, so without a checkout or ``MORNINGSTAR_ROOT`` the framework
    documents cannot be found and the loader raises instead of silently
    building an incomplete prompt.
    """
    env = os.environ.get("MORNINGSTAR_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    checkout = Path(__file__).resolve().parent.parent.parent
    for candidate in (checkout, Path.cwd()):
        if (candidate / "framework" / "core" / "MFAF.md").is_file():
            return candidate
    raise FileNotFoundError(
        "MORNINGSTAR framework files not found (looked for framework/core/MFAF.md next to the "
        "package and in the current directory). Run from a repository checkout or "
        "set MORNINGSTAR_ROOT to it."
    )


def agents_path(name: str) -> Path:
    """Path to agent definition. Prefers agents/, fallback .cursor/agents/."""
    root = repo_root()
    p = root / "agents" / f"{name}.md"
    if not p.exists():
        p = root / ".cursor" / "agents" / f"{name}.md"
    return p


def core_path(name: str) -> Path:
    """Path to core document."""
    return repo_root() / "framework" / "core" / f"{name}.md"


def courtroom_path(name: str) -> Path:
    """Path to courtroom document."""
    return repo_root() / "courtroom" / f"{name}.md"


def checklist_path(name: str) -> Path:
    """Path to checklist."""
    return repo_root() / "framework" / "checklists" / f"{name}.md"


def template_path(name: str) -> Path:
    """Path to template."""
    return repo_root() / "framework" / "templates" / f"{name}.md"


def state_path() -> Path:
    """Path to session state."""
    return repo_root() / "state" / "current.md"


def litigation_prompts_dir() -> Path:
    """Path to litigation prompt fragments (runner instruction, user templates)."""
    return Path(__file__).resolve().parent


def litigation_prompt_path(name: str, subdir: str = "") -> Path:
    """Path to a named prompt file under litigation/prompts/ (optionally in a subdir)."""
    base = litigation_prompts_dir()
    if subdir:
        return base / subdir / f"{name}.md"
    return base / f"{name}.md"


# Canonical source map for litigation runner
SOURCES = {
    "agent": lambda: agents_path("morningstar"),
    "procedures": lambda: core_path("procedures"),
    "personalities": lambda: core_path("personalities"),
    "rules": lambda: courtroom_path("RULES"),
    "best_practices": lambda: courtroom_path("BEST_PRACTICES"),
    "spectators": lambda: courtroom_path("spectators"),
    "mfaf": lambda: core_path("MFAF"),
    "checklist_judge": lambda: checklist_path("judge-morningstar"),
    "checklist_scribe": lambda: checklist_path("courtroom-scribe"),
    "checklist_aegis": lambda: checklist_path("aegis-protocol"),
    "special_interest_template": lambda: template_path("special-interest-hearing"),
    "contempt_template": lambda: template_path("contempt-hearing"),
    "state": state_path,
}
