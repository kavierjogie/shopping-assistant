# 🛒 Shopping Assistant Agent

A secure, robust ReAct (Reasoning and Action) shopping assistant agent built using the **Google Agent Development Kit (ADK) 2.0**. This agent helps retail customers with their shopping experience, manages single-use discount codes, and awards loyalty points upon successful purchases, adhering to strict security boundaries and business logic guardrails.

---

## 🚀 Key Features

- **ReAct Agent Architecture:** Built on top of Gemini (`gemini-flash-latest`), using step-by-step reasoning to decide when to call tools.
- **Discount Code Management:** Handles single-use discount code validation and redemption.
- **Loyalty Program Integration:** Automatically attributes purchase amounts to user loyalty point accounts.
- **Security-First Paved Roads:** Employs Pydantic schema validation, strict access control, and replay attack prevention.

---

## 🛠️ Project Structure

```text
shopping-assistant/
├── .agents/                 # Local project agent context and hooks
│   ├── CONTEXT.md           # Secure coding guidelines and TDD planning gate
│   └── scripts/             # Hook script to validate tool calls
├── app/                     # Core agent application
│   ├── agent.py             # Agent initialization, configuration, and tools definition
│   └── agent_runtime_app.py # Entry point for local dev & production runtimes
├── tests/                   # Security-focused test suite
│   ├── unit/                # Unit tests verifying specific tool logic
│   ├── integration/         # Integration tests ensuring end-to-end flow
│   └── conftest.py          # Pytest fixtures and mocks config
├── pyproject.toml           # Package declarations and dependency groups
└── threat_model.md          # Threat model assessment using STRIDE methodology
```

---

## 🛡️ Security Guardrails & Tool Validation

This project enforces strict security boundaries to prevent unauthorized actions and logic bypasses.

### 1. Tool Input Validation
All agent tools utilize **Pydantic schemas** (e.g., `AwardLoyaltyPointsInput`) to validate inputs. This shields the core logic from parsing raw dictionaries, preventing injection or malformed payloads.

### 2. Discount Code Boundaries
- **Ownership Check:** Anonymous redemptions are blocked; a valid `user_id` is required.
- **Replay Protection:** Keeps track of used discount codes to prevent double-redemption (replay attacks).
- **Owner Preservation:** Attempts to re-redeem an already used code are rejected without changing the original redeemer's ID.
- **Robust Parsing:** Case-insensitive comparisons (e.g., `welcome50` vs `WELCOME50`).

### 3. Loyalty Point Boundaries
- **Order Existence Verification:** Verifies the `order_id` exists in the authoritative database.
- **Ownership Validation:** Prevents users from claiming orders belonging to other user IDs.
- **Idempotency (Double-Award Prevention):** Order IDs are tracked in a processed set, preventing double-awarding of loyalty points for the same purchase.

---

## 📦 Requirements

Before you begin, ensure you have:
- **Python:** Version `>=3.11` and `<3.14`
- **uv**: Fast Python package manager (used for all dependency management) - [Install uv](https://docs.astral.sh/uv/getting-started/installation/)
- **agents-cli**: Google Agents CLI tool - Install with:
  ```bash
  uv tool install google-agents-cli
  ```
- **Google Cloud SDK**: (Optional) For GCP production deployment - [Install GCloud](https://cloud.google.com/sdk/docs/install)

---

## 🏎️ Quick Start

### 1. Set Up the Environment
Create your environment variables (e.g., a `.env` file) and specify your API key:
```bash
GEMINI_API_KEY="your-gemini-developer-key"
```

### 2. Install Dependencies
Run the installation command to fetch all project requirements and tools:
```bash
agents-cli install
```

### 3. Run the Playground
Launch the local web server and interactive developer playground to chat with the agent and inspect tool invocation states in real-time:
```bash
agents-cli playground
```

---

## 🧪 Testing

We use `pytest` for unit and integration testing. The test suite verifies security boundaries and business logic under various edge cases.

To run the test suite:
```bash
uv run pytest
```

### Test Scope
- **Unit Tests (`tests/test_agent.py` & `tests/unit/test_loyalty_points.py`):** Focuses on discount code case-insensitivity, double-redemptions, ownership mismatches, and loyalty point award idempotency.
- **Integration Tests (`tests/integration/`):** Verifies the agent's connection with the underlying LLM using mocked sessions, and checks streaming content event pipelines.

---

## 🔧 CLI Commands Reference

| Command | Description |
| :--- | :--- |
| `agents-cli install` | Install dependencies using `uv` |
| `agents-cli playground` | Launch local browser-based development playground |
| `agents-cli lint` | Run project code quality checks (Ruff, Codespell, Ty) |
| `agents-cli eval` | Evaluate agent performance against defined datasets |
| `uv run pytest` | Run the complete unit and integration test suite |
| `agents-cli deploy` | Deploy agent to Google Cloud Agent Runtime |

---

> [!NOTE]
> This project follows strict secure-by-default paving roads. Raw shell executions are blocked, and pre-commit hooks ensure high quality and safety at every commit.
