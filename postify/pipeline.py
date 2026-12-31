import time
from typing import Dict, Any
from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate
from langchain_core.messages import SystemMessage
from langchain_core.runnables import RunnableLambda, RunnableParallel

from postify.config import settings
from postify.cache import cache
from postify.guardrails import check_input_guardrails, enforce_output_guardrails
from postify.observability import get_langfuse_callbacks

def build_chain():
    llm = init_chat_model(model=settings.MODEL_NAME)
    parser = StrOutputParser()
    clean = RunnableLambda(lambda x: x.strip())

    tone_template = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are a social media post tone analyzer. "
            "Analyze the tone of the post using only provided text. "
            "Classify the tone as one of: Positive, Negative, Neutral, Urgent. "
            "Respond with only the label."
        )),
        HumanMessagePromptTemplate.from_template("Post: {post_content}"),
    ])

    intent_template = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are a social media post intent classifier. "
            "You detect the intent of the social media posts. "
            "Analyze the intent of post only using the provided text. "
            "Classify the intent as one of: Promotion, Information, Emotional, Engagement, Complaint. "
            "Respond only with the label."
        )),
        HumanMessagePromptTemplate.from_template("Post: {post_content}"),
    ])

    communication_template = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are a strict social media post communication style analyzer. "
            "You detect the communication style of post. "
            "Analyze the communication style of post only using given text. "
            "Classify the communication style as one of: Announcement, Promotion, Direct, Information. "
            "Respond only with the label."
        )),
        HumanMessagePromptTemplate.from_template("Post: {post_content}"),
    ])

    summary_template = ChatPromptTemplate.from_messages([
        SystemMessage(content=(
            "You are a social media content summarizer. "
            "Write a brief, factual 1-2 sentence summary using only the provided text. "
            "Do not add outside assumptions. "
            "Respond with only the summary."
        )),
        HumanMessagePromptTemplate.from_template("Post: {post_content}"),
    ])

    preprocess = RunnableLambda(lambda x: {"post_content": x["post_content"].strip()})

    analysis_chain = RunnableParallel(
        tone=tone_template | llm | parser | clean,
        intent=intent_template | llm | parser | clean,
        communication_style=communication_template | llm | parser | clean,
        summary=summary_template | llm | parser | clean,
    )

    return preprocess | analysis_chain

_chain = None

def get_chain():
    global _chain
    if _chain is None:
        _chain = build_chain()
    return _chain

def analyze_post(raw_post: str, use_cache: bool = True) -> Dict[str, Any]:
    start = time.perf_counter()

    # 1. Input Guardrails
    is_valid, payload = check_input_guardrails(
        raw_post, settings.MIN_POST_LENGTH, settings.MAX_POST_LENGTH
    )
    if not is_valid:
        return {
            "status": "blocked",
            "error": payload,
            "cache_hit": False,
            "latency_ms": round((time.perf_counter() - start) * 1000, 2),
        }

    # 2. Redis Cache Lookup
    if use_cache:
        cached = cache.get(payload)
        if cached:
            return {
                "status": "ok",
                **cached,
                "cache_hit": True,
                "latency_ms": round((time.perf_counter() - start) * 1000, 2),
            }

    # 3. Parallel LangChain Execution + Langfuse Observability
    callbacks = get_langfuse_callbacks("postify-analyze")
    raw_result = get_chain().invoke(
        {"post_content": payload},
        config={"callbacks": callbacks,
                "metadata": {"langfuse_trace_name": "postify-analyze"},
            },
    )

    # 4. Output Guardrails
    validated = enforce_output_guardrails(raw_result)

    # 5. Cache Write
    if use_cache:
        cache.set(payload, validated)

    return {
        "status": "ok",
        **validated,
        "cache_hit": False,
        "latency_ms": round((time.perf_counter() - start) * 1000, 2),
    }