"""Exercise navigation session lifetimes without starting ROS or the chassis."""

import asyncio
import json
from unittest.mock import AsyncMock, Mock

import pytest

from web.backend import language_navigation as language
from web.backend import semantic_goal as goal
from web.backend.bag_sessions import BagSessions, MAP_DIR
from web.backend.language_match import Landmark


def test_late_localization_still_triggers_planning(monkeypatch):
    node = Mock(spec=goal.SemanticGoal, interrupted=False)
    node.spin_until.side_effect = lambda *a, **kw: goal.SemanticGoal.spin_until(node, *a, **kw)
    node.initialized.side_effect = [False, False, True]
    node.tf = Mock()
    node.plan.side_effect = ValueError("unreachable")
    monkeypatch.setattr(goal.rclpy, "ok", lambda: True)
    monkeypatch.setattr(goal.rclpy, "spin_once", Mock())
    monkeypatch.setattr(goal, "monotonic", Mock(side_effect=[0, 60, 120]))
    with pytest.raises(ValueError, match="unreachable"):
        goal.SemanticGoal.navigate(node, (1., 2.))
    node.plan.assert_called_once()


@pytest.mark.parametrize("phase,exit_code", [("failed", 0), ("cancelled", 0), ("succeeded", 0), ("failed", 1)])
def test_session_after_goal(monkeypatch, tmp_path, phase, exit_code):
    async def run_case():
        log = Mock(directory=tmp_path)
        bags = BagSessions(log)
        bags.motion_enabled = True
        navigation = language.LanguageNavigation(bags, log)
        entry = {"path": MAP_DIR / "test.db", "can_navigate": True}
        target = Landmark(id=1, category="chair", map_xyz_m=[1., 2., 0.])
        cmd = language.Command("test", entry, "前往椅子", query="matched", selected=target)
        navigation.command = cmd
        exited = asyncio.Event()

        async def ros_session(run):
            run.ros_started.set()
            await run.stop.wait()

        async def wait_for_goal():
            exited.set()
            return exit_code

        process = Mock(returncode=exit_code, stdout=asyncio.StreamReader(), wait=wait_for_goal)
        process.stdin.drain = AsyncMock()
        process.stdout.feed_data(json.dumps({"phase": phase, "message": "result"}).encode())
        # Feedback can still arrive while Nav2 is cancelling the goal.
        process.stdout.feed_data(b'\n{"phase":"navigating","distance":1.0}\n')
        process.stdout.feed_eof()
        monkeypatch.setattr(bags, "_work", ros_session)
        monkeypatch.setattr(language, "read_map", lambda path: (None, None))
        monkeypatch.setattr(language, "mirror_output", AsyncMock())
        monkeypatch.setattr(language, "drain_mirrors", AsyncMock())
        monkeypatch.setattr(asyncio, "create_subprocess_exec", AsyncMock(return_value=process))
        navigation.job = asyncio.create_task(navigation.navigate(cmd))
        await asyncio.wait_for(exited.wait(), 2)
        if not exit_code:
            assert navigation.state()["active"] and not bags.run.stop.is_set()
            assert cmd.navigation == phase and cmd.message == "result"
            navigation.finish(cmd.id)
        await asyncio.wait_for(navigation.job, 2)
        assert bags.run.stop.is_set() and not navigation.state()["active"]
        assert cmd.navigation == phase

    asyncio.run(run_case())
