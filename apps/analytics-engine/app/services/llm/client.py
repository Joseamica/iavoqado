"""LLM Client - Multi-provider support for OpenAI and Anthropic"""

from typing import Any, Optional

from app.core.config import settings, model_config


class LLMClient:
    """
    Unified LLM client that routes to OpenAI or Anthropic based on task.

    Uses config/models.yaml to determine which model to use for each task type.
    """

    def __init__(self):
        self._openai_client: Optional[Any] = None
        self._anthropic_client: Optional[Any] = None

    @property
    def openai(self):
        if self._openai_client is None:
            from openai import OpenAI

            self._openai_client = OpenAI(api_key=settings.openai_api_key)
        return self._openai_client

    @property
    def anthropic(self):
        if self._anthropic_client is None:
            from anthropic import Anthropic

            self._anthropic_client = Anthropic(api_key=settings.anthropic_api_key)
        return self._anthropic_client

    async def complete(
        self,
        task: str,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> dict[str, Any]:
        """
        Generate a completion using the appropriate model for the task.

        Args:
            task: Task type (discovery, agent, sql_generation, synthesis)
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Dict with 'content', 'model', 'tokens_input', 'tokens_output'
        """
        import logging
        logger = logging.getLogger(__name__)

        model_info = model_config.get_model_for_task(task)
        provider = model_info.get("provider", "openai")
        model = model_info.get("model", "gpt-5-mini")

        # Prominent logging for model usage
        print(f"\n{'='*60}")
        print(f"🤖 LLM CALL: task={task}")
        print(f"   Provider: {provider}")
        print(f"   Model: {model}")
        print(f"   Max tokens: {max_tokens}")
        print(f"{'='*60}\n")

        logger.info(f"LLM complete called: task={task}, provider={provider}, model={model}")

        # Calculate prompt size for debugging
        prompt_chars = sum(len(m.get("content", "")) for m in messages)
        logger.info(f"Prompt size: {prompt_chars} chars, {len(messages)} messages")

        if provider == "anthropic":
            return await self._complete_anthropic(messages, model, temperature, max_tokens)
        else:
            return await self._complete_openai(messages, model, temperature, max_tokens)

    async def _complete_openai(
        self,
        messages: list[dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> dict[str, Any]:
        """Complete using OpenAI API"""
        # Build kwargs - gpt-5 models use max_completion_tokens
        kwargs = {
            "model": model,
            "messages": messages,
            "max_completion_tokens": max_tokens,
        }
        # gpt-5-mini only supports temperature=1, so skip for mini models
        if "mini" not in model.lower():
            kwargs["temperature"] = temperature

        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Calling OpenAI with model={model}, kwargs keys={list(kwargs.keys())}")

        # Log prompt size for debugging
        prompt_chars = sum(len(m.get("content", "")) for m in messages)
        logger.info(f"Prompt size: {prompt_chars} chars")

        response = self.openai.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        finish_reason = response.choices[0].finish_reason
        tokens_in = response.usage.prompt_tokens if response.usage else 0
        tokens_out = response.usage.completion_tokens if response.usage else 0

        # Prominent response logging
        print(f"\n{'='*60}")
        print(f"✅ LLM RESPONSE:")
        print(f"   Finish reason: {finish_reason}")
        print(f"   Tokens: {tokens_in} in / {tokens_out} out")
        print(f"   Response length: {len(content) if content else 0} chars")
        if not content:
            print(f"   ⚠️  EMPTY RESPONSE!")
        print(f"{'='*60}\n")

        logger.info(f"OpenAI response length: {len(content) if content else 0}")

        # Log if refusal or no content
        if not content:
            logger.warning(f"OpenAI returned empty content. Finish reason: {finish_reason}")
        return {
            "content": content,
            "model": model,
            "tokens_input": response.usage.prompt_tokens if response.usage else None,
            "tokens_output": response.usage.completion_tokens if response.usage else None,
        }

    async def _complete_anthropic(
        self,
        messages: list[dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> dict[str, Any]:
        """Complete using Anthropic API"""
        # Convert messages format for Anthropic
        system_message = ""
        anthropic_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                anthropic_messages.append(msg)

        response = self.anthropic.messages.create(
            model=model,
            system=system_message,
            messages=anthropic_messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return {
            "content": response.content[0].text,
            "model": model,
            "tokens_input": response.usage.input_tokens,
            "tokens_output": response.usage.output_tokens,
        }

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings using OpenAI"""
        embedding_config = model_config.get_tier("embeddings")
        model = embedding_config.get("model", "text-embedding-3-small")

        response = self.openai.embeddings.create(
            model=model,
            input=texts,
        )
        return [item.embedding for item in response.data]


# Singleton instance
llm_client = LLMClient()
