import os
import time
import random
from dotenv import load_dotenv

from openai import OpenAI
from anthropic import Anthropic
from together import Together
from google import genai
from google.genai import types

from llmdomainrating.prompts import (
    SYS_BASE,
    USER_INSTRUCTION,
    USER_FORMAT,
    DOMAIN_RATING_JSON_SCHEMA,
    DomainRating,
)


class BaseClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self._create_api_client()

    def _create_api_client(self):
        raise NotImplementedError("Subclasses must implement this method")

    def query_model(self, domain: str, model: str) -> str:
        raise NotImplementedError("Subclasses must implement this method")


class OpenAIClient(BaseClient):
    def __init__(self, api_key: str = None):
        if api_key is None:
            load_dotenv()
            api_key = os.getenv("OPENAI_API_KEY")
        super().__init__(api_key)

    def _create_api_client(self):
        self.client = OpenAI(api_key=self.api_key)

    def query_model(self, domain: str, model: str) -> str:
        if model.startswith("o") or model.startswith("gpt-5"):
            resp = self.response_api_reasoning(domain, model)
        else:
            resp = self.response_api(domain, model)
        return resp

    def response_api(self, domain: str, model: str) -> str:
        try:
            resp = self.client.responses.parse(
                model=model,
                instructions=SYS_BASE,
                input=USER_INSTRUCTION.format(domain=domain),
                temperature=0,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "domain_rating",
                        "strict": True,
                        "schema": DOMAIN_RATING_JSON_SCHEMA,
                    }
                },
            )
            return resp.model_dump_json()
        except Exception as e:
            print(f"Error: {e}")
            return None

    def response_api_reasoning(self, domain: str, model: str) -> str:
        try:
            resp = self.client.responses.parse(
                model=model,
                instructions=SYS_BASE,
                input=USER_INSTRUCTION.format(domain=domain),
                reasoning={
                    "effort": "medium",
                    "summary": "auto",
                },
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "domain_rating",
                        "strict": True,
                        "schema": DOMAIN_RATING_JSON_SCHEMA,
                    }
                },
            )
            return resp.model_dump_json()
        except Exception as e:
            print(f"Error: {e}")
            return None


class AnthropicClient(BaseClient):
    # 5-generation Claude models (Sonnet 5, and future siblings) reject
    # non-default sampling params (temperature -> HTTP 400) and default to
    # adaptive thinking when `thinking` is omitted. For these we drop
    # `temperature` and explicitly disable thinking so responses stay
    # non-reasoning and comparable to the dated 3.5/3.7/4.5-gen entries. Older
    # dated models keep the `temperature=0` path.
    #
    # The 5.5 generation differs per model (the pinned SDK predates these
    # fields, so they are passed as plain dict keys):
    # - claude-haiku-5-5: `thinking: disabled` is accepted (default effort is
    #   medium), so it stays non-reasoning.
    # - claude-sonnet-5-5: `thinking: disabled` returns HTTP 400. The
    #   documented way to run without thinking is `between_tools`, which only
    #   allows thinking between tool calls; this prompt uses no tools.
    # - claude-opus-5-5: thinking cannot be turned off. We omit `thinking`
    #   and set effort to low, and the dashboard lists it as a reasoning model.
    # - claude-opus-5: `thinking: disabled` is accepted at effort high or
    #   below (default is high), so it stays non-reasoning.
    THINKING_DISABLED_MODELS = {"claude-sonnet-5", "claude-opus-5", "claude-haiku-5-5"}
    THINKING_BETWEEN_TOOLS_MODELS = {"claude-sonnet-5-5"}
    LOW_EFFORT_THINKING_MODELS = {"claude-opus-5-5"}
    FIVE_GEN_MODELS = (
        THINKING_DISABLED_MODELS
        | THINKING_BETWEEN_TOOLS_MODELS
        | LOW_EFFORT_THINKING_MODELS
    )

    def __init__(self, api_key: str = None):
        if api_key is None:
            load_dotenv()
            api_key = os.getenv("ANTHROPIC_API_KEY")
        super().__init__(api_key)

    def _create_api_client(self):
        self.client = Anthropic(api_key=self.api_key)

    def build_request(self, domain: str, model: str) -> dict:
        """Return the Messages API parameters for one domain.

        Used by both `query_model` and the batch script, so the two paths
        send identical requests.
        """
        params = dict(
            model=model,
            system=SYS_BASE,
            messages=[
                {
                    "role": "user",
                    "content": f"{USER_INSTRUCTION.format(domain=domain)}\n{USER_FORMAT}",
                }
            ],
            max_tokens=8192,
        )
        if model in self.THINKING_DISABLED_MODELS:
            params["thinking"] = {"type": "disabled"}
        elif model in self.THINKING_BETWEEN_TOOLS_MODELS:
            params["thinking"] = {"type": "between_tools"}
        elif model in self.LOW_EFFORT_THINKING_MODELS:
            params["output_config"] = {"effort": "low"}
        else:
            params["temperature"] = 0
        return params

    def query_model(self, domain: str, model: str) -> str:
        try:
            kwargs = self.build_request(domain, model)
            # The pinned SDK has no `output_config` argument; send it raw.
            extra_body = {}
            if "output_config" in kwargs:
                extra_body["output_config"] = kwargs.pop("output_config")
            resp = self.client.messages.create(**kwargs, extra_body=extra_body or None)
            return resp.to_json()
        except Exception as e:
            print(f"Error: {e}")
            return None


