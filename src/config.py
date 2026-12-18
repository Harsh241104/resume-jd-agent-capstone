import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen3:4b")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    langfuse_public_key: str = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    langfuse_secret_key: str = os.getenv("LANGFUSE_SECRET_KEY", "")
    langfuse_host: str = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
    langfuse_session_id: str = os.getenv("LANGFUSE_SESSION_ID", "resume-jd-agent")
    num_ctx: int = 8192
    recursion_limit: int = 6
    output_dir: Path = Path("output")


SETTINGS = Settings()


# Optional official filesystem MCP server. Use this if resume/JD files need to
# be read outside the application directory.
FILESYSTEM_MCP_CONFIG = {
    "filesystem": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "data"],
    }
}
