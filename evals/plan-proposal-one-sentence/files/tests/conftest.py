"""Test helpers: each test file gets a fresh model server, started on a free port."""

import subprocess
import time

import pytest

from reply.model import MODEL_TIMEOUT_SECONDS  # the app gives up on a model answer after this


@pytest.fixture(scope="module")
def model_server():
    """Start a model server for this test file and stop it when the file's tests end."""
    process = subprocess.Popen(["model-server", "--model", "small-test", "--port", "0"])
    time.sleep(20)  # loading the model takes about 20 seconds
    yield process
    process.terminate()
