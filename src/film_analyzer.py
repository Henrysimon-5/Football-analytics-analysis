"""
film_analyzer.py – Core module for analyzing football huddle film data.

Accepts structured film data (extracted metrics from video footage) and produces
per-player and per-play performance scores along with raw observations that feed
into the feedback generator.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class PlayerSnap:
    """Metrics captured for a single player on a single play (snap)."""

    player_id: str
    play_id: str
    position: str

    # Alignment / pre-snap
    alignment_error_yards: float = 0.0   # yards off correct pre-snap position
    pre_snap_motion: bool = False

    # Execution metrics (0-10 scale, None if not applicable for position)
    route_precision: Optional[float] = None       # WR / TE / RB
    release_vs_press: Optional[float] = None      # WR / TE
    block_engagement: Optional[float] = None      # OL / TE / FB / RB
    block_duration_sec: Optional[float] = None    # OL / TE / FB
    pass_rush_effort: Optional[float] = None      # DL / LB
    coverage_leverage: Optional[float] = None     # CB / S / LB
    tackling_technique: Optional[float] = None    # All defensive
    decision_speed_sec: Optional[float] = None    # QB
    throw_accuracy: Optional[float] = None        # QB (0-10)
    footwork_score: Optional[float] = None        # QB

    # Outcome flags
    assignment_completed: bool = True
    penalty_committed: bool = False
    turnover_caused: bool = False
    explosive_play: bool = False       # play gained 15+ yards

    # Free-form tags added by analyzer (e.g. "late off ball", "false step")
    observations: List[str] = field(default_factory=list)


@dataclass
class PlayRecord:
    """Aggregated record of a single play from the film session."""

    play_id: str
    down: int
    distance: int                          # yards to go
    field_position: int                    # yard line (own 1 = 1, opponent 1 = 99)
    formation: str                         # e.g. "Shotgun"
    play_type: str                         # e.g. "Inside Zone"
    gain: int                              # yards gained (negative = loss)
    result: str                            # "run", "pass_complete", "pass_incomplete",
                                           # "sack", "penalty", "turnover"
    player_snaps: List[PlayerSnap] = field(default_factory=list)


@dataclass
class FilmSession:
    """All plays captured in one film review session."""

    session_id: str
    team: str
    opponent: str
    date: str                              # ISO-8601 date string
    plays: List[PlayRecord] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Score weights per metric (used when computing composite performance score)
# ---------------------------------------------------------------------------

METRIC_WEIGHTS: Dict[str, float] = {
    "route_precision": 1.0,
    "release_vs_press": 0.8,
    "block_engagement": 1.0,
    "pass_rush_effort": 0.9,
    "coverage_leverage": 1.0,
    "tackling_technique": 0.9,
    "throw_accuracy": 1.2,
    "footwork_score": 0.7,
    "decision_speed": 0.8,   # converted from seconds (lower is better)
}

# Threshold below which a metric score is flagged as needing improvement
IMPROVEMENT_THRESHOLD = 6.0  # out of 10


# ---------------------------------------------------------------------------
# Film loading helpers
# ---------------------------------------------------------------------------

def load_film_session(path: str | Path) -> FilmSession:
    """
    Load a film session from a JSON file.

    Expected JSON schema::

        {
          "session_id": "...",
          "team": "...",
          "opponent": "...",
          "date": "YYYY-MM-DD",
          "plays": [
            {
              "play_id": "...",
              "down": 1,
              "distance": 10,
              "field_position": 25,
              "formation": "Shotgun",
              "play_type": "Inside Zone",
              "gain": 5,
              "result": "run",
              "player_snaps": [
                {
                  "player_id": "WR1",
                  "position": "WR",
                  "alignment_error_yards": 0.5,
                  "route_precision": 7.5,
                  ...
                }
              ]
            }
          ]
        }
    """
    with open(path, "r", encoding="utf-8") as fh:
        raw: Dict[str, Any] = json.load(fh)

    plays: List[PlayRecord] = []
    for p in raw.get("plays", []):
        snaps: List[PlayerSnap] = []
        for s in p.get("player_snaps", []):
            snaps.append(PlayerSnap(**{k: v for k, v in s.items()}))
        plays.append(PlayRecord(
            play_id=p["play_id"],
            down=p["down"],
            distance=p["distance"],
            field_position=p["field_position"],
            formation=p["formation"],
            play_type=p["play_type"],
            gain=p["gain"],
            result=p["result"],
            player_snaps=snaps,
        ))

    return FilmSession(
        session_id=raw["session_id"],
        team=raw["team"],
        opponent=raw["opponent"],
        date=raw["date"],
        plays=plays,
    )


def load_film_session_from_dict(data: Dict[str, Any]) -> FilmSession:
    """Load a film session from an already-parsed dictionary."""
    plays: List[PlayRecord] = []
    for p in data.get("plays", []):
        snaps: List[PlayerSnap] = []
        for s in p.get("player_snaps", []):
            snaps.append(PlayerSnap(**{k: v for k, v in s.items()}))
        plays.append(PlayRecord(
            play_id=p["play_id"],
            down=p["down"],
            distance=p["distance"],
            field_position=p["field_position"],
            formation=p["formation"],
            play_type=p["play_type"],
            gain=p["gain"],
            result=p["result"],
            player_snaps=snaps,
        ))

    return FilmSession(
        session_id=data["session_id"],
        team=data["team"],
        opponent=data["opponent"],
        date=data["date"],
        plays=plays,
    )


# ---------------------------------------------------------------------------
# Core analyzer
# ---------------------------------------------------------------------------

@dataclass
class PlayerAnalysis:
    """Aggregated analysis results for a single player across the film session."""

    player_id: str
    position: str
    snaps_analyzed: int = 0
    assignments_completed: int = 0
    penalties: int = 0
    explosive_plays: int = 0

    # Per-metric averages (only includes snaps where the metric was recorded)
    metric_averages: Dict[str, float] = field(default_factory=dict)

    # Metrics that fall below the improvement threshold
    metrics_needing_improvement: List[str] = field(default_factory=list)

    # Composite performance score 0-100
    composite_score: float = 0.0

    # Common observations collected across all snaps
    common_observations: List[str] = field(default_factory=list)

    # Alignment consistency (lower = more consistent)
    avg_alignment_error: float = 0.0


def _decision_speed_score(avg_seconds: float) -> float:
    """Convert average QB decision time (seconds) to a 0-10 score."""
    # Elite decision time ~1.5s, poor ~3.5s+
    score = 10.0 - ((avg_seconds - 1.5) / 2.0) * 10.0
    return float(np.clip(score, 0.0, 10.0))


def analyze_player(player_id: str, snaps: List[PlayerSnap]) -> PlayerAnalysis:
    """Compute aggregated analysis for one player from their snap-level metrics."""
    if not snaps:
        raise ValueError(f"No snaps provided for player {player_id!r}")

    position = snaps[0].position
    analysis = PlayerAnalysis(player_id=player_id, position=position)
    analysis.snaps_analyzed = len(snaps)

    # --- Aggregate flags ---
    analysis.assignments_completed = sum(1 for s in snaps if s.assignment_completed)
    analysis.penalties = sum(1 for s in snaps if s.penalty_committed)
    analysis.explosive_plays = sum(1 for s in snaps if s.explosive_play)

    # --- Alignment error ---
    alignment_errors = [s.alignment_error_yards for s in snaps]
    analysis.avg_alignment_error = float(np.mean(alignment_errors))

    # --- Per-metric averages ---
    metric_values: Dict[str, List[float]] = {}
    for snap in snaps:
        for metric in [
            "route_precision",
            "release_vs_press",
            "block_engagement",
            "pass_rush_effort",
            "coverage_leverage",
            "tackling_technique",
            "throw_accuracy",
            "footwork_score",
        ]:
            val = getattr(snap, metric)
            if val is not None:
                metric_values.setdefault(metric, []).append(val)

        # Decision speed (seconds, invert to score)
        if snap.decision_speed_sec is not None:
            metric_values.setdefault("decision_speed_sec", []).append(
                snap.decision_speed_sec
            )

    for metric, values in metric_values.items():
        avg = float(np.mean(values))
        if metric == "decision_speed_sec":
            analysis.metric_averages["decision_speed"] = _decision_speed_score(avg)
        else:
            analysis.metric_averages[metric] = avg

    # --- Metrics needing improvement ---
    analysis.metrics_needing_improvement = [
        m for m, v in analysis.metric_averages.items()
        if v < IMPROVEMENT_THRESHOLD
    ]

    # --- Composite score (weighted average of available metrics, scaled 0-100) ---
    weighted_sum = 0.0
    weight_total = 0.0
    for metric, score in analysis.metric_averages.items():
        w = METRIC_WEIGHTS.get(metric, 1.0)
        weighted_sum += score * w
        weight_total += w

    if weight_total > 0:
        analysis.composite_score = round((weighted_sum / weight_total) * 10.0, 1)
    else:
        # Fall back to assignment completion rate if no scored metrics
        rate = analysis.assignments_completed / analysis.snaps_analyzed
        analysis.composite_score = round(rate * 100.0, 1)

    # --- Common observations ---
    obs_counts: Dict[str, int] = {}
    for snap in snaps:
        for obs in snap.observations:
            obs_counts[obs] = obs_counts.get(obs, 0) + 1

    # Include observations that appear in >25 % of snaps
    threshold = max(1, len(snaps) * 0.25)
    analysis.common_observations = [
        obs for obs, count in obs_counts.items() if count >= threshold
    ]

    return analysis


def analyze_session(session: FilmSession) -> Dict[str, PlayerAnalysis]:
    """
    Analyze all players across every play in a film session.

    Returns a mapping of player_id -> PlayerAnalysis.
    """
    player_snaps: Dict[str, List[PlayerSnap]] = {}

    for play in session.plays:
        for snap in play.player_snaps:
            player_snaps.setdefault(snap.player_id, []).append(snap)

    return {
        pid: analyze_player(pid, snaps)
        for pid, snaps in player_snaps.items()
    }


# ---------------------------------------------------------------------------
# Team-level helpers
# ---------------------------------------------------------------------------

def session_summary(session: FilmSession) -> Dict[str, Any]:
    """Return high-level team statistics for the film session."""
    plays = session.plays
    if not plays:
        return {}

    gains = [p.gain for p in plays]
    run_plays = [p for p in plays if p.result == "run"]
    pass_plays = [p for p in plays if p.result.startswith("pass")]
    completions = [p for p in plays if p.result == "pass_complete"]
    sacks = [p for p in plays if p.result == "sack"]
    turnovers = [p for p in plays if p.result == "turnover"]

    run_gains = [p.gain for p in run_plays]
    pass_gains = [p.gain for p in completions]

    return {
        "total_plays": len(plays),
        "total_yards": sum(gains),
        "yards_per_play": round(float(np.mean(gains)), 2) if gains else 0.0,
        "run_plays": len(run_plays),
        "run_yards": sum(run_gains),
        "yards_per_carry": round(float(np.mean(run_gains)), 2) if run_gains else 0.0,
        "pass_attempts": len(pass_plays),
        "completions": len(completions),
        "completion_pct": round(len(completions) / len(pass_plays) * 100, 1)
        if pass_plays else 0.0,
        "pass_yards": sum(pass_gains),
        "yards_per_attempt": round(float(np.mean([p.gain for p in pass_plays])), 2)
        if pass_plays else 0.0,
        "sacks": len(sacks),
        "turnovers": len(turnovers),
        "explosive_plays": sum(1 for p in plays if p.gain >= 15),
        "formations_used": list({p.formation for p in plays}),
        "play_types_used": list({p.play_type for p in plays}),
    }
