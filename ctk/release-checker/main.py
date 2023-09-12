import logging

import flask
import functions_framework
import semver
import httpx
from flask import abort



@functions_framework.http
def release(request: flask.Request) -> flask.typing.ResponseReturnValue:
    """HTTP Cloud Function.
    Args:
        request (flask.Request): The request object.
        <https://flask.palletsprojects.com/en/1.1.x/api/#incoming-request-data>
    Returns:
        The response text, or any set of values that can be turned into a
        Response object using `make_response`
        <https://flask.palletsprojects.com/en/1.1.x/api/#flask.make_response>.
    """
    logging.info("hello")
    logging.info(request.args)
    client = httpx.Client(http2=True)
    r = client.get("https://api.github.com/repos/chaostoolkit/chaostoolkit/releases/latest")
    if r.status_code > 399:
        logging.error("failed to fetch latest ctk release", r.text)
        abort(500)

    payload = r.json()
    latest_version = payload["tag_name"]

    response = {
        "version": latest_version or "0.0.0"
    }

    current = request.args.get("current")
    if current is not None:
        try:
            up_to_date = semver.compare(latest_version, current) <= 0
        except (TypeError, ValueError):
            up_to_date = False

        response["up_to_date"] = up_to_date

    return response
