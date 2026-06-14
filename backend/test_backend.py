"""Tests for enterprise RAG components."""
import pytest
from backend.rbac import rbac
from backend.router import router

def test_rbac_admin():
    assert rbac.has_access("admin", {"department": "legal"}) is True

def test_rbac_finance():
    assert rbac.has_access("alice", {"department": "finance"}) is True
    assert rbac.has_access("alice", {"department": "engineering"}) is False

def test_router_csv():
    assert router.route("What is Q2 revenue?") == "csv"
    assert router.route("show employee list") == "csv"

def test_router_pdf():
    assert router.route("Summarize compliance policy") == "pdf"

def test_router_json():
    assert router.route("Who modified database settings?") == "json"

def test_router_all():
    assert router.route("How are you?") == "all"