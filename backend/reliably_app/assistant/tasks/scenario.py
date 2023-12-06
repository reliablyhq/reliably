import logging
import textwrap
from typing import (
    Any,
    AsyncIterable,
    AsyncIterator,
    Callable,
    Dict,
    Iterable,
    List,
    Literal,
    cast,
)

import openai
import orjson
from magentic import (
    AssistantMessage,
    OpenaiChatModel,
    SystemMessage,
    UserMessage,
    chatprompt,
)
from magentic.chat_model import openai_chat_model
from magentic.chat_model.base import StructuredOutputError
from magentic.chat_model.function_schema import (
    FunctionCallFunctionSchema,
    function_schema_for_type,
)
from magentic.chat_model.message import Message
from magentic.chatprompt import escape_braces
from magentic.function_call import FunctionCall
from magentic.streaming import AsyncStreamedStr, achain, async_iter
from magentic.typing import is_origin_subclass
from openai.types.chat import ChatCompletionChunk, ChatCompletionMessageParam
from pydantic import UUID4, ValidationError

from reliably_app import background
from reliably_app.assistant import crud
from reliably_app.assistant.schemas import ScenarioItem, ScenarioItemParameter
from reliably_app.config import get_settings
from reliably_app.database import SessionLocal
from reliably_app.observability import span

__all__ = ["generate_scenario"]

logger = logging.getLogger("reliably_app")


def generate_scenario(
    scenario_id: UUID4, api_key: str, query: str, tags: List[str]
) -> None:
    name = f"assistant-scenario-{str(scenario_id)}"
    background.add_background_async_task(
        generate(scenario_id, api_key, query, tags), name=name
    )


###############################################################################
# Private functions
###############################################################################
async def generate(
    scenario_id: UUID4, api_key: str, query: str, tags: List[str]
) -> None:
    attrs = {"scenario_id": str(scenario_id)}
    with span("generate-assistant-scenario", attributes=attrs) as spanit:
        try:
            settings = get_settings()

            if not settings.ASSISTANT_SCENARIO_ENABLED:
                spanit.set_attribute("enabled", "false")
                return None

            # force Reliably related activities to be taken into account
            tags.append("reliability")

            @chatprompt(
                get_initial_system_message(tags),
                *get_assistant_examples(),
                UserMessage("{query}"),
            )
            async def get_reliably_scenario(query: str) -> AsyncIterable[ScenarioItem]:  # type: ignore[empty-body]  # noqa
                ...

            with _OpenaiChatModel(
                api_type="openai",
                api_key=api_key,
                model=settings.ASSISTANT_SCENARIO_MODEL,
                max_tokens=settings.ASSISTANT_MAX_TOKENS,
                temperature=0.2,
            ):
                async for item in await get_reliably_scenario(query):
                    async with SessionLocal() as db:
                        await crud.update_scenario_suggestion(
                            db, scenario_id, item
                        )
        except Exception as x:
            spanit.record_exception(x)
            logger.error(
                f"Failed to generate assistant response for scenario {scenario_id}",
                exc_info=True,
            )
            async with SessionLocal() as db:
                await crud.store_error(db, scenario_id, str(x))
        finally:
            async with SessionLocal() as db:
                await crud.mark_as_completed(db, scenario_id)


def filter_by_tags(catalog: bytes, tags: List[str]) -> str:
    lib: List[Dict[str, Any]] = orjson.loads(catalog)

    query_tags = set(tags)

    candidates = []
    for item in lib:
        item_tags = set(item["tags"])
        if query_tags.intersection(item_tags):
            candidates.append(item)

    return orjson.dumps(candidates).decode("utf-8")


def load_library() -> bytes:
    settings = get_settings()

    if settings.ASSISTANT_LIBRARY_FILE is None:
        raise RuntimeError("Assistant library file was not set")

    p = settings.ASSISTANT_LIBRARY_FILE
    if not p.exists():
        raise RuntimeError("Assistant library file does not exist")

    return p.read_bytes()


def get_initial_system_message(tags: List[str]) -> SystemMessage:
    catalog = filter_by_tags(load_library(), tags)

    return SystemMessage(
        escape_braces(
            textwrap.dedent(
                f"""
                [no prose] [Output JSON Only]

                You are senior engineering manager and you are tasked to respond to leadership new objectives.
                                    
                You want to output a series of operations from the list below that create a
                scenario appropriate for performing an analysis on when things will start
                degrading.

                Here is the list, in json format. Use only items from this list for your reply.

                ```json
                {catalog}
                ```

                Be smart about it, try to decrease incrementally. Assume the following:

                * run load traffic that spans across the entire scenario
                * always use an incremental approach, I want to learn how my system to a gradual change or degradation
                * ideally break the scenario down to ramp up the degradation
                * use the purpose property to explain the rationale for each operation in the context of the scenario
                * keep only required parameters of each operation
                * update the name property so it reflects the purpose of the operation
                * use the related operations, when an operation declares any, to help you complete the scenario. Notably the rollbacks.
                """  # noqa E501
            )
        )
    )


