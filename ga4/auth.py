"""Google sign-in for BigQuery, without installing the Google Cloud SDK.

The first run opens the browser so the account owner signs in and approves
read access to BigQuery. The resulting user credentials are cached in
.secrets/ inside the repo (gitignored), never in the user profile on C.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRETS = ROOT / ".secrets"
SCOPES = ["https://www.googleapis.com/auth/bigquery"]


def credentials(interactive: bool = True):
    import pydata_google_auth
    from pydata_google_auth.cache import ReadWriteCredentialsCache

    SECRETS.mkdir(exist_ok=True)
    cache = ReadWriteCredentialsCache(dirname=str(SECRETS), filename="gcp_user_credentials.json")
    if not interactive:
        creds = cache.load()
        if creds is None:
            raise RuntimeError("Not signed in. Run: python -m ga4 login")
        return creds
    return pydata_google_auth.get_user_credentials(SCOPES, credentials_cache=cache, use_local_webserver=True)


def project_id() -> str | None:
    f = SECRETS / "project.txt"
    return f.read_text(encoding="utf-8").strip() if f.exists() else None


def save_project(pid: str) -> None:
    SECRETS.mkdir(exist_ok=True)
    (SECRETS / "project.txt").write_text(pid, encoding="utf-8")


def client(interactive: bool = False):
    from google.cloud import bigquery

    pid = project_id()
    if not pid:
        raise RuntimeError("No billing project chosen yet. Run: python -m ga4 login")
    return bigquery.Client(project=pid, credentials=credentials(interactive))


def login() -> list[str]:
    """Sign in (browser), then list the projects this account can run queries in."""
    from google.cloud import bigquery

    creds = credentials(interactive=True)
    probe = bigquery.Client(project="bigquery-public-data", credentials=creds)
    projects = [p.project_id for p in probe.list_projects()]
    if projects and not project_id():
        save_project(projects[0])
    return projects
