import pytest
import google.auth
from unittest.mock import MagicMock

# Patch google.auth to avoid DefaultCredentialsError during tests
google.auth.default = MagicMock(return_value=(None, "mock-project-id"))

from app.agent import redeem_discount_code, DISCOUNT_CODES

@pytest.fixture(autouse=True)
def reset_state():
    """Reset the in-memory state of DISCOUNT_CODES before each test."""
    # Reset to the default state as defined in app/agent.py
    DISCOUNT_CODES.clear()
    DISCOUNT_CODES.update({
        "WELCOME50": {"used": False, "user_id": None},
        "SUMMER20": {"used": False, "user_id": None},
    })

def test_redeem_discount_missing_user_id():
    """Security Boundary: user_id must be provided to prevent anonymous redemptions."""
    result = redeem_discount_code("WELCOME50", "")
    assert "Error: A registered user ID is required" in result
    assert not DISCOUNT_CODES["WELCOME50"]["used"]
    assert DISCOUNT_CODES["WELCOME50"]["user_id"] is None

def test_redeem_discount_invalid_code():
    """Business Logic Guardrail: Only valid, known codes can be redeemed."""
    result = redeem_discount_code("FAKECODE", "user_1")
    assert "Error: Discount code 'FAKECODE' is invalid" in result

def test_redeem_discount_success():
    """Business Logic Guardrail: Valid unused code is redeemed successfully and state is updated."""
    result = redeem_discount_code("WELCOME50", "user_1")
    assert "Success: Discount code 'WELCOME50' redeemed successfully" in result
    assert DISCOUNT_CODES["WELCOME50"]["used"] is True
    assert DISCOUNT_CODES["WELCOME50"]["user_id"] == "user_1"

def test_redeem_discount_already_used():
    """Security Boundary/Business Logic: Prevents double-dipping or replay attacks on a discount code."""
    # First redemption succeeds
    redeem_discount_code("WELCOME50", "user_1")

    # Second redemption attempt (same user)
    result = redeem_discount_code("WELCOME50", "user_1")
    assert "Error: Discount code 'WELCOME50' has already been redeemed" in result

    # Second redemption attempt (different user) - Spoofing / Race condition simulation
    result2 = redeem_discount_code("WELCOME50", "user_2")
    assert "Error: Discount code 'WELCOME50' has already been redeemed" in result2

    # Verify the original owner's ID is intact and not overwritten
    assert DISCOUNT_CODES["WELCOME50"]["user_id"] == "user_1"

def test_redeem_discount_case_insensitivity():
    """Business Logic Guardrail: Discount codes should be handled case-insensitively."""
    result = redeem_discount_code("welcome50", "user_1")
    assert "Success" in result
    assert DISCOUNT_CODES["WELCOME50"]["used"] is True
