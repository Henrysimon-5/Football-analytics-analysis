"""
tests/test_film_analyzer.py – Unit tests for the film_analyzer module.
"""

from __future__ import annotations

import pytest

from src.film_analyzer import (
    FilmSession,
    PlayerAnalysis,
    PlayerSnap,
    PlayRecord,
    analyze_player,
    analyze_session,
    load_film_session_from_dict,
    session_summary,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def make_snap(
    player_id: str = "WR1",
    play_id: str = "P001",
    position: str = "WR",
    route_precision: float | None = 8.0,
    release_vs_press: float | None = 7.5,
    alignment_error_yards: float = 0.5,
    assignment_completed: bool = True,
    penalty_committed: bool = False,
    explosive_play: bool = False,
    observations: list[str] | None = None,
) -> PlayerSnap:
    return PlayerSnap(
        player_id=player_id,
        play_id=play_id,
        position=position,
        alignment_error_yards=alignment_error_yards,
        route_precision=route_precision,
        release_vs_press=release_vs_press,
        assignment_completed=assignment_completed,
        penalty_committed=penalty_committed,
        explosive_play=explosive_play,
        observations=observations or [],
    )


MINIMAL_SESSION_DICT = {
    "session_id": "TEST-001",
    "team": "Team A",
    "opponent": "Team B",
    "date": "2024-01-01",
    "plays": [
        {
            "play_id": "P1",
            "down": 1,
            "distance": 10,
            "field_position": 20,
            "formation": "Shotgun",
            "play_type": "Inside Zone",
            "gain": 5,
            "result": "run",
            "player_snaps": [
                {
                    "player_id": "QB1",
                    "play_id": "P1",
                    "position": "QB",
                    "alignment_error_yards": 0.0,
                    "throw_accuracy": 8.0,
                    "footwork_score": 7.5,
                    "decision_speed_sec": 2.0,
                    "assignment_completed": True,
                    "penalty_committed": False,
                    "turnover_caused": False,
                    "explosive_play": False,
                    "observations": [],
                }
            ],
        },
        {
            "play_id": "P2",
            "down": 2,
            "distance": 5,
            "field_position": 25,
            "formation": "Shotgun",
            "play_type": "Curl-Flat",
            "gain": 12,
            "result": "pass_complete",
            "player_snaps": [
                {
                    "player_id": "QB1",
                    "play_id": "P2",
                    "position": "QB",
                    "alignment_error_yards": 0.0,
                    "throw_accuracy": 9.0,
                    "footwork_score": 8.5,
                    "decision_speed_sec": 1.9,
                    "assignment_completed": True,
                    "penalty_committed": False,
                    "turnover_caused": False,
                    "explosive_play": True,
                    "observations": [],
                }
            ],
        },
    ],
}


# ---------------------------------------------------------------------------
# PlayerSnap tests
# ---------------------------------------------------------------------------

class TestPlayerSnap:
    def test_default_values(self):
        snap = PlayerSnap(player_id="RB1", play_id="P1", position="RB")
        assert snap.alignment_error_yards == 0.0
        assert snap.assignment_completed is True
        assert snap.penalty_committed is False
        assert snap.explosive_play is False
        assert snap.observations == []

    def test_custom_values(self):
        snap = make_snap(route_precision=9.0, explosive_play=True)
        assert snap.route_precision == 9.0
        assert snap.explosive_play is True


# ---------------------------------------------------------------------------
# analyze_player tests
# ---------------------------------------------------------------------------

class TestAnalyzePlayer:
    def test_basic_wr_analysis(self):
        snaps = [
            make_snap(route_precision=7.0, release_vs_press=6.5),
            make_snap(route_precision=8.0, release_vs_press=7.5),
        ]
        analysis = analyze_player("WR1", snaps)

        assert analysis.player_id == "WR1"
        assert analysis.position == "WR"
        assert analysis.snaps_analyzed == 2
        assert analysis.assignments_completed == 2
        assert "route_precision" in analysis.metric_averages
        assert abs(analysis.metric_averages["route_precision"] - 7.5) < 0.01
        assert analysis.composite_score > 0

    def test_no_snaps_raises(self):
        with pytest.raises(ValueError, match="No snaps provided"):
            analyze_player("X1", [])

    def test_metrics_needing_improvement(self):
        snaps = [
            make_snap(route_precision=4.0, release_vs_press=3.5),
        ]
        analysis = analyze_player("WR_BAD", snaps)
        assert "route_precision" in analysis.metrics_needing_improvement
        assert "release_vs_press" in analysis.metrics_needing_improvement

    def test_no_improvement_needed_for_high_scores(self):
        snaps = [
            make_snap(route_precision=9.0, release_vs_press=8.5),
        ]
        analysis = analyze_player("WR_GOOD", snaps)
        assert "route_precision" not in analysis.metrics_needing_improvement
        assert "release_vs_press" not in analysis.metrics_needing_improvement

    def test_penalties_counted(self):
        snaps = [
            make_snap(penalty_committed=True),
            make_snap(penalty_committed=False),
            make_snap(penalty_committed=True),
        ]
        analysis = analyze_player("WR1", snaps)
        assert analysis.penalties == 2

    def test_explosive_plays_counted(self):
        snaps = [
            make_snap(explosive_play=True),
            make_snap(explosive_play=False),
        ]
        analysis = analyze_player("WR1", snaps)
        assert analysis.explosive_plays == 1

    def test_avg_alignment_error(self):
        snaps = [
            make_snap(alignment_error_yards=1.0),
            make_snap(alignment_error_yards=3.0),
        ]
        analysis = analyze_player("WR1", snaps)
        assert abs(analysis.avg_alignment_error - 2.0) < 0.01

    def test_common_observations_threshold(self):
        # Observation appearing in 2/4 snaps (50%) -> should appear in common_observations
        snaps = [
            make_snap(observations=["late off ball"]),
            make_snap(observations=["late off ball"]),
            make_snap(observations=[]),
            make_snap(observations=[]),
        ]
        analysis = analyze_player("WR1", snaps)
        assert "late off ball" in analysis.common_observations

    def test_rare_observation_excluded(self):
        # Observation appearing in only 1/5 snaps (20%) -> below threshold
        snaps = [
            make_snap(observations=["false step"]),
            make_snap(observations=[]),
            make_snap(observations=[]),
            make_snap(observations=[]),
            make_snap(observations=[]),
        ]
        analysis = analyze_player("WR1", snaps)
        assert "false step" not in analysis.common_observations

    def test_qb_decision_speed_converted_to_score(self):
        snaps = [
            PlayerSnap(
                player_id="QB1",
                play_id="P1",
                position="QB",
                decision_speed_sec=2.0,
                throw_accuracy=8.0,
            ),
        ]
        analysis = analyze_player("QB1", snaps)
        assert "decision_speed" in analysis.metric_averages
        # decision_speed score for 2.0s should be around 7.5
        assert 5.0 < analysis.metric_averages["decision_speed"] < 10.0

    def test_composite_score_range(self):
        snaps = [make_snap(route_precision=8.0, release_vs_press=7.5)]
        analysis = analyze_player("WR1", snaps)
        assert 0.0 <= analysis.composite_score <= 100.0

    def test_assignment_completion_fallback(self):
        """When no metrics available, composite score uses completion rate."""
        snaps = [
            PlayerSnap(
                player_id="K1",
                play_id="P1",
                position="K",
                assignment_completed=True,
            ),
            PlayerSnap(
                player_id="K1",
                play_id="P2",
                position="K",
                assignment_completed=False,
            ),
        ]
        analysis = analyze_player("K1", snaps)
        assert analysis.composite_score == 50.0


# ---------------------------------------------------------------------------
# analyze_session tests
# ---------------------------------------------------------------------------

class TestAnalyzeSession:
    def test_returns_all_players(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        analyses = analyze_session(session)
        assert "QB1" in analyses

    def test_empty_session(self):
        session = FilmSession(
            session_id="EMPTY",
            team="A",
            opponent="B",
            date="2024-01-01",
            plays=[],
        )
        analyses = analyze_session(session)
        assert analyses == {}

    def test_player_snaps_aggregated_across_plays(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        analyses = analyze_session(session)
        assert analyses["QB1"].snaps_analyzed == 2


# ---------------------------------------------------------------------------
# session_summary tests
# ---------------------------------------------------------------------------

class TestSessionSummary:
    def test_basic_summary(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        summary = session_summary(session)

        assert summary["total_plays"] == 2
        assert summary["total_yards"] == 17  # 5 + 12
        # Neither play reaches 15 yards (5 and 12), so explosive_plays == 0
        assert summary["explosive_plays"] == 0
        assert "explosive_plays" in summary
        assert "formations_used" in summary

    def test_empty_session_summary(self):
        session = FilmSession(
            session_id="E",
            team="A",
            opponent="B",
            date="2024-01-01",
            plays=[],
        )
        assert session_summary(session) == {}

    def test_yards_per_play(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        summary = session_summary(session)
        assert summary["yards_per_play"] == 8.5  # (5+12)/2

    def test_completion_percentage(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        summary = session_summary(session)
        # P2 is pass_complete; P1 is run – 1 pass attempt, 1 completion
        assert summary["completion_pct"] == 100.0


# ---------------------------------------------------------------------------
# load_film_session_from_dict tests
# ---------------------------------------------------------------------------

class TestLoadFilmSessionFromDict:
    def test_session_fields(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        assert session.session_id == "TEST-001"
        assert session.team == "Team A"
        assert session.opponent == "Team B"
        assert len(session.plays) == 2

    def test_play_fields(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        play = session.plays[0]
        assert play.play_id == "P1"
        assert play.down == 1
        assert play.distance == 10
        assert play.formation == "Shotgun"

    def test_snap_fields(self):
        session = load_film_session_from_dict(MINIMAL_SESSION_DICT)
        snap = session.plays[0].player_snaps[0]
        assert snap.player_id == "QB1"
        assert snap.position == "QB"
        assert snap.throw_accuracy == 8.0
