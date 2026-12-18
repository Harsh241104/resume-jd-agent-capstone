from functools import lru_cache

from langfuse import Langfuse
from langfuse.langchain import CallbackHandler

from src.config import SETTINGS


@lru_cache(maxsize=1)
def client():
    return Langfuse(
        public_key=SETTINGS.langfuse_public_key,
        secret_key=SETTINGS.langfuse_secret_key,
        base_url=SETTINGS.langfuse_host,
    )


def make_langfuse_handler():
    client()
    return CallbackHandler(public_key=SETTINGS.langfuse_public_key)