class XAIAPIClient(BaseClient):
    def __init__(self, api_key: str = None):
        if api_key is None:
            load_dotenv()
            api_key = os.getenv("XAI_API_KEY")
        super().__init__(api_key)

    def _create_api_client(self):
        self.client = OpenAI(api_key=self.api_key, base_url="https://api.x.ai/v1")

    def query_model(self, domain: str, model: str) -> str:
        try:
            resp = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYS_BASE},
                    {"role": "user", "content": USER_INSTRUCTION.format(domain=domain)},
                ],
                temperature=0,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "domain_rating",
                        "strict": True,
                        "schema": DOMAIN_RATING_JSON_SCHEMA,
                    },
                },
            )
            return resp.model_dump_json()
        except Exception as e:
            print(f"Error: {e}")
            return None


class TogetherClient(BaseClient):
    def __init__(self, api_key: str = None):
        if api_key is None:
            load_dotenv()
            api_key = os.getenv("TOGETHER_API_KEY")
        super().__init__(api_key)

    # Retry/backoff config for Together's dynamic rate limits. Together does not
    # publish fixed RPM/TPM tiers and only surfaces the limit via an
    # `x-ratelimit-reset` header on a 429 response, so we honor that header when
    # present and fall back to exponential backoff with jitter otherwise.
    MAX_RETRIES = 6
    BASE_DELAY = 2.0  # seconds, doubled each attempt
    MAX_DELAY = 60.0  # cap per-attempt sleep

    def _create_api_client(self):
        self.client = Together(api_key=self.api_key)

    @staticmethod
    def _status_and_reset(exc) -> tuple:
        """Best-effort extraction of HTTP status and retry delay from a Together
        SDK / httpx error. Returns (status_code_or_None, reset_seconds_or_None).

        The installed Together SDK (RateLimitError / ServiceUnavailableError)
        stores `.headers` and `.http_status` directly on the exception (there is
        no `.response`), so check those first; fall back to the httpx/openai
        shape where headers live on `exc.response.headers`."""
        status = (
            getattr(exc, "status_code", None)
            or getattr(exc, "http_status", None)
            or getattr(exc, "code", None)
        )
        # Together passes through requests' CaseInsensitiveDict; converting to a
        # plain dict() preserves the original (often mixed) case, so normalize
        # keys to lowercase before lookup or X-RateLimit-Reset / Retry-After are
        # missed.
        def _lower(h):
            return {str(k).lower(): v for k, v in dict(h or {}).items()}

        headers = {}
        direct_headers = getattr(exc, "headers", None)
        if direct_headers:
            headers = _lower(direct_headers)
        resp = getattr(exc, "response", None)
        if resp is not None:
            status = status or getattr(resp, "status_code", None)
            if not headers:
                headers = _lower(getattr(resp, "headers", {}))
        reset_raw = headers.get("x-ratelimit-reset") or headers.get("retry-after")
        try:
            reset = float(reset_raw) if reset_raw is not None else None
        except (TypeError, ValueError):
            reset = None
        try:
            status = int(status) if status is not None else None
        except (TypeError, ValueError):
            status = None
        return status, reset

    def _create_with_backoff(self, **kwargs):
        """Call chat.completions.create, retrying on 429 (rate limit) and 503
        (capacity). Honors `x-ratelimit-reset` when available; otherwise uses
        exponential backoff with jitter. Re-raises non-retriable errors and the
        final error after MAX_RETRIES so the caller can fall back to None."""
        for attempt in range(self.MAX_RETRIES):
            try:
                return self.client.chat.completions.create(**kwargs)
            except Exception as e:
                status, reset = self._status_and_reset(e)
                if status not in (429, 503) or attempt == self.MAX_RETRIES - 1:
                    raise
                if reset is not None:
                    delay = min(reset, self.MAX_DELAY)
                else:
                    delay = min(self.BASE_DELAY * (2 ** attempt), self.MAX_DELAY)
                delay += random.uniform(0, 0.5 * delay)  # jitter to de-sync threads
                print(
                    f"[together] HTTP {status} on attempt {attempt + 1}/"
                    f"{self.MAX_RETRIES}; backing off {delay:.1f}s"
                )
                time.sleep(delay)

    def query_model(self, domain: str, model: str) -> str:
        reasoning_models = set(
            [
                "deepseek-ai/DeepSeek-R1",
                "deepseek-ai/DeepSeek-V4-Pro",
                "deepseek-ai/DeepSeek-V4-Flash",
                "openai/gpt-oss-20b",
                "openai/gpt-oss-120b",
                "moonshotai/Kimi-K2.6",
                "MiniMaxAI/MiniMax-M2.7",
                "MiniMaxAI/MiniMax-M3",
                "zai-org/GLM-5.1",
            ]
        )
        if model in reasoning_models:
            resp = self.query_reasoning_model(domain, model)
        else:
            resp = self.query_normal_model(domain, model)
        return resp

    def query_normal_model(self, domain: str, model: str) -> str:
        try:
            resp = self._create_with_backoff(
                model=model,
                messages=[
                    {"role": "system", "content": SYS_BASE},
                    {"role": "user", "content": USER_INSTRUCTION.format(domain=domain)},
                ],
                temperature=0,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "domain_rating",
                        "strict": True,
                        "schema": DOMAIN_RATING_JSON_SCHEMA,
                    },
                },
            )
            return resp.model_dump_json()
        except Exception as e:
            print(f"Error: {e}")
            return None

    def query_reasoning_model(self, domain: str, model: str) -> str:
        try:
            resp = self._create_with_backoff(
                model=model,
                messages=[
                    {"role": "system", "content": SYS_BASE},
                    {
                        "role": "user",
                        "content": f"{USER_INSTRUCTION.format(domain=domain)}\n{USER_FORMAT}",
                    },
                ],
                temperature=0,
            )
            return resp.model_dump_json()
        except Exception as e:
            print(f"Error: {e}")
            return None


