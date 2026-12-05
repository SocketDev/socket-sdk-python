"""Regression checks for the preview workflow's event routing configuration."""

import re
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/pr-preview.yml"


def test_preview_is_triggered_only_by_pull_request_label_events():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    trigger = re.search(r"^on:\n(.*?)(?=^\S|\Z)", workflow, re.MULTILINE | re.DOTALL)

    assert trigger is not None
    assert trigger.group(1).split() == ["pull_request:", "types:", "[labeled]"]


def test_preview_context_requires_the_preview_label_and_a_same_repository_pr():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    condition = re.search(
        r"^  context:\n    if: >-\n((?: {6}[^\n]+\n)+)", workflow, re.MULTILINE
    )

    assert condition is not None
    assert " ".join(condition.group(1).split()) == (
        "github.event.label.name == 'publish-preview' && "
        "github.event.pull_request.head.repo.full_name == github.repository"
    )