def get_assistant_examples() -> List[AssistantMessage]:
    return [
        AssistantMessage(
            [
                ScenarioItem(
                    name="Run typical user traffic",
                    ref="reliably-load-inject_gradual_traffic_into_endpoint",
                    tags=["performance"],
                    type="action",
                    background=True,
                    purpose="Load traffic into our application using a typical Monday morning shape",
                    parameters=[
                        ScenarioItemParameter(
                            key="url",
                            type="string",
                            title="URL under Test",
                            required=True,
                        ),
                        ScenarioItemParameter(
                            key="duration",
                            type="integer",
                            title="Duration of Test",
                            required=True,
                        ),
                    ],
                ),
                ScenarioItem(
                    name="Let system warm-up",
                    ref="reliably-pauses-pause_execution",
                    tags=["workflow"],
                    type="action",
                    background=False,
                    purpose="Give our system a chance to warm up",
                    parameters=[
                        ScenarioItemParameter(
                            key="duration",
                            type="integer",
                            title="Pause Duration",
                            required=True,
                        )
                    ],
                ),
                ScenarioItem(
                    name="Add delay from service response",
                    ref="gcp-lb-inject_traffic_delay",
                    tags=["google cloud", "load balancer"],
                    type="action",
                    background=False,
                    purpose="Add/set delay for a percentage of requests going through a url map on a given path",
                    parameters=[
                        ScenarioItemParameter(
                            key="url_map",
                            type="string",
                            title="Name of the URL map to add the fault to",
                            required=True,
                        ),
                        ScenarioItemParameter(
                            key="target_name",
                            type="string",
                            title="Name of the patch matcher to add the fault to",
                            required=True,
                        ),
                        ScenarioItemParameter(
                            key="target_path",
                            type="string",
                            title="Path to impact with the fault. Must already exist in the path matcher definition",
                            required=True,
                        ),
                        ScenarioItemParameter(
                            key="impacted_percentage",
                            type="float",
                            title="Volume of requests to impact with the delay",
                            required=True,
                        ),
                        ScenarioItemParameter(
                            key="delay_in_seconds",
                            type="integer",
                            title="Delay to add in seconds",
                            required=True,
                        ),
                    ],
                ),
            ]
        ),
        AssistantMessage(
            [
                ScenarioItem(
                    name="Run typical user traffic",
                    ref="reliably-load-inject_gradual_traffic_into_endpoint",
                    tags=["performance"],
                    type="action",
                    background=True,
                    purpose="Load traffic into our application using a typical Monday morning shape",
                    parameters=[
                        ScenarioItemParameter(
                            key="url",
                            type="string",
                            title="URL under Test",
                            required=True,
                        ),
                        ScenarioItemParameter(
                            key="duration",
                            type="integer",
                            title="Duration of Test",
                            required=True,
                        ),
                    ],
                ),
                ScenarioItem(
                    name="Let system warm-up",
                    ref="reliably-pauses-pause_execution",
                    tags=["workflow"],
                    type="action",
                    background=False,
                    purpose="Give our system a chance to warm up",
                    parameters=[
                        ScenarioItemParameter(
                            key="duration",
                            type="integer",
                            title="Pause Duration",
                            required=True,
                        )
                    ],
                ),
                ScenarioItem(
                    name="Move workload from some nodes to others",
                    ref="k8s-node-drain_nodes",
                    tags=["kubernetes"],
                    type="action",
                    background=False,
                    purpose="Move our workload from 5% of our cluster somewhere else",
                    parameters=[
                        ScenarioItemParameter(
                            key="label_selector",
                            type="string",
                            title="Target Node Label Selector",
                            required=True,
                        )
                    ],
                ),
                ScenarioItem(
                    name="pause_experiment",
                    ref="reliably-pauses-pause_execution",
                    tags=["workflow"],
                    type="action",
                    background=False,
                    purpose="Let's wait for the system to settle",
                    parameters=[
                        ScenarioItemParameter(
                            key="duration",
                            type="integer",
                            title="Pause Duration",
                            required=True,
                        )
                    ],
                ),
                ScenarioItem(
                    name="drain_node",
                    ref="k8s-node-drain_nodes",
                    tags=["kubernetes"],
                    type="action",
                    background=False,
                    purpose="Move our workload from another 10% of our cluster somewhere else",
                    parameters=[
                        ScenarioItemParameter(
                            key="label_selector",
                            type="string",
                            title="Target Node Label Selector",
                            required=True,
                        )
                    ],
                ),
                ScenarioItem(
                    name="pause_experiment",
                    ref="reliably-pauses-pause_execution",
                    tags=["workflow"],
                    type="action",
                    background=False,
                    purpose="Let's wait for the system to settle",
                    parameters=[
                        ScenarioItemParameter(
                            key="duration",
                            type="integer",
                            title="Pause Duration",
                            required=True,
                        )
                    ],
                ),
            ]
        ),
    ]


