"""Keep every test's saved workspace separate from the user's local research."""
import pytest
from src.data import workspace

@pytest.fixture(autouse=True)
def isolated_workspace(tmp_path,monkeypatch):
    monkeypatch.setattr(workspace,'WORKSPACE_DB',tmp_path/'workspace.db')
