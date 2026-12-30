"""Option A deploy-config consistency (landing prep, 2026-12-30).

Guards the contract in docs/DEPLOY_OPTION_A.md:
- every env var the code reads is inventoried in the checklist
  and in .env.example (a new var fails here until documented);
- render.yaml / vercel.json parse, keep production safety settings,
  and never contain secret values;
- Vercel does not rewrite /api to the old serverless Flask path
  (Option A API lives on Render via VITE_API_URL);
- GitHub deploy workflow is manual-only (no push auto-deploy).
"""
import json
import pathlib
import re

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]

# Read in code but intentionally not operator-set env vars:
# process/platform internals and Windows-only passthrough names.
ALLOWLIST = {"PATH", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE"}

ENV_PATTERNS = [
    re.compile(r"""(?:os\.environ\.get|os\.getenv|environ\.get|env\.get|
                    _env_bool|_env_int|resolve_secret)
                   \(\s*['"]([A-Z][A-Z0-9_]+)['"]""", re.X),
    re.compile(r"import\.meta\.env\.([A-Z][A-Z0-9_]+)"),
]


def _code_env_vars():
    found = set()
    roots = [REPO / "backend", REPO / "frontend" / "src"]
    for root in roots:
        for path in root.rglob("*"):
            if path.suffix not in (".py", ".js", ".jsx"):
                continue
            if "tests" in path.parts or "__pycache__" in path.parts:
                continue
            text = path.read_text(errors="ignore")
            for pattern in ENV_PATTERNS:
                found.update(pattern.findall(text))
    return found - ALLOWLIST


def test_every_code_env_var_is_documented():
    checklist = (REPO / "docs" / "DEPLOY_OPTION_A.md").read_text()
    example = (REPO / ".env.example").read_text()
    missing_doc = sorted(v for v in _code_env_vars() if v not in checklist)
    # AWS credential chain vars are documented in both files too.
    missing_example = sorted(
        v for v in _code_env_vars() if v not in example)
    assert not missing_doc, f"env vars missing from checklist: {missing_doc}"
    assert not missing_example, \
        f"env vars missing from .env.example: {missing_example}"


def test_render_blueprint_safety():
    """Free-tier demo blueprint (live 2026-12-30): no paid database,
    SQLite on ephemeral /tmp, migrate+seed in startCommand. Paid pilot
    config is documented in docs/DEPLOY_OPTION_A.md."""
    yaml = pytest.importorskip("yaml")
    doc = yaml.safe_load((REPO / "render.yaml").read_text())
    assert "databases" not in doc  # free tier: no paid Postgres
    svc = doc["services"][0]
    assert svc["plan"] == "free"
    assert svc["branch"] == "main"
    assert svc["healthCheckPath"] == "/api/health"
    assert "alembic" in svc["startCommand"]
    assert "seed_lasak.py" in svc["startCommand"]
    assert "--demo" not in svc["startCommand"]
    env = {e["key"]: e for e in svc["envVars"]}
    assert env["FLASK_ENV"]["value"] == "production"
    assert env["DB_AUTO_CREATE"]["value"] == "false"
    assert env["CODE_EXECUTION_ENABLED"]["value"] == "false"
    assert env["DATABASE_URL"]["value"].startswith("sqlite:////tmp/")
    assert "lasak-edu.vercel.app" in env["CORS_ORIGINS"]["value"]
    for secret in ("SECRET_KEY", "JWT_SECRET_KEY"):
        assert env[secret].get("generateValue") is True
    # No literal secret values anywhere in the blueprint (the SQLite
    # demo DATABASE_URL above is a local file path, not a credential).
    for key, entry in env.items():
        if key == "DATABASE_URL":
            continue
        if any(s in key for s in ("SECRET", "PASSWORD", "API_KEY",
                                  "REDIS_URL")):
            assert "value" not in entry, f"{key} has a literal value"


@pytest.mark.parametrize("rel", ["vercel.json", "frontend/vercel.json"])
def test_vercel_frontend_only(rel):
    doc = json.loads((REPO / rel).read_text())
    rewrites = doc.get("rewrites", [])
    assert rewrites == [{"source": "/(.*)",
                         "destination": "/index.html"}]
    assert not any("api/index" in r["destination"] for r in rewrites)
    header_keys = {h["key"] for group in doc.get("headers", [])
                   for h in group["headers"]}
    assert "X-Content-Type-Options" in header_keys
    assert "Cache-Control" in header_keys


def test_deploy_workflow_is_manual_only():
    text = (REPO / ".github" / "workflows" / "deploy.yml").read_text()
    assert "workflow_dispatch" in text
    assert "push:" not in text
    assert "inputs.confirm == 'DEPLOY'" in text


def test_staging_smoke_refuses_production_by_default():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "staging_smoke", REPO / "backend" / "scripts" / "staging_smoke.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Non-local host without explicit confirmation: exit 2, no requests.
    assert module.main({"BASE_URL": "https://example.com"}) == 2