class GoogleClient(BaseClient):
    def __init__(self, api_key: str = None):
        if api_key is None:
            load_dotenv()
            api_key = os.getenv("GOOGLE_API_KEY")
        super().__init__(api_key)

    def _create_api_client(self):
        self.client = genai.Client(api_key=self.api_key)

    def query_model(self, domain: str, model: str) -> str:
        try:
            contents = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(
                            text=USER_INSTRUCTION.format(domain=domain)
                        ),
                    ],
                ),
            ]
            generate_content_config = types.GenerateContentConfig(
                temperature=0,
                response_mime_type="application/json",
                response_schema=DomainRating,
                system_instruction=[
                    types.Part.from_text(text=SYS_BASE),
                ],
            )
            resp = self.client.models.generate_content(
                model=model,
                contents=contents,
                config=generate_content_config,
            )
            return resp.model_dump_json()
        except Exception as e:
            print(f"Error: {e}")
            return None


def create_api_client(provider: str, api_key: str = None):
    provider_mapping = {
        "openai": OpenAIClient,
        "anthropic": AnthropicClient,
        "xai": XAIAPIClient,
        "together": TogetherClient,
        "google": GoogleClient,
    }
    if provider not in provider_mapping:
        raise ValueError(
            f"Unknown provider: {provider}, must be one of {provider_mapping.keys()}"
        )
    return provider_mapping[provider](api_key)
