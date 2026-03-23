"""Databricks auth for the OpenAI SDK client (serving endpoints use a Databricks token)."""

from databricks.sdk.config import Config


def workspace_host_url(config: dict) -> str:
    """Workspace URL without a trailing slash."""
    return str(config["workspace_host"]).rstrip("/")


def openai_api_key(config: dict) -> str:
    """
    Token for OpenAI(..., api_key=...): use databricks_token from config if set,
    otherwise the Bearer token from the Databricks CLI profile (same as WorkspaceClient).
    """
    explicit = (config.get("databricks_token") or "").strip()
    if explicit:
        return explicit

    cfg = Config(
        host=workspace_host_url(config),
        profile=config.get("databricks_cli_profile"),
    )
    headers = cfg.authenticate()
    auth = (headers.get("Authorization") or "").strip()
    if auth[:7].upper() == "BEARER ":
        return auth[7:].strip()

    raise RuntimeError(
        "Could not get a Databricks token for the OpenAI client. "
        "Set databricks_token in config.yaml, or run: "
        f"databricks auth login --profile {config.get('databricks_cli_profile') or '<profile>'}"
    )


def openai_client_base_url(config: dict) -> str:
    """Base URL for the OpenAI SDK (Databricks appends /chat/completions, etc.)."""
    path = (config.get("openai_serving_base_path") or "/serving-endpoints").strip()
    if not path.startswith("/"):
        path = "/" + path
    return workspace_host_url(config) + path