# hopefully all of the below will go once magentic has updated
# for https://github.com/jackmpcollins/magentic/issues/73
async def openai_chatcompletion_acreate(
    api_key: str,
    api_type: Literal["openai", "azure"],
    base_url: str | None,
    model: str,
    messages: list[ChatCompletionMessageParam],
    max_tokens: int | None = None,
    seed: int | None = None,
    temperature: float | None = None,
    functions: list[dict[str, Any]] | None = None,
    function_call: Literal["auto", "none"] | dict[str, Any] | None = None,
) -> AsyncIterator[ChatCompletionChunk]:
    client_kwargs: dict[str, Any] = {}
    if api_type == "openai" and base_url:
        client_kwargs["api_key"] = api_key
        client_kwargs["base_url"] = base_url

    client = (
        openai.AsyncAzureOpenAI(**client_kwargs)
        if api_type == "azure"
        else openai.AsyncOpenAI(**client_kwargs)
    )
    # `openai.AsyncOpenAI().chat.completions.create` doesn't accept `None` for some args
    # so only pass function args if there are functions
    kwargs: dict[str, Any] = {}
    if functions:
        kwargs["functions"] = functions
    if function_call:
        kwargs["function_call"] = function_call

    response: AsyncIterator[
        ChatCompletionChunk
    ] = await client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
        seed=seed,
        temperature=temperature,
        stream=True,
        **kwargs,
    )
    return response


class _OpenaiChatModel(OpenaiChatModel):
    def __init__(
        self,
        model: str,
        *,
        api_type: Literal["openai", "azure"] = "openai",
        api_key: str = "",
        base_url: str | None = None,
        max_tokens: int | None = None,
        seed: int | None = None,
        temperature: float | None = None,
    ):
        self._model = model
        self._api_type = api_type
        self._base_url = base_url
        self._max_tokens = max_tokens
        self._seed = seed
        self._temperature = temperature
        self._api_key = api_key

    @property
    def api_key(self) -> str:
        return self._api_key

    async def acomplete(  # type: ignore
        self,
        messages: Iterable[Message[Any]],
        functions: Iterable[Callable[..., openai_chat_model.FuncR]]
        | None = None,
        output_types: Iterable[type[openai_chat_model.R | str]] | None = None,
    ) -> (
        AssistantMessage[FunctionCall[openai_chat_model.FuncR]]
        | AssistantMessage[openai_chat_model.R]
        | AssistantMessage[str]
    ):
        """Async version of `complete`."""
        if output_types is None:
            output_types = [str]

        function_schemas = [
            FunctionCallFunctionSchema(f) for f in functions or []
        ] + [
            function_schema_for_type(type_)
            for type_ in output_types
            if not is_origin_subclass(type_, (str, AsyncStreamedStr))
        ]

        str_in_output_types = any(
            is_origin_subclass(cls, str) for cls in output_types
        )
        async_streamed_str_in_output_types = any(
            is_origin_subclass(cls, AsyncStreamedStr) for cls in output_types
        )
        allow_string_output = (
            str_in_output_types or async_streamed_str_in_output_types
        )

        openai_functions = [schema.dict() for schema in function_schemas]
        response = await openai_chatcompletion_acreate(
            api_type=self.api_type,
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.model,
            messages=[
                openai_chat_model.message_to_openai_message(m) for m in messages
            ],
            max_tokens=self.max_tokens,
            seed=self.seed,
            temperature=self.temperature,
            functions=openai_functions,
            function_call=(
                {"name": openai_functions[0]["name"]}
                if len(openai_functions) == 1 and not allow_string_output
                else None
            ),
        )

        # Azure OpenAI sends a chunk with empty choices first
        first_chunk = await anext(response)
        if len(first_chunk.choices) == 0:
            first_chunk = await anext(response)

        response = achain(
            async_iter([first_chunk]), response
        )  # Replace first chunk
        first_chunk_delta = first_chunk.choices[0].delta

        if first_chunk_delta.function_call:
            function_schema_by_name = {
                function_schema.name: function_schema
                for function_schema in function_schemas
            }
            function_name = first_chunk_delta.function_call.name
            if function_name is None:
                msg = "OpenAI function call name is None"
                raise ValueError(msg)
            function_schema = function_schema_by_name[function_name]
            try:
                return AssistantMessage(
                    await function_schema.aparse_args(
                        chunk.choices[0].delta.function_call.arguments
                        async for chunk in response
                        if chunk.choices[0].delta.function_call
                        and chunk.choices[0].delta.function_call.arguments
                        is not None
                    )
                )
            except ValidationError as e:
                msg = (
                    "Failed to parse model output. You may need to update your prompt"
                    " to encourage the model to return a specific type."
                )
                raise StructuredOutputError(msg) from e

        if not allow_string_output:
            msg = (
                "String was returned by model but not expected. You may need to update"
                " your prompt to encourage the model to return a specific type."
            )
            raise ValueError(msg)
        async_streamed_str = AsyncStreamedStr(
            chunk.choices[0].delta.content
            async for chunk in response
            if chunk.choices[0].delta.content is not None
        )
        if async_streamed_str_in_output_types:
            return cast(
                AssistantMessage[openai_chat_model.R],
                AssistantMessage(async_streamed_str),
            )
        return cast(
            AssistantMessage[openai_chat_model.R],
            AssistantMessage(await async_streamed_str.to_string()),
        )
