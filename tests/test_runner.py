from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from app.agent import root_agent
import pytest

def test_dummy():
    session_service = InMemorySessionService()
    session = session_service.create_session_sync(user_id="test_user", app_name="test")
    runner = Runner(agent=root_agent, session_service=session_service, app_name="test")
    message = types.Content(role="user", parts=[types.Part.from_text(text="Redeem the code WELCOME50.")])
    events = list(runner.run(new_message=message, user_id="test_user", session_id=session.id))
    for event in events:
        print(event)

if __name__ == "__main__":
    test_dummy()
