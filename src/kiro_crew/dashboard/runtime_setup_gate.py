"""Shared guard for agent execution before a first-run runtime is selected.

The durable setup marker is owned by KiroPrerequisiteService. This module only
reads its public state; it does not choose or start an ACP backend.
"""

from __future__ import annotations

from aiohttp import web


def runtime_setup_required_response(
    request: web.Request,
    *,
    operation: str,
    openai_compatible: bool = False,
) -> web.Response | None:
    """Refuse execution on a fresh data home until a usable runtime is selected.

    A missing service or a non-boolean/unknown marker is not evidence that setup
    is incomplete, so this guard only blocks the explicit False state. The
    gateway registers the service during normal dashboard startup.
    """
    service = request.app.get("kiro_prerequisite_service")
    if service is None or getattr(service, "initial_setup_complete", None) is not False:
        return None
    message = (
        "MoonWitness is not ready to run this mission yet. Choose and "
        "install a permitted agent runtime in The Threshold or "
        "Settings → Agent Harness."
    )
    if openai_compatible:
        return web.json_response(
            {
                "error": {
                    "message": message,
                    "type": "service_unavailable_error",
                    "code": "runtime_setup_required",
                },
                "code": "runtime_setup_required",
                "surface": "the_threshold",
                "operation": operation,
            },
            status=428,
        )
    return web.json_response(
        {
            "error": message,
            "code": "runtime_setup_required",
            "surface": "the_threshold",
            "operation": operation,
        },
        status=428,
    )
