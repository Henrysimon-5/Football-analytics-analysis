"""
main.py – Entry point for the Football Huddle Film Analyzer.

Usage
-----
Analyze a film session JSON file and print per-player feedback::

    python main.py analyze data/sample_films/sample_session.json

Print a team-level statistical summary::

    python main.py summary data/sample_films/sample_session.json

List all supported formations::

    python main.py formations [offense|defense]

List all supported play types::

    python main.py plays [run|pass|special]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from src.film_analyzer import (
    FilmSession,
    analyze_session,
    load_film_session,
    session_summary,
)
from src.formations import list_formations, list_play_types, get_formation, get_play_type
from src.player_feedback import (
    format_feedback_report,
    generate_team_feedback,
)


# ---------------------------------------------------------------------------
# CLI commands
# ---------------------------------------------------------------------------

def cmd_analyze(film_path: str, player_filter: Optional[str]) -> int:
    """Analyze a film session and print player feedback reports."""
    path = Path(film_path)
    if not path.exists():
        print(f"Error: Film file not found: {film_path}", file=sys.stderr)
        return 1

    print(f"Loading film session from: {path}")
    session: FilmSession = load_film_session(path)
    print(
        f"Session: {session.session_id}  |  "
        f"{session.team} vs {session.opponent}  |  {session.date}"
    )
    print(f"Plays in session: {len(session.plays)}\n")

    analyses = analyze_session(session)
    reports = generate_team_feedback(analyses)

    players_to_show = (
        [player_filter] if player_filter else sorted(reports.keys())
    )

    for pid in players_to_show:
        if pid not in reports:
            print(f"Warning: player '{pid}' not found in session.", file=sys.stderr)
            continue
        print(format_feedback_report(reports[pid]))

    return 0


def cmd_summary(film_path: str) -> int:
    """Print a team-level summary for a film session."""
    path = Path(film_path)
    if not path.exists():
        print(f"Error: Film file not found: {film_path}", file=sys.stderr)
        return 1

    session = load_film_session(path)
    stats = session_summary(session)

    print("=" * 60)
    print("TEAM FILM SESSION SUMMARY")
    print(
        f"Session: {session.session_id}  |  "
        f"{session.team} vs {session.opponent}  |  {session.date}"
    )
    print("=" * 60)
    for key, value in stats.items():
        label = key.replace("_", " ").title()
        if isinstance(value, list):
            value = ", ".join(value)
        print(f"  {label:<25} {value}")
    print("=" * 60)
    return 0


def cmd_formations(side: Optional[str]) -> int:
    """List known formations."""
    formations = list_formations(side)
    label = side.capitalize() if side else "All"
    print(f"{label} Formations ({len(formations)} total):")
    for name in sorted(formations):
        spec = get_formation(name)
        strengths = "; ".join(spec.strengths) if spec else ""
        print(f"  • {name:<20} {strengths}")
    return 0


def cmd_plays(category: Optional[str]) -> int:
    """List known play types."""
    plays = list_play_types(category)
    label = category.capitalize() if category else "All"
    print(f"{label} Play Types ({len(plays)} total):")
    for name in sorted(plays):
        pt = get_play_type(name)
        desc = pt.description if pt else ""
        print(f"  • {name:<20} {desc}")
    return 0


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="football-film-analyzer",
        description="Football Huddle Film Analyzer – analyze film and improve player performance.",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    # analyze
    p_analyze = subparsers.add_parser(
        "analyze",
        help="Analyze a film session JSON file and print per-player feedback.",
    )
    p_analyze.add_argument("film_file", help="Path to the film session JSON file.")
    p_analyze.add_argument(
        "--player",
        metavar="PLAYER_ID",
        default=None,
        help="Only show feedback for this player ID.",
    )

    # summary
    p_summary = subparsers.add_parser(
        "summary",
        help="Print a team-level statistical summary for a film session.",
    )
    p_summary.add_argument("film_file", help="Path to the film session JSON file.")

    # formations
    p_formations = subparsers.add_parser(
        "formations",
        help="List all recognized football formations.",
    )
    p_formations.add_argument(
        "side",
        nargs="?",
        choices=["offense", "defense"],
        default=None,
        help="Filter by offense or defense.",
    )

    # plays
    p_plays = subparsers.add_parser(
        "plays",
        help="List all recognized play types.",
    )
    p_plays.add_argument(
        "category",
        nargs="?",
        choices=["run", "pass", "special"],
        default=None,
        help="Filter by run, pass, or special.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyze":
        return cmd_analyze(args.film_file, args.player)
    if args.command == "summary":
        return cmd_summary(args.film_file)
    if args.command == "formations":
        return cmd_formations(args.side)
    if args.command == "plays":
        return cmd_plays(args.category)

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
