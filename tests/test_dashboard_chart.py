from __future__ import annotations

from src.app.dashboard import Dashboard


def test_dashboard_history_window_matches_sample_count_and_interval() -> None:
    assert Dashboard.SAMPLE_INTERVAL_MS == 400
    assert Dashboard.HISTORY_SAMPLES == 90
    assert Dashboard.HISTORY_WINDOW_SECONDS == 36


def test_dashboard_rpm_and_load_use_explicit_independent_scales() -> None:
    assert Dashboard.RPM_CHART_MAX == 8000
    assert Dashboard.HISTORY_WINDOW_SECONDS == (
        Dashboard.HISTORY_SAMPLES * Dashboard.SAMPLE_INTERVAL_MS / 1000
    )


class _RecordingCanvas:
    def __init__(self) -> None:
        self.lines: list[dict[str, object]] = []

    def winfo_width(self) -> int:
        return 640

    def winfo_height(self) -> int:
        return 240

    def delete(self, _tag: str) -> None:
        self.lines.clear()

    def create_line(self, *coordinates: float, **options: object) -> None:
        self.lines.append({"coordinates": coordinates, **options})

    def create_text(self, *_coordinates: float, **_options: object) -> None:
        return None


def test_dashboard_draws_rpm_and_load_as_separate_series() -> None:
    from collections import deque

    dashboard = Dashboard.__new__(Dashboard)
    dashboard.chart = _RecordingCanvas()
    dashboard._rpm_history = deque([1000.0, 6000.0], maxlen=2)
    dashboard._load_history = deque([10.0, 80.0], maxlen=2)

    Dashboard._draw_chart(dashboard)

    plotted = [
        line for line in dashboard.chart.lines
        if line.get("fill") in {Dashboard.BLUE, Dashboard.CYAN}
    ]
    assert [line["fill"] for line in plotted] == [Dashboard.BLUE, Dashboard.CYAN]
    assert len(plotted[0]["coordinates"]) == 4
    assert len(plotted[1]["coordinates"]) == 4
    assert plotted[0]["coordinates"] != plotted[1]["coordinates"]
