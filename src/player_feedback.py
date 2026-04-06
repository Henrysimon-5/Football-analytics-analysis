"""
player_feedback.py – Generates actionable, position-specific coaching feedback
from film analysis results.

Takes a PlayerAnalysis (from film_analyzer.py) and returns a structured
FeedbackReport with strengths, areas for improvement, and drill recommendations.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .film_analyzer import PlayerAnalysis


# ---------------------------------------------------------------------------
# Feedback data structures
# ---------------------------------------------------------------------------

@dataclass
class DrillRecommendation:
    """A specific practice drill recommended to address a weakness."""

    name: str
    focus_area: str
    description: str
    frequency: str    # e.g. "3x per week", "daily"
    duration: str     # e.g. "15 minutes"


@dataclass
class FeedbackReport:
    """Complete coaching feedback for a single player based on film analysis."""

    player_id: str
    position: str
    composite_score: float

    grade: str                                   # A/B/C/D/F letter grade
    summary: str                                 # one-sentence overall summary

    strengths: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)
    key_coaching_points: List[str] = field(default_factory=list)
    drill_recommendations: List[DrillRecommendation] = field(default_factory=list)

    alignment_note: Optional[str] = None
    penalty_note: Optional[str] = None


# ---------------------------------------------------------------------------
# Grading scale
# ---------------------------------------------------------------------------

def _letter_grade(score: float) -> str:
    """Convert 0-100 composite score to a letter grade."""
    if score >= 90:
        return "A+"
    if score >= 85:
        return "A"
    if score >= 80:
        return "A-"
    if score >= 77:
        return "B+"
    if score >= 73:
        return "B"
    if score >= 70:
        return "B-"
    if score >= 67:
        return "C+"
    if score >= 63:
        return "C"
    if score >= 60:
        return "C-"
    if score >= 50:
        return "D"
    return "F"


# ---------------------------------------------------------------------------
# Position-specific coaching knowledge base
# ---------------------------------------------------------------------------

# Each entry: metric -> (strength message, improvement message, drill)
_METRIC_COACHING: Dict[str, Dict[str, object]] = {
    "route_precision": {
        "strength": "Sharp, precise route running that creates separation at the top of routes.",
        "improvement": "Work on route precision – defenders are reacting to early breaks and body lean.",
        "drill": DrillRecommendation(
            name="Cone Route Drill",
            focus_area="Route precision",
            description=(
                "Place cones at route break points (5, 10, 15 yards). "
                "Run each route 10x, focusing on a sharp plant-and-go at the cone "
                "with no wasted steps. Film each rep to review footwork."
            ),
            frequency="Daily",
            duration="20 minutes",
        ),
    },
    "release_vs_press": {
        "strength": "Effective press-release technique that wins off the line consistently.",
        "improvement": "Improve off-the-line release against press coverage – getting rerouted too easily.",
        "drill": DrillRecommendation(
            name="Press-Release 1-on-1s",
            focus_area="Release technique",
            description=(
                "Work against a DB in press coverage. Practice inside release "
                "(rip/swim), outside release (speed release), and double move. "
                "Focus on initial burst and hand fighting."
            ),
            frequency="3x per week",
            duration="15 minutes",
        ),
    },
    "block_engagement": {
        "strength": "Excellent blocking fundamentals – consistently engaging and sustaining blocks.",
        "improvement": "Improve block engagement – losing contact too early, allowing defenders to disengage.",
        "drill": DrillRecommendation(
            name="Sled Drive Drill",
            focus_area="Block engagement and sustain",
            description=(
                "Push the blocking sled 10 yards while maintaining a low pad level "
                "and proper hand placement. Focus on driving through the target, "
                "not just making initial contact."
            ),
            frequency="Daily",
            duration="15 minutes",
        ),
    },
    "pass_rush_effort": {
        "strength": "High-motor pass rusher with consistent effort and effective counter moves.",
        "improvement": "Increase pass rush effort and develop a secondary counter move when primary is stopped.",
        "drill": DrillRecommendation(
            name="Pass Rush 1-on-1 Rep Work",
            focus_area="Pass rush technique",
            description=(
                "Work speed rush, spin move, and bull rush in 1-on-1 drills against "
                "OL. After the primary move is countered, practice immediate transition "
                "to a counter (e.g., speed-to-spin, hump move)."
            ),
            frequency="3x per week",
            duration="20 minutes",
        ),
    },
    "coverage_leverage": {
        "strength": "Outstanding coverage leverage – maintaining proper cushion and technique.",
        "improvement": "Improve coverage leverage – getting caught over-committing to the run or losing inside position.",
        "drill": DrillRecommendation(
            name="Pedal-and-Drive Coverage Drill",
            focus_area="Backpedal and drive technique",
            description=(
                "Start in press or off coverage, backpedal to a defined depth, "
                "then drive on a coach-thrown ball. Focus on staying square in the "
                "pedal and not opening hips early."
            ),
            frequency="Daily",
            duration="20 minutes",
        ),
    },
    "tackling_technique": {
        "strength": "Sound tackling technique – wrapping up and finishing tackles consistently.",
        "improvement": "Improve tackling technique – too many missed tackles or high arm-tackle attempts.",
        "drill": DrillRecommendation(
            name="Angle Tackling Circuit",
            focus_area="Tackling form",
            description=(
                "Practice form tackles at angles (0°, 45°, 90°) on a stationary then "
                "slow-moving target. Emphasize a breakdown position, eyes up, and "
                "wrap-and-drive finish."
            ),
            frequency="Daily",
            duration="15 minutes",
        ),
    },
    "throw_accuracy": {
        "strength": "Accurate passer who delivers the ball to the correct window consistently.",
        "improvement": "Improve throw accuracy – misfires on intermediate and outside-breaking routes.",
        "drill": DrillRecommendation(
            name="Accuracy Target Drill",
            focus_area="Throwing accuracy",
            description=(
                "Throw at hanging nets or tire targets placed at 10, 15, and 20 yards "
                "representing high, low, inside, and outside windows. "
                "100 reps each session, tracking hit rate per window."
            ),
            frequency="Daily",
            duration="25 minutes",
        ),
    },
    "footwork_score": {
        "strength": "Clean footwork in the pocket – efficient drops and good platform for throwing.",
        "improvement": "Clean up footwork – inconsistent drop depth and late weight transfer are affecting ball placement.",
        "drill": DrillRecommendation(
            name="Drop-Back Ladder Drill",
            focus_area="QB footwork",
            description=(
                "Use an agility ladder to practice 3-, 5-, and 7-step drop footwork. "
                "Focus on rhythmic steps, a consistent gather step, "
                "and immediate reset to throw."
            ),
            frequency="Daily",
            duration="15 minutes",
        ),
    },
    "decision_speed": {
        "strength": "Quick decision-making that limits negative plays and creates big-play opportunities.",
        "improvement": "Improve decision speed – holding the ball too long and taking unnecessary sacks or staring down receivers.",
        "drill": DrillRecommendation(
            name="Two-Read Progression Drill",
            focus_area="Decision-making and field reading",
            description=(
                "Throw against a live defense with only 2.5 seconds to make a decision. "
                "Focus on pre-snap identification of coverage, a clear first/second read, "
                "and immediate check-down when primary is covered."
            ),
            frequency="3x per week",
            duration="30 minutes",
        ),
    },
}

# General observations → coaching cues
_OBSERVATION_COACHING: Dict[str, str] = {
    "late off ball": "Work on anticipating the snap count – firing out on the first sound of the cadence.",
    "false step": "Eliminate false steps in your initial movement. First step must be in the direction of your assignment.",
    "high pad level": "Stay low – a low pad level wins in both blocking and pass rushing.",
    "overrunning routes": "Stay under control when pursuing the ball carrier; overrunning leads to big-gain yards after contact.",
    "eyes in backfield": "As a receiver/DB, keep your eyes where they belong – on your route or your man, not the backfield.",
    "grabbing": "Avoid grabbing – it leads to penalties. Work hand-fighting technique to stay clean.",
    "losing gap integrity": "Maintain gap responsibility – shooting the wrong gap creates big run lanes.",
    "telegraphing routes": "Vary your release speed and stem so defenders cannot anticipate your break.",
    "short setting": "Set your pass-protection anchor deeper; you're getting beat before you can engage.",
    "slow to react": "Focus on film study and anticipate common route combinations to speed up your reaction.",
}

# Position-specific baseline coaching advice
_POSITION_BASE_COACHING: Dict[str, List[str]] = {
    "QB": [
        "Study defensive alignments on film before every practice to identify tendencies.",
        "Master the pre-snap read: identify the coverage shell and predict post-snap rotations.",
        "Build trust in your check-down – a completed short pass is always better than a sack.",
    ],
    "WR": [
        "Run every route at full speed, even on plays you are not the primary target.",
        "Study cornerback tendencies to know when to expect press or zone coverage.",
        "Use your film time to learn which routes attack each coverage concept.",
    ],
    "TE": [
        "Be physical off the line – force DBs to re-route around you, not through you.",
        "Versatility is your greatest asset; master both blocking and receiving assignments.",
        "Study the defense's underneath zone drops to find your hot spot in zone coverage.",
    ],
    "RB": [
        "Trust the blocking scheme – hit the designed hole before looking for the cutback.",
        "Protect the ball high and tight, especially in traffic.",
        "Develop your pass-protection recognition to handle blitz pickups.",
    ],
    "FB": [
        "Your first step must always be toward your assignment – indecision kills the play.",
        "Know whether you are a lead blocker or a receiving threat on every snap.",
        "Film study will show you which LBs overrun their pursuit – set up your cut blocks accordingly.",
    ],
    "OL": [
        "First step quickness is critical – get off the ball on the snap count, not a beat late.",
        "Hand placement inside the defender's frame is everything – thumbs up, elbows in.",
        "Study the pass-rush tendencies of opponents to prepare for their primary counter move.",
    ],
    "LT": [
        "Protect the QB's blind side – never lose inside leverage to a speed rusher.",
        "Use film to identify the DE's preferred rush angle and set your kick-step accordingly.",
    ],
    "LG": [
        "Communication with your center and tackle creates seamless double-teams.",
        "Stay disciplined on combo blocks – release to the linebacker at the right time.",
    ],
    "C": [
        "You are the anchor of the offensive line – make protection calls clearly and early.",
        "Know every blitz package the opponent has shown on film.",
    ],
    "RG": [
        "Pull assignments require explosive lateral movement – work agility alongside strength.",
        "Maintain leverage when blocking down on inside runs.",
    ],
    "RT": [
        "Your technique must be as sharp as the LT – right-side rushers are equally dangerous.",
        "Identify the EMOL's (end man on line) alignment to determine your kick-step depth.",
    ],
    "DT": [
        "Penetrate and disrupt the backfield – your initial get-off sets the tone for the defense.",
        "Study the center's snap count tendencies to time your jump on the ball.",
    ],
    "DE": [
        "Set the edge on runs – never let the RB get outside you.",
        "On passing downs, develop a go-to counter move that your primary rush sets up.",
    ],
    "NT": [
        "Two-gap responsibility requires immense leverage – stay square and control blockers.",
        "Your primary job is eating blocks; free linebackers to make plays.",
    ],
    "MLB": [
        "Diagnose run vs. pass as fast as possible post-snap – your initial read determines your path.",
        "In zone coverage, communicate with your safeties to maintain proper depth.",
    ],
    "OLB": [
        "Versatility between edge rushing and coverage is your primary value.",
        "Study the TE's split and the formation to anticipate your assignment before the snap.",
    ],
    "CB": [
        "Maintain leverage based on your coverage call – do not guess; trust your technique.",
        "Study receiver release tendencies to anticipate their break before it happens.",
    ],
    "SS": [
        "You must be comfortable both in the box (run support) and in deep-zone coverage.",
        "Communicate with your CB on any motion or formation shift before the snap.",
    ],
    "FS": [
        "Center-field vision – never lose sight of the QB and identify routes developing across the field.",
        "Your play depth protects against the big play; never get beat over the top.",
    ],
}


# ---------------------------------------------------------------------------
# Feedback generator
# ---------------------------------------------------------------------------

def generate_feedback(analysis: PlayerAnalysis) -> FeedbackReport:
    """
    Generate a complete FeedbackReport from a PlayerAnalysis.

    Args:
        analysis: The result of ``film_analyzer.analyze_player()``.

    Returns:
        A FeedbackReport with strengths, improvements, coaching points,
        and drill recommendations tailored to the player's position and metrics.
    """
    grade = _letter_grade(analysis.composite_score)

    # --- Summary sentence ---
    completion_pct = (
        round(analysis.assignments_completed / analysis.snaps_analyzed * 100)
        if analysis.snaps_analyzed > 0 else 0
    )
    summary = (
        f"{analysis.player_id} ({analysis.position}) earned a {grade} "
        f"({analysis.composite_score:.1f}/100) with {completion_pct}% assignment "
        f"completion across {analysis.snaps_analyzed} snaps."
    )

    # --- Strengths (metrics at or above 7.5) ---
    strengths: List[str] = []
    for metric, avg in analysis.metric_averages.items():
        if avg >= 7.5 and metric in _METRIC_COACHING:
            strengths.append(_METRIC_COACHING[metric]["strength"])

    if analysis.explosive_plays > 0:
        strengths.append(
            f"Contributed to {analysis.explosive_plays} explosive play(s) – "
            "making big plays when the opportunity arises."
        )

    # --- Improvements (metrics below threshold) ---
    improvements: List[str] = []
    drill_recs: List[DrillRecommendation] = []
    for metric in analysis.metrics_needing_improvement:
        if metric in _METRIC_COACHING:
            improvements.append(_METRIC_COACHING[metric]["improvement"])
            drill_recs.append(_METRIC_COACHING[metric]["drill"])

    # Alignment note
    alignment_note: Optional[str] = None
    if analysis.avg_alignment_error > 1.0:
        alignment_note = (
            f"Average pre-snap alignment error of "
            f"{analysis.avg_alignment_error:.1f} yards detected. "
            "Study the formation rules for your position group and walk through "
            "alignment before every practice rep."
        )
        if alignment_note not in improvements:
            improvements.append(alignment_note)

    # Penalty note
    penalty_note: Optional[str] = None
    if analysis.penalties > 0:
        penalty_note = (
            f"{analysis.penalties} penalty/penalties committed in this session. "
            "Review the specific infraction(s) on film and work with coaches to "
            "correct the technique causing the flag."
        )
        if penalty_note not in improvements:
            improvements.append(penalty_note)

    # --- Observation-based coaching points ---
    obs_coaching: List[str] = [
        _OBSERVATION_COACHING[obs]
        for obs in analysis.common_observations
        if obs in _OBSERVATION_COACHING
    ]

    # --- Position base coaching ---
    pos = analysis.position.upper()
    base_coaching = _POSITION_BASE_COACHING.get(pos, [])
    # If OL is the generic position, fallback to generic OL list
    if not base_coaching:
        for generic_pos in ["OL", "QB", "RB", "WR"]:
            if pos.startswith(generic_pos[:2]):
                base_coaching = _POSITION_BASE_COACHING.get(generic_pos, [])
                break

    key_coaching_points = obs_coaching + base_coaching

    return FeedbackReport(
        player_id=analysis.player_id,
        position=analysis.position,
        composite_score=analysis.composite_score,
        grade=grade,
        summary=summary,
        strengths=strengths,
        improvements=improvements,
        key_coaching_points=key_coaching_points,
        drill_recommendations=drill_recs,
        alignment_note=alignment_note,
        penalty_note=penalty_note,
    )


def generate_team_feedback(
    analyses: Dict[str, PlayerAnalysis],
) -> Dict[str, FeedbackReport]:
    """
    Generate FeedbackReport for every player in the session analysis.

    Args:
        analyses: Mapping of player_id -> PlayerAnalysis from
                  ``film_analyzer.analyze_session()``.

    Returns:
        Mapping of player_id -> FeedbackReport.
    """
    return {pid: generate_feedback(analysis) for pid, analysis in analyses.items()}


def format_feedback_report(report: FeedbackReport) -> str:
    """
    Render a FeedbackReport as a human-readable text block.

    Args:
        report: The FeedbackReport to format.

    Returns:
        A multi-line string suitable for printing or saving.
    """
    sep = "=" * 60
    lines = [
        sep,
        f"PLAYER FEEDBACK REPORT",
        f"Player: {report.player_id}  |  Position: {report.position}",
        f"Overall Grade: {report.grade}  ({report.composite_score:.1f}/100)",
        sep,
        "",
        "SUMMARY",
        "-------",
        report.summary,
        "",
    ]

    if report.strengths:
        lines += ["STRENGTHS", "---------"]
        for i, s in enumerate(report.strengths, 1):
            lines.append(f"  {i}. {s}")
        lines.append("")

    if report.improvements:
        lines += ["AREAS FOR IMPROVEMENT", "---------------------"]
        for i, imp in enumerate(report.improvements, 1):
            lines.append(f"  {i}. {imp}")
        lines.append("")

    if report.key_coaching_points:
        lines += ["KEY COACHING POINTS", "-------------------"]
        for i, pt in enumerate(report.key_coaching_points, 1):
            lines.append(f"  {i}. {pt}")
        lines.append("")

    if report.drill_recommendations:
        lines += ["RECOMMENDED DRILLS", "------------------"]
        for drill in report.drill_recommendations:
            lines.append(f"  • {drill.name} ({drill.focus_area})")
            lines.append(f"    {drill.description}")
            lines.append(f"    Frequency: {drill.frequency} | Duration: {drill.duration}")
            lines.append("")

    lines.append(sep)
    return "\n".join(lines)
