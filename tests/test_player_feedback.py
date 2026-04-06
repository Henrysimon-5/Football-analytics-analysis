"""
tests/test_player_feedback.py – Unit tests for the player_feedback module.
"""

from __future__ import annotations

import pytest

from src.film_analyzer import PlayerAnalysis
from src.player_feedback import (
    FeedbackReport,
    _letter_grade,
    format_feedback_report,
    generate_feedback,
    generate_team_feedback,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_analysis(
    player_id: str = "WR1",
    position: str = "WR",
    snaps_analyzed: int = 5,
    assignments_completed: int = 4,
    penalties: int = 0,
    explosive_plays: int = 1,
    metric_averages: dict | None = None,
    metrics_needing_improvement: list | None = None,
    composite_score: float = 75.0,
    common_observations: list | None = None,
    avg_alignment_error: float = 0.3,
) -> PlayerAnalysis:
    analysis = PlayerAnalysis(
        player_id=player_id,
        position=position,
        snaps_analyzed=snaps_analyzed,
        assignments_completed=assignments_completed,
        penalties=penalties,
        explosive_plays=explosive_plays,
        composite_score=composite_score,
        avg_alignment_error=avg_alignment_error,
    )
    analysis.metric_averages = metric_averages or {"route_precision": 7.5}
    analysis.metrics_needing_improvement = metrics_needing_improvement or []
    analysis.common_observations = common_observations or []
    return analysis


# ---------------------------------------------------------------------------
# _letter_grade tests
# ---------------------------------------------------------------------------

class TestLetterGrade:
    @pytest.mark.parametrize("score, expected", [
        (95.0, "A+"),
        (87.0, "A"),
        (81.0, "A-"),
        (78.0, "B+"),
        (74.0, "B"),
        (71.0, "B-"),
        (68.0, "C+"),
        (64.0, "C"),
        (61.0, "C-"),
        (55.0, "D"),
        (40.0, "F"),
        (0.0,  "F"),
    ])
    def test_grade_boundaries(self, score, expected):
        assert _letter_grade(score) == expected


# ---------------------------------------------------------------------------
# generate_feedback tests
# ---------------------------------------------------------------------------

class TestGenerateFeedback:
    def test_returns_feedback_report(self):
        analysis = make_analysis()
        report = generate_feedback(analysis)
        assert isinstance(report, FeedbackReport)

    def test_player_id_and_position_match(self):
        analysis = make_analysis(player_id="QB5", position="QB")
        report = generate_feedback(analysis)
        assert report.player_id == "QB5"
        assert report.position == "QB"

    def test_grade_matches_score(self):
        analysis = make_analysis(composite_score=80.0)
        report = generate_feedback(analysis)
        assert report.grade == _letter_grade(80.0)

    def test_summary_contains_player_info(self):
        analysis = make_analysis(player_id="WR1", position="WR", composite_score=75.0)
        report = generate_feedback(analysis)
        assert "WR1" in report.summary
        assert "WR" in report.summary

    def test_strength_generated_for_high_metric(self):
        analysis = make_analysis(
            metric_averages={"route_precision": 8.5},
            metrics_needing_improvement=[],
        )
        report = generate_feedback(analysis)
        assert len(report.strengths) >= 1
        assert any("route" in s.lower() for s in report.strengths)

    def test_strength_for_explosive_plays(self):
        analysis = make_analysis(explosive_plays=3, metric_averages={})
        report = generate_feedback(analysis)
        assert any("explosive" in s.lower() for s in report.strengths)

    def test_no_strength_for_zero_explosive_plays(self):
        analysis = make_analysis(explosive_plays=0, metric_averages={})
        report = generate_feedback(analysis)
        assert not any("explosive" in s.lower() for s in report.strengths)

    def test_improvement_and_drill_for_weak_metric(self):
        analysis = make_analysis(
            metric_averages={"route_precision": 4.5},
            metrics_needing_improvement=["route_precision"],
        )
        report = generate_feedback(analysis)
        assert len(report.improvements) >= 1
        assert len(report.drill_recommendations) >= 1
        assert any("route" in imp.lower() for imp in report.improvements)

    def test_alignment_note_for_large_error(self):
        analysis = make_analysis(avg_alignment_error=1.5)
        report = generate_feedback(analysis)
        assert report.alignment_note is not None
        assert "alignment" in report.alignment_note.lower()

    def test_no_alignment_note_for_small_error(self):
        analysis = make_analysis(avg_alignment_error=0.5)
        report = generate_feedback(analysis)
        assert report.alignment_note is None

    def test_penalty_note_when_penalties_present(self):
        analysis = make_analysis(penalties=2)
        report = generate_feedback(analysis)
        assert report.penalty_note is not None
        assert "penalty" in report.penalty_note.lower() or "penalties" in report.penalty_note.lower()

    def test_no_penalty_note_when_clean(self):
        analysis = make_analysis(penalties=0)
        report = generate_feedback(analysis)
        assert report.penalty_note is None

    def test_observation_coaching_point_included(self):
        analysis = make_analysis(
            common_observations=["false step"],
            metric_averages={},
        )
        report = generate_feedback(analysis)
        assert any("false step" in pt.lower() for pt in report.key_coaching_points)

    def test_position_base_coaching_included_qb(self):
        analysis = make_analysis(position="QB", metric_averages={})
        report = generate_feedback(analysis)
        assert len(report.key_coaching_points) >= 1

    def test_position_base_coaching_included_cb(self):
        analysis = make_analysis(position="CB", metric_averages={}, common_observations=[])
        report = generate_feedback(analysis)
        assert len(report.key_coaching_points) >= 1


# ---------------------------------------------------------------------------
# generate_team_feedback tests
# ---------------------------------------------------------------------------

class TestGenerateTeamFeedback:
    def test_returns_dict_with_all_players(self):
        analyses = {
            "WR1": make_analysis("WR1", "WR"),
            "QB1": make_analysis("QB1", "QB"),
        }
        reports = generate_team_feedback(analyses)
        assert set(reports.keys()) == {"WR1", "QB1"}

    def test_empty_analyses(self):
        assert generate_team_feedback({}) == {}


# ---------------------------------------------------------------------------
# format_feedback_report tests
# ---------------------------------------------------------------------------

class TestFormatFeedbackReport:
    def test_returns_string(self):
        report = generate_feedback(make_analysis())
        text = format_feedback_report(report)
        assert isinstance(text, str)

    def test_contains_player_id(self):
        analysis = make_analysis(player_id="LT77")
        report = generate_feedback(analysis)
        text = format_feedback_report(report)
        assert "LT77" in text

    def test_contains_grade(self):
        analysis = make_analysis(composite_score=85.0)
        report = generate_feedback(analysis)
        text = format_feedback_report(report)
        assert report.grade in text

    def test_contains_sections(self):
        analysis = make_analysis(
            metric_averages={"route_precision": 3.0},
            metrics_needing_improvement=["route_precision"],
            explosive_plays=1,
        )
        report = generate_feedback(analysis)
        text = format_feedback_report(report)
        assert "SUMMARY" in text
        assert "STRENGTHS" in text
        assert "AREAS FOR IMPROVEMENT" in text
        assert "RECOMMENDED DRILLS" in text

    def test_no_strengths_section_when_no_strengths(self):
        analysis = make_analysis(
            metric_averages={"route_precision": 3.0},
            metrics_needing_improvement=["route_precision"],
            explosive_plays=0,
        )
        report = generate_feedback(analysis)
        # Force clear strengths
        report.strengths = []
        text = format_feedback_report(report)
        assert "STRENGTHS" not in text
