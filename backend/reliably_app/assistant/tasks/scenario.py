import logging
import textwrap
from typing import Any, Dict, List

import orjson
from magentic import (
    AssistantMessage,
    OpenaiChatModel,
    SystemMessage,
    UserMessage,
    chatprompt,
)
from magentic.chatprompt import escape_braces

from reliably_app.assistant.schemas import ScenarioItem, ScenarioSuggestion
from reliably_app.config import get_settings

__all__ = ["generate_scenario"]

logger = logging.getLogger("reliably_app")


async def generate_scenario(
    query: str, tags: List[str]
) -> ScenarioSuggestion | None:
    settings = get_settings()

    if not settings.ASSISTANT_SCENARIO_ENABLED:
        return None

    @chatprompt(
        get_initial_system_message(tags),
        *get_assistant_examples(),
        UserMessage("{query}"),
    )
    async def get_reliably_scenario(query: str) -> List[ScenarioItem]:  # type: ignore[empty-body]  # noqa
        ...

    with OpenaiChatModel(
        model=settings.ASSISTANT_SCENARIO_MODEL,
        max_tokens=settings.ASSISTANT_MAX_TOKENS,
        temperature=0.2,
    ):
        items = await get_reliably_scenario(query)
        return ScenarioSuggestion(items=items)


###############################################################################
# Private functions
###############################################################################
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
                """
            )
        )
    )


def get_assistant_examples() -> List[AssistantMessage]:
    return [
        AssistantMessage(
            [
                ScenarioItem(
                    name="inject_load_traffic",
                    tags=["performance"],
                    type="action",
                    purpose="Load traffic into our application using a typical Monday morning shape",
                    parameters=[
                        {
                            "key": "url",
                            "type": "string",
                            "title": "URL under Test",
                            "required": True,
                        },
                        {
                            "key": "duration",
                            "type": "integer",
                            "title": "Duration of Test",
                            "required": True,
                        },
                    ],
                ),
                ScenarioItem(
                    name="pause_experiment",
                    tags=["workflow"],
                    type="action",
                    purpose="Give our system a chance to warm up",
                    parameters=[
                        {
                            "key": "duration",
                            "type": "integer",
                            "title": "Pause Duration",
                            "required": True,
                        }
                    ],
                ),
                ScenarioItem(
                    name="inject_traffic_delay",
                    tags=["google cloud", "load balancer"],
                    type="action",
                    purpose="Add/set delay for a percentage of requests going through a url map on a given path",
                    parameters=[
                        {
                            "key": "url_map",
                            "type": "string",
                            "title": "Name of the URL map to add the fault to",
                            "required": True,
                        },
                        {
                            "key": "target_name",
                            "type": "string",
                            "title": "Name of the patch matcher to add the fault to",
                            "required": True,
                        },
                        {
                            "key": "target_path",
                            "type": "string",
                            "title": "Path to impact with the fault. Must already exist in the path matcher definition",
                            "required": True,
                        },
                        {
                            "key": "impacted_percentage",
                            "type": "float",
                            "title": "Volume of requests to impact with the delay",
                            "required": True,
                        },
                        {
                            "key": "delay_in_seconds",
                            "type": "integer",
                            "title": "Delay to add in seconds",
                            "required": True,
                        },
                    ],
                ),
            ]
        ),
        AssistantMessage(
            [
                ScenarioItem(
                    name="inject_load_traffic",
                    tags=["performance"],
                    type="action",
                    purpose="Load traffic into our application using a typical Monday morning shape",
                    parameters=[
                        {
                            "key": "url",
                            "type": "string",
                            "title": "URL under Test",
                            "required": True,
                        },
                        {
                            "key": "duration",
                            "type": "integer",
                            "title": "Duration of Test",
                            "required": True,
                        },
                    ],
                ),
                ScenarioItem(
                    name="pause_experiment",
                    tags=["workflow"],
                    type="action",
                    purpose="Give our system a chance to warm up",
                    parameters=[
                        {
                            "key": "duration",
                            "type": "integer",
                            "title": "Pause Duration",
                            "required": True,
                        }
                    ],
                ),
                ScenarioItem(
                    name="drain_node",
                    tags=["kubernetes"],
                    type="action",
                    purpose="Move our workload from 5% of our cluster somewhere else",
                    parameters=[
                        {
                            "key": "label_selector",
                            "type": "string",
                            "title": "Target Node Label Selector",
                            "required": True,
                        }
                    ],
                ),
                ScenarioItem(
                    name="pause_experiment",
                    tags=["workflow"],
                    type="action",
                    purpose="Let's wait for the system to settle",
                    parameters=[
                        {
                            "key": "duration",
                            "type": "integer",
                            "title": "Pause Duration",
                            "required": True,
                        }
                    ],
                ),
                ScenarioItem(
                    name="drain_node",
                    tags=["kubernetes"],
                    type="action",
                    purpose="Move our workload from another 10% of our cluster somewhere else",
                    parameters=[
                        {
                            "key": "label_selector",
                            "type": "string",
                            "title": "Target Node Label Selector",
                            "required": True,
                        }
                    ],
                ),
                ScenarioItem(
                    name="pause_experiment",
                    tags=["workflow"],
                    type="action",
                    purpose="Let's wait for the system to settle",
                    parameters=[
                        {
                            "key": "duration",
                            "type": "integer",
                            "title": "Pause Duration",
                            "required": True,
                        }
                    ],
                ),
            ]
        ),
    ]
