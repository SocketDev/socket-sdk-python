from unittest.mock import MagicMock

from socketdev.repos import Repos


def _repos(status_code=200, body=None):
    api = MagicMock()
    api.do_request.return_value = MagicMock(
        status_code=status_code, json=lambda: body or {}
    )
    return Repos(api), api


def test_repo_without_workspace_sends_no_query():
    repos, api = _repos()
    repos.repo("acme", "my-repo")
    api.do_request.assert_called_once_with(path="orgs/acme/repos/my-repo")


def test_repo_with_workspace_sends_encoded_query():
    repos, api = _repos()
    repos.repo("acme", "my-repo", workspace="my workspace")
    api.do_request.assert_called_once_with(
        path="orgs/acme/repos/my-repo?workspace=my%20workspace"
    )


def test_post_forwards_workspace_in_payload():
    repos, api = _repos(201, {"id": "1"})
    repos.post("acme", name="my-repo", workspace="my-workspace")
    assert '"workspace": "my-workspace"' in api.do_request.call_args.kwargs["payload"]
