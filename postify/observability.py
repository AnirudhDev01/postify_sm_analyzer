import os
from typing import List, Any
from langfuse.langchain import CallbackHandler
from postify.config import settings

def get_langfuse_callbacks(trace_name: str = "postify-analyze") -> List[Any]:
    if not (settings.LANGFUSE_PUBLIC_KEY and settings.LANGFUSE_SECRET_KEY):
        return []

    os.environ["LANGFUSE_PUBLIC_KEY"] = settings.LANGFUSE_PUBLIC_KEY
    os.environ["LANGFUSE_SECRET_KEY"] = settings.LANGFUSE_SECRET_KEY
    os.environ["LANGFUSE_HOST"] = settings.LANGFUSE_HOST

    return [CallbackHandler()]