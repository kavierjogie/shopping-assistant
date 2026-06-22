import google.auth
from unittest.mock import MagicMock

# Patch google.auth to avoid DefaultCredentialsError during tests globally
google.auth.default = MagicMock(return_value=(None, "mock-project-id"))
