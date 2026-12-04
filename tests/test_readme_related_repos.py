"""Related repos table (card 1348). Run: python -m pytest tests -q"""
import re
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ANYCMS_RUNBOOK = "https://github.com/AntonioBlago/anycms/blob/main/docs/AGENT_CONNECTOR_SETUP.md"


def related_repos_rows():
    """Table rows of the README section 'Related repos', up to the next heading."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Related repos", 1)[1].split("\n## ", 1)[0]
    return [line for line in section.splitlines() if line.startswith("| [")]


def test_1348_related_repos_table_links_anycms_runbook():
    """The table has exactly one anyCMS row, and it links the agent setup runbook."""
    rows = [r for r in related_repos_rows() if re.match(r"\| \[anyCMS\]\(", r)]
    assert len(rows) == 1
    assert f"[anyCMS]({ANYCMS_RUNBOOK})" in rows[0]
    assert rows[0].rstrip().endswith("|") and rows[0].count("|") == 3


def test_1348_anycms_runbook_link_returns_200():
    """The linked runbook answers HTTP 200. Skips only without network, a 404 fails."""
    request = urllib.request.Request(ANYCMS_RUNBOOK, headers={"User-Agent": "seo-starter-link-check"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            status = response.status
    except urllib.error.HTTPError as err:
        if err.code == 429:
            pytest.skip("GitHub rate limit")
        status = err.code
    except (urllib.error.URLError, TimeoutError) as err:
        pytest.skip(f"no network: {err}")
    assert status == 200
