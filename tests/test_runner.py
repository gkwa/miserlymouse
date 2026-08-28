import io
import typing

import miserlymouse.runner


class FakeProcess:
    """Reports itself alive for a fixed number of polls, then exits."""

    def __init__(self, alive_polls: int) -> None:
        self.alive_polls = alive_polls
        self.polls = 0

    def poll(self) -> int | None:
        self.polls += 1
        if self.polls <= self.alive_polls:
            return None
        return 0


class RecordingWarner:
    def __init__(self) -> None:
        self.seen: list[int] = []

    def check(self, remaining: int) -> None:
        self.seen.append(remaining)


def sleeps() -> tuple[typing.Callable[[float], None], list[float]]:
    recorded: list[float] = []

    def sleeper(seconds: float) -> None:
        recorded.append(seconds)

    return sleeper, recorded


def test_wait_sleeps_once_per_poll() -> None:
    process = FakeProcess(alive_polls=3)
    sleeper, recorded = sleeps()
    miserlymouse.runner.wait(
        process, 100, 0.0, False, io.StringIO(), None, 0.5, sleeper
    )
    assert recorded == [0.5, 0.5, 0.5, 0.5]
    assert process.polls == 4


def test_wait_returns_without_warning_once_the_child_is_gone() -> None:
    process = FakeProcess(alive_polls=0)
    warner = RecordingWarner()
    sleeper, _ = sleeps()
    miserlymouse.runner.wait(
        process, 100, 0.0, False, io.StringIO(), warner, 0.5, sleeper
    )
    assert warner.seen == []


def test_wait_warns_on_every_tick_the_child_survives() -> None:
    process = FakeProcess(alive_polls=2)
    warner = RecordingWarner()
    sleeper, _ = sleeps()
    miserlymouse.runner.wait(
        process, 100, 0.0, False, io.StringIO(), warner, 0.5, sleeper
    )
    assert len(warner.seen) == 2
