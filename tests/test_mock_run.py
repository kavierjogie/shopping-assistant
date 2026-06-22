import google.auth
from unittest.mock import MagicMock, AsyncMock

# Patch google.auth to avoid DefaultCredentialsError during tests
google.auth.default = MagicMock(return_value=(None, "mock-project-id"))

from app.agent import root_agent, DISCOUNT_CODES
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

def test_mock_run():
    # Set up mock
    mock_generate = AsyncMock()
    root_agent.model.api_client.aio.models.generate_content = mock_generate

    # Define sequential returns
    mock_generate.side_effect = [
        types.GenerateContentResponse(
            candidates=[
                types.Candidate(
                    content=types.Content(
                        role="model",
                        parts=[
                            types.Part(
                                function_call=types.FunctionCall(
                                    id="call-123",
                                    name="redeem_discount_code",
                                    args={"code": "WELCOME50", "user_id": "user_1"}
                                )
                            )
                        ]
                    )
                )
            ]
        ),
        types.GenerateContentResponse(
            candidates=[
                types.Candidate(
                    content=types.Content(
                        role="model",
                        parts=[
                            types.Part.from_text(
                                text="Successfully redeemed code WELCOME50 for user_1."
                            )
                        ]
                    )
                )
            ]
        )
    ]

    session_service = InMemorySessionService()
    session = session_service.create_session_sync(user_id="user_1", app_name="test")
    runner = Runner(agent=root_agent, session_service=session_service, app_name="test")
    message = types.Content(role="user", parts=[types.Part.from_text(text="Redeem the code WELCOME50.")])
    events = list(runner.run(new_message=message, user_id="user_1", session_id=session.id))

    print("\n--- Event Traces ---")
    for event in events:
        print(event)
    print("--------------------\n")

    assert DISCOUNT_CODES["WELCOME50"]["used"] is True
    assert DISCOUNT_CODES["WELCOME50"]["user_id"] == "user_1"
