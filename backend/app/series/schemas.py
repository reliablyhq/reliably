from typing import Any, Dict, List, Literal

from pydantic import UUID4

from app.schemas import BaseSchema

__all__ = ["ExecutionBreakdownSeries"]


class ExperimentExecutionsDurationBreakdownSeriesX(BaseSchema):  # noqa
    data: List[UUID4]


class ExperimentExecutionsDurationBreakdownItem(BaseSchema):  # noqa
    name: str
    data: List[float | None]
    kind: Literal["action", "probe"]
    loc: Literal["ssh-before", "ssh-after", "ssh-during", "method", "rollback"]
    stack: str | None


class ExperimentExecutionsDurationCollatedItem(BaseSchema):
    name: str
    data: List[float | None]
    stack: str | None


class ExecutionBreakdownSeries(BaseSchema):  # noqa
    x: List[ExperimentExecutionsDurationBreakdownSeriesX]
    series: List[
        ExperimentExecutionsDurationBreakdownItem
        | ExperimentExecutionsDurationCollatedItem
    ]


class ExperimentlExecutionsDistPerOrg(BaseSchema):
    data: Dict[str, Any]


# select experiment_id, jsonb_build_object('id', id, 'ts', dt),
# probe -> 'activity' ->> 'name', probe ->> 'duration'
# from (select experiment_id, id, result ->> 'start' as dt,
# jsonb_path_query(result, '$.steady_states.**.probes[*]') as probe from
# executions limit 3) as probes;
