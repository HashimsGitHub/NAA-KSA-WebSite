"""Serve the existing HTTP handlers through Firebase Hosting."""

import azure.functions as func
from firebase_functions import https_fn
from werkzeug.exceptions import HTTPException
from werkzeug.routing import Map, Rule

from function_app import app


def build_routes():
    routes = Map()
    for function in app.get_functions():
        trigger = function.get_trigger()
        route = trigger.route.replace("{", "<").replace("}", ">")
        routes.add(Rule(
            "/api/" + route,
            methods=[method.value for method in trigger.methods],
            endpoint=function.get_user_function(),
        ))
    return routes


routes = build_routes()


@https_fn.on_request(secrets=["AZURE_STORAGE_CONNECTION_STRING"])
def portalapi(request: https_fn.Request) -> https_fn.Response:
    try:
        handler, params = routes.bind_to_environ(request.environ).match()
    except HTTPException as error:
        return error.get_response(request.environ)

    response = handler(func.HttpRequest(
        method="GET" if request.method == "HEAD" else request.method,
        url=request.url,
        headers=dict(request.headers),
        params=request.args.to_dict(),
        route_params=params,
        body=request.get_data(),
    ))
    return https_fn.Response(
        response.get_body(),
        status=response.status_code,
        headers=dict(response.headers),
        mimetype=response.mimetype,
    )
