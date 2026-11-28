"""A fresh MoonWitness data home cannot execute against an implicit Kiro/KAS default."""

from __future__ import annotations

import pytest

from aiohttp.test_utils import TestClient, TestServer

from chat_test_helpers import _make_app, _make_state


class _SetupService:
    def __init__(self, complete: bool) -> None:
        self.initial_setup_complete = complete


@pytest.mark.asyncio
async def test_fresh_install_refuses_chat_send_until_runtime_is_selected(
    tmp_path, monkeypatch
):
    monkeypatch.setattr("kiro_crew.dashboard.state.config_dir", lambda: tmp_path)
    state = _make_state(tmp_path)
    app = _make_app(state)
    app["kiro_prerequisite_service"] = _SetupService(False)

    async with TestClient(TestServer(app)) as client:
        response = await client.post(
            "/api/chat?ws=1",
            json={
                "slot": "mission-before-runtime-choice",
                "message": "Start a mission",
            },
        )
        body = await response.json()

    assert response.status == 428
    assert body["code"] == "runtime_setup_required"
    assert body["surface"] == "the_threshold"
    assert "The Threshold" in body["error"]
    assert "mission-before-runtime-choice" not in state._slots
    state.broadcast_ws.assert_not_called()


@pytest.mark.asyncio
async def test_established_install_can_send_after_runtime_setup(tmp_path, monkeypatch):
    monkeypatch.setattr("kiro_crew.dashboard.state.config_dir", lambda: tmp_path)
    state = _make_state(tmp_path)
    app = _make_app(state)
    app["kiro_prerequisite_service"] = _SetupService(True)

    async def run_chat(_state, slot, _message, **_kwargs):
        slot.append("done", "", "done", broadcast=False)

    monkeypatch.setattr("kiro_crew.dashboard.chat_handlers._run_chat", run_chat)

    async with TestClient(TestServer(app)) as client:
        response = await client.post(
            "/api/chat?ws=1",
            json={"slot": "configured-runtime-chat", "message": "Start a mission"},
        )
        if response.status == 200:
            slot = state.get_slot("configured-runtime-chat")
            if slot is not None and slot.task is not None:
                await slot.task

    assert response.status == 200
    assert state.get_slot("configured-runtime-chat") is not None


@pytest.mark.asyncio
async def test_internal_session_create_is_refused_before_body_or_session_work(
    monkeypatch,
):
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from kiro_crew.dashboard.handlers import session_control

    request = SimpleNamespace(
        app={"kiro_prerequisite_service": _SetupService(False)}
    )
    monkeypatch.setattr(
        session_control, "_require_internal", AsyncMock(return_value=None)
    )
    body_read = AsyncMock(
        side_effect=AssertionError("body must not be read before runtime setup")
    )
    monkeypatch.setattr(session_control, "_body", body_read)

    response = await session_control.api_session_control_create(request)

    assert response.status == 428
    body_read.assert_not_awaited()


def test_missing_prerequisite_service_is_unknown_not_an_implicit_refusal():
    from types import SimpleNamespace

    from kiro_crew.dashboard.runtime_setup_gate import runtime_setup_required_response

    request = SimpleNamespace(app={})
    assert runtime_setup_required_response(request, operation="chat.send") is None


def test_explicit_runtime_setup_incomplete_is_refused():
    from types import SimpleNamespace

    from kiro_crew.dashboard.runtime_setup_gate import runtime_setup_required_response

    request = SimpleNamespace(app={"kiro_prerequisite_service": _SetupService(False)})
    response = runtime_setup_required_response(request, operation="session.create")
    assert response is not None
    assert response.status == 428
