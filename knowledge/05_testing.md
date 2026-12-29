# Pytest and CI

## Automated tests
Pytest fixtures provide fixed payloads and temporary SQLite databases. Parametrize malformed JSON, invalid fields, unsupported topics, duplicate records and alarm thresholds. Flask test_client exercises routes without a running server. Run python -m pytest -q before building the Docker image.
Source https://docs.pytest.org/en/stable/how-to/fixtures.html

## Agent workflow
Retrieve relevant documentation before asking Aider to edit code with an Ollama model. Run tests after changes and review diffs before manually committing and pushing. Jenkins builds and deploys only after tests pass.
Source https://aider.chat/docs/scripting.html
