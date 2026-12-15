import pytest
from taskflow.services import execute_task

def test_uppercase_task():
    assert execute_task("uppercase", "hello taskflow") == "HELLO TASKFLOW"

def test_count_task():
    assert execute_task("count", "hello from taskflow") == {"characters": 19, "words": 3}

def test_unsupported_task():
    with pytest.raises(ValueError):
        execute_task("invalid", "hello")
