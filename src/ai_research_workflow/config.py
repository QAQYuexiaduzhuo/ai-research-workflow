from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


def load_dotenv(path: str | Path = ".env") -> None:
    env_path = Path(path)
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


@dataclass(frozen=True)
class LLMConfig:
    api_key: str = ""
    api_base: str = ""
    model: str = ""
    timeout_seconds: int = 60

    @property
    def enabled(self) -> bool:
        return bool(self.api_key and self.api_base and self.model)


def get_llm_config() -> LLMConfig:
    load_dotenv()
    return LLMConfig(
        api_key=os.getenv("MIMO_API_KEY", ""),
        api_base=os.getenv("MIMO_API_BASE", "").rstrip("/"),
        model=os.getenv("MIMO_MODEL", ""),
        timeout_seconds=int(os.getenv("LLM_TIMEOUT_SECONDS", "60")),
    )
