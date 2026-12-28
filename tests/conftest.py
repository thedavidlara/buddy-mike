import os
import sys
import tempfile
from pathlib import Path

# Set up a temporary database for testing
os.environ["BUDDY_MIKE_DB"] = str(Path(tempfile.mkdtemp()) / "test.db")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

import main

@pytest.fixture
def client():
    """A fake client that sends requests to the app, starting with an empty inventory."""
    main.run_sql("DELETE FROM items")
    return TestClient(main.app)