import pytest
import google.auth
from unittest.mock import MagicMock

# Patch google.auth to avoid DefaultCredentialsError during tests
google.auth.default = MagicMock(return_value=(None, "mock-project-id"))

from app.agent import award_loyalty_points, LOYALTY_POINTS, PROCESSED_ORDERS, ORDER_DATABASE

@pytest.fixture(autouse=True)
def reset_state():
    """Reset the in-memory state before each test."""
    LOYALTY_POINTS.clear()
    PROCESSED_ORDERS.clear()

def test_valid_award():
    """Test awarding points for a valid order."""
    result = award_loyalty_points("user_1", "ORD-123")
    assert "Success" in result
    assert LOYALTY_POINTS["user_1"] == 100
    assert "ORD-123" in PROCESSED_ORDERS

def test_invalid_order_id():
    """Test attempting to claim an order that doesn't exist."""
    result = award_loyalty_points("user_1", "FAKE-123")
    assert "Error: Order FAKE-123 not found" in result
    assert "user_1" not in LOYALTY_POINTS

def test_user_id_mismatch():
    """Test spoofing: claiming an order that belongs to another user."""
    result = award_loyalty_points("attacker_user", "ORD-123")
    assert "Error: Order ORD-123 does not belong to user attacker_user" in result
    assert "attacker_user" not in LOYALTY_POINTS
    assert "ORD-123" not in PROCESSED_ORDERS

def test_replay_attack():
    """Test idempotency: claiming the same order twice."""
    result1 = award_loyalty_points("user_1", "ORD-123")
    assert "Success" in result1

    result2 = award_loyalty_points("user_1", "ORD-123")
    assert "Error: Order ORD-123 has already been processed" in result2

    assert LOYALTY_POINTS["user_1"] == 100
