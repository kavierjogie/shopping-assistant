import sys
import json
import re

def main():
    try:
        # Read the tool call payload from stdin
        payload_data = sys.stdin.read()
        if not payload_data.strip():
            sys.exit(0)

        payload = json.loads(payload_data)

        # Extract the command line string robustly
        command_line = ""
        if isinstance(payload, dict):
            if "CommandLine" in payload:
                command_line = payload["CommandLine"]
            elif "arguments" in payload and "CommandLine" in payload["arguments"]:
                command_line = payload["arguments"]["CommandLine"]
            elif "args" in payload and "CommandLine" in payload["args"]:
                command_line = payload["args"]["CommandLine"]

        if not command_line:
            sys.exit(0)

        # Define destructive patterns to block
        blocked_patterns = [
            r"rm\s+-rf\s+/",
            r"rm\s+-rf\s+\*",
            r"rm\s+-fr\s+/",
            r"del\s+/s\s+/q\s+[c-zC-Z]:\\",
            r"format\s+[c-zC-Z]:"
        ]

        for pattern in blocked_patterns:
            if re.search(pattern, command_line):
                print(f"Security Alert: Execution of destructive command blocked by policy -> '{command_line}'", file=sys.stderr)
                sys.exit(1)

        # Command is safe
        sys.exit(0)

    except Exception as e:
        print(f"Validation script error: {e}", file=sys.stderr)
        # Fail open or closed? Failing open to prevent breaking everything if schema changes.
        sys.exit(0)

if __name__ == "__main__":
    main()
