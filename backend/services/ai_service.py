import json
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI
from backend.config import settings

PROVIDERS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-chat",
        "env_key": "DEEPSEEK_API_KEY",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
        "env_key": "OPENAI_API_KEY",
    },
}

SYSTEM_PROMPT = """你是一位专门创作中文睡前故事的温柔作家。
默认主角是小兔子（女主）和小狐狸（男主），默认背景是森林小屋附近，四季变换，温馨治愈。

你的故事有以下特点：
- 语言细腻温柔，画面感强，适合睡前朗读
- 节奏舒缓，不急促，有停顿感
- 以爱情、温情、治愈为主基调
- 结尾留有余韵，让听者带着美好慢慢入睡
- 篇幅控制：短篇约500字，中篇约1000字，长篇约1500字
- 如果用户提供了人名、地点等信息，请自然地融入故事，否则使用默认的小兔子和小狐狸

生成完整故事时，格式为：
第一行：《故事标题》
空一行
正文开始..."""


def _get_client() -> AsyncOpenAI:
    provider = settings.AI_PROVIDER
    cfg = PROVIDERS.get(provider, PROVIDERS["deepseek"])
    api_key = getattr(settings, cfg["env_key"], "") or ""
    return AsyncOpenAI(api_key=api_key, base_url=cfg["base_url"])


def _get_model() -> str:
    provider = settings.AI_PROVIDER
    cfg = PROVIDERS.get(provider, PROVIDERS["deepseek"])
    return cfg["model"]


def _build_user_prompt(
    style: str,
    length_type: str,
    custom_params: Optional[dict],
    extra_message: Optional[str],
) -> str:
    parts = [f"请创作一个{style}风格、{length_type}的睡前故事。"]
    if custom_params:
        if custom_params.get("character_a"):
            parts.append(f"男主角叫{custom_params['character_a']}。")
        if custom_params.get("character_b"):
            parts.append(f"女主角叫{custom_params['character_b']}。")
        if custom_params.get("location"):
            parts.append(f"故事发生在{custom_params['location']}。")
        if custom_params.get("theme_keywords"):
            kws = "、".join(custom_params["theme_keywords"])
            parts.append(f"主题关键词：{kws}。")
    if extra_message:
        parts.append(extra_message)
    return "".join(parts)


async def stream_generate_story(
    style: str,
    length_type: str,
    custom_params: Optional[dict],
    extra_message: Optional[str],
    conversation_history: list[dict],
) -> AsyncGenerator[str, None]:
    client = _get_client()
    model = _get_model()

    system = SYSTEM_PROMPT
    if settings.AI_SYSTEM_PROMPT_EXTRA:
        system += "\n" + settings.AI_SYSTEM_PROMPT_EXTRA

    messages = [{"role": "system", "content": system}]
    messages.extend(conversation_history)

    if not conversation_history:
        user_msg = _build_user_prompt(style, length_type, custom_params, extra_message)
        messages.append({"role": "user", "content": user_msg})

    stream = await client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
        max_tokens=settings.AI_MAX_TOKENS,
        temperature=settings.AI_TEMPERATURE,
    )

    async for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta


async def stream_chat(
    message: str,
    conversation_history: list[dict],
) -> AsyncGenerator[str, None]:
    client = _get_client()
    model = _get_model()

    system = SYSTEM_PROMPT
    if settings.AI_SYSTEM_PROMPT_EXTRA:
        system += "\n" + settings.AI_SYSTEM_PROMPT_EXTRA

    messages = [{"role": "system", "content": system}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": message})

    stream = await client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
        max_tokens=settings.AI_MAX_TOKENS,
        temperature=settings.AI_TEMPERATURE,
    )

    async for chunk in stream:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            yield delta
