import asyncio
import shutil
from pathlib import Path
from typing import Final, List

from croniter import croniter

from reliably_app import deployment, environment, integration
from reliably_app.plan import schemas

__all__ = ["remove_recurring_plan", "schedule_recurring_plan"]

DOWS: Final = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")

SERVICE_UNIT = """[Unit]
Description=Reliably Plan {plan_id}
After=docker.service
Requires=docker.service

[Service]
Restart=no
ExecStartPre=-{docker_path} exec reliably-{plan_id} stop
ExecStartPre=-{docker_path} rm reliably-{plan_id}
ExecStartPre={docker_path} pull ubuntu:rolling
ExecStart={docker_path} run --rm --name reliably-{plan_id} \
    ubuntu:rolling

[Install]
WantedBy=multi-user.target

# vim : set ft=systemd.timer :
"""

TIMER_UNIT = """[Unit]
Description=Reliably Plan {plan_id} Timer

[Timer]
OnCalendar={pattern}
Persistent=true

[Install]
WantedBy=timers.target

# vim : set ft=systemd.timer :
"""


async def schedule_recurring_plan(
    plan: schemas.Plan,
    dep: deployment.schemas.Deployment,
    env: environment.schemas.Environment | None,
    integrations: List[integration.schemas.IntegrationFull],
    org_id: str,
    user_id: str,
) -> None:
    run_plan_periodically(plan)
    await asyncio.sleep(0)


async def remove_recurring_plan(plan: schemas.Plan) -> None:
    remove_periodic_plan(plan)
    await asyncio.sleep(0)


###############################################################################
# Private functions
###############################################################################
def run_plan_periodically(plan: schemas.Plan) -> None:
    pattern = plan.definition.schedule.pattern  # type: ignore
    timer_pattern = cron_pattern_to_systemd_timer_pattern(pattern)

    s_unit = SERVICE_UNIT.format(
        plan_id=str(plan.id), docker_path=shutil.which("docker")
    )
    t_unit = TIMER_UNIT.format(plan_id=str(plan.id), pattern=timer_pattern)
    store_units(str(plan.id), s_unit, t_unit)


def remove_periodic_plan(plan: schemas.Plan) -> None:
    delete_units(str(plan.id))


def cron_pattern_to_systemd_timer_pattern(pattern: str) -> str:
    """
    Converts a CRON pattern to a Systemd Timer pattern.

    https://www.freedesktop.org/software/systemd/man/systemd.time.html
    """
    cron = croniter(pattern).expanded

    if cron[0] == ["*"]:
        minute = "00"
    else:
        minute = ",".join([str(i) for i in cron[0]])

    if cron[1] == ["*"]:
        hour = "00"
    else:
        hour = ",".join([str(i) for i in cron[1]])

    if cron[2] == ["*"]:
        day = "*"
    else:
        day = ",".join([str(i) for i in cron[2]])

    if cron[3] == ["*"]:
        month = "*"
    else:
        month = ",".join([str(i) for i in cron[3]])

    year = "*"

    timer = f"{year}-{month}-{day} {hour}-{minute}-00"

    dows = cron[4]
    if dows != ["*"]:
        d = ",".join([DOWS[i] for i in dows])  # type: ignore
        timer = f"{d} {timer}"

    return timer


def get_systemd_user_service_directory() -> Path:
    home = Path.home()
    return home / ".config/systemd/user"


def store_units(name: str, service_unit: str, timer_unit: str) -> None:
    d = get_systemd_user_service_directory()

    s_path = d / f"reliably-plan-{name}.service"  # type: ignore
    t_path = d / f"reliably-plan-{name}.timer"  # type: ignore

    s_path.write_text(service_unit)
    t_path.write_text(timer_unit)


def delete_units(name: str) -> None:
    d = get_systemd_user_service_directory()

    s_path = d / f"reliably-plan-{name}.service"  # type: ignore
    t_path = d / f"reliably-plan-{name}.timer"  # type: ignore

    s_path.unlink(missing_ok=True)
    t_path.unlink(missing_ok=True)
