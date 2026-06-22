# STRIDE Threat Model Assessment: `shopping-assistant`

## 1. System Boundaries Analysis
**Entry Points:**
- The primary entry point is the LLM chat interface provided by the ADK `App` orchestrator, which receives natural language prompts from users.
- The `redeem_discount_code(code, user_id)` tool is exposed to the LLM and processes user-supplied parameters.
- The `validate_tool_call.py` script intercepts `run_command` payloads via `hooks.json` (though `run_command` is not currently exposed to the agent directly).

**Data Storage Layers:**
- A simple, global in-memory dictionary (`DISCOUNT_CODES`) acts as the state store for discount codes and their redemption status.
- No persistent database or secure session store is currently configured.

---

## 2. STRIDE Evaluation

### Spoofing (Identity verification)
**Threat Level: HIGH**
- **Issue**: The `redeem_discount_code` tool accepts a `user_id` as a raw string parameter, relying entirely on the LLM to provide it. There is no cryptographic verification or session context checking to ensure the person making the request actually owns that `user_id`.
- **Impact**: A malicious user could prompt the agent to redeem a discount code using someone else's `user_id`, spoofing their identity.

### Tampering (Data manipulation)
**Threat Level: MEDIUM**
- **Issue**: The `DISCOUNT_CODES` store is a mutable global dictionary with no thread-safety mechanisms or external immutability guarantees. The LLM can be manipulated into changing the state (`used: True`) of valid codes.
- **Impact**: While the tool only allows modifying existing codes, an attacker can prematurely consume codes, effectively tampering with the system's intended promotional state.

### Repudiation (Audit logging)
**Threat Level: HIGH**
- **Issue**: There is absolutely no secure, persistent audit logging. When `redeem_discount_code` succeeds or fails, it only returns a string to the LLM.
- **Impact**: If a user falsely claims they never redeemed a code or that someone else stole it, the system administrators have no logs to prove otherwise. The in-memory state is also destroyed when the application restarts.

### Information Disclosure (Data leakage)
**Threat Level: CRITICAL**
- **Issue**: The Gemini API key (`AIzaSyD-mock-key-value-12345`) is hardcoded directly into `app/agent.py`.
- **Impact**: Anyone with read access to the source code can steal the API key. (Note: We have implemented a Semgrep pre-commit hook to catch this class of vulnerability). Furthermore, if the agent were given a generic Python execution tool in the future, a prompt injection could trivially dump the in-memory `DISCOUNT_CODES` dictionary.

### Denial of Service (Resource exhaustion)
**Threat Level: MEDIUM**
- **Issue**: There are no rate-limiting or throttling mechanisms configured on the incoming LLM queries or tool invocations.
- **Impact**: An attacker could flood the chat interface with requests to redeem codes, rapidly depleting the Google GenAI API quota and causing a denial of service for legitimate users.

### Elevation of Privilege (Access control bypass)
**Threat Level: HIGH**
- **Issue**: The `redeem_discount_code` tool is globally available to the `shopping_assistant` agent. There is no authenticated authorization check (e.g., checking an OAuth token) before the tool executes its logic.
- **Impact**: Any unauthenticated user interacting with the public-facing chat interface can trigger the discount redemption logic, effectively bypassing standard e-commerce access controls.

---

## 3. Recommended Mitigations
1. **Remove Hardcoded Secrets**: Immediately migrate the Gemini API key to environment variables or a Secrets Manager.
2. **Contextual Tool Authorization**: Refactor the tool to pull the `user_id` from a verified session context rather than accepting it as an arbitrary LLM parameter.
3. **Audit Logging**: Implement standard structured logging (e.g., JSON logs) for all tool executions.
4. **Rate Limiting**: Apply API gateway-level rate limits to the chat endpoint.
