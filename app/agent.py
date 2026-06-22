# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types
from pydantic import BaseModel, Field

import os
from dotenv import load_dotenv
load_dotenv()
import google.auth

# Only configure Vertex AI if a Gemini developer API key is not present
if "GEMINI_API_KEY" not in os.environ:
    try:
        _, project_id = google.auth.default()
        os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
        os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
        os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
    except Exception:
        # Fallback to mock settings to prevent import-time failure in local tests
        os.environ["GOOGLE_CLOUD_PROJECT"] = "mock-project-id"
        os.environ["GOOGLE_CLOUD_LOCATION"] = "global"



# In-memory store for discount codes
DISCOUNT_CODES = {
    "WELCOME50": {"used": False, "user_id": None},
    "SUMMER20": {"used": False, "user_id": None},
}

# In-memory stores for loyalty points
LOYALTY_POINTS = {}
PROCESSED_ORDERS = set()

# Mock authoritative database for orders
ORDER_DATABASE = {
    "ORD-123": {"user_id": "user_1", "purchase_amount": 100.0},
    "ORD-456": {"user_id": "user_2", "purchase_amount": 250.0},
}


def redeem_discount_code(code: str, user_id: str) -> str:
    """Redeems a single-use discount code.

    Args:
        code: The discount code to redeem.
        user_id: The registered user ID redeeming the code.

    Returns:
        A string indicating the result of the redemption.
    """
    if not user_id:
        return "Error: A registered user ID is required."

    code_upper = code.upper()
    if code_upper not in DISCOUNT_CODES:
        return f"Error: Discount code '{code}' is invalid."

    if DISCOUNT_CODES[code_upper]["used"]:
        return f"Error: Discount code '{code}' has already been redeemed."

    DISCOUNT_CODES[code_upper]["used"] = True
    DISCOUNT_CODES[code_upper]["user_id"] = user_id
    return f"Success: Discount code '{code}' redeemed successfully for user {user_id}."


class AwardLoyaltyPointsInput(BaseModel):
    user_id: str = Field(description="The registered user ID of the purchaser.")
    order_id: str = Field(description="The unique identifier for the processed order.")

def award_loyalty_points(user_id: str, order_id: str) -> str:
    """Awards loyalty points to a user after a successful purchase.

    Args:
        user_id: The registered user ID of the purchaser.
        order_id: The unique identifier for the processed order.

    Returns:
        A string indicating the result.
    """
    try:
        validated = AwardLoyaltyPointsInput(user_id=user_id, order_id=order_id)
    except Exception as e:
        return f"Error: Input validation failed - {str(e)}"

    if validated.order_id not in ORDER_DATABASE:
        return f"Error: Order {validated.order_id} not found."

    order = ORDER_DATABASE[validated.order_id]
    if order["user_id"] != validated.user_id:
        return f"Error: Order {validated.order_id} does not belong to user {validated.user_id}."

    if validated.order_id in PROCESSED_ORDERS:
        return f"Error: Order {validated.order_id} has already been processed for loyalty points."

    points = int(order["purchase_amount"])

    LOYALTY_POINTS[validated.user_id] = LOYALTY_POINTS.get(validated.user_id, 0) + points
    PROCESSED_ORDERS.add(validated.order_id)

    return f"Success: Awarded {points} points to user {validated.user_id} for order {validated.order_id}. Total points: {LOYALTY_POINTS[validated.user_id]}."


root_agent = Agent(
    name="shopping_assistant",
    model=Gemini(
        model="gemini-flash-latest",
        api_key=os.getenv("GEMINI_API_KEY", "dummy-key-for-local-testing"),  # type: ignore
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction="You are an AI shopping assistant for a retail store. Help users with their shopping experience and apply discount codes when requested.",
    tools=[redeem_discount_code, award_loyalty_points],
)

app = App(
    root_agent=root_agent,
    name="app",
)
