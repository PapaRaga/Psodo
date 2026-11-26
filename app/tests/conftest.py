# app/tests/conftest.py
import pytest
import warnings

# Suppress specific warnings
@pytest.fixture(autouse=True)
def suppress_warnings():
    warnings.filterwarnings("ignore", category=ImportWarning)
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    yield
