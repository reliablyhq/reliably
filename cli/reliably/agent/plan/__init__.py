from reliably.client import reliably_client

__all__ = ["fetch_next_schedulable_plan"]


def fetch_next_schedulable_plan() -> None:
    with reliably_client() as client:
        r = client.get(
            "/plans/schedulables/next", params={"deployment_type": "github"}
        )
        print(r.json())
