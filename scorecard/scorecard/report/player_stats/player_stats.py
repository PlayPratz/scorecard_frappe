# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

# import frappe
from frappe import _
import frappe


def execute(filters: dict | None = None):
    """Return columns and data for the report.

    This is the main entry point for the report. It accepts the filters as a
    dictionary and should return columns and data. It is called by the framework
    every time the report is refreshed or a filter is updated.
    """

    columns = get_columns()
    data = get_data(filters)
    return columns, data


def execute_snapshot_report(filters: dict | None = None):
    """Return columns and data for the report.

    This is the main entry point for snapshot report. When 'Synced
    Report' is enabled in report, framework will call this method
    every time the report is refreshed or a filter is updated. It
    accepts the same filters as normal execute. But a utility method -
    get_latest_sync, is also imported.

    """
    from frappe.database.duckdb.database import get_latest_sync

    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns() -> list[dict]:
    """Return columns for the report.

    One field definition per column, just like a DocType field definition.
    """
    return [
        {
            "label": _("Player"),
            "fieldname": "player",
            "fieldtype": "Link",
            "options": "Player",
            "width": 150,
        },
        {
            "label": _("Matches"),
            "fieldname": "matches",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Innings Batted"),
            "fieldname": "innings_batted",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Not Outs"),
            "fieldname": "not_outs",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Runs Scored"),
            "fieldname": "runs_scored",
            "fieldtype": "Int",
            "width": 75,
        },
        {
            "label": _("Balls Faced"),
            "fieldname": "balls_faced",
            "fieldtype": "Int",
            "width": 75,
        },
        {
            "label": _("Batting Strike Rate"),
            "fieldname": "batting_strike_rate",
            "fieldtype": "Float",
            "width": 75,
        },
        {
            "label": _("Batting Average"),
            "fieldname": "batting_average",
            "fieldtype": "Float",
            "width": 75,
        },
        {
            "label": _("4s"),
            "fieldname": "fours_scored",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("6s"),
            "fieldname": "sixes_scored",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Innings Bowled"),
            "fieldname": "innings_bowled",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Balls Bowled"),
            "fieldname": "balls_bowled",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Overs Bowled"),
            "fieldname": "overs_bowled",
            "fieldtype": "Data",
            "width": 50,
        },
        {
            "label": _("Maidens"),
            "fieldname": "maidens_bowled",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Runs Conceded"),
            "fieldname": "runs_conceded",
            "fieldtype": "Int",
            "width": 75,
        },
        {
            "label": _("Wickets Taken"),
            "fieldname": "wickets_taken",
            "fieldtype": "Int",
            "width": 75,
        },
        {
            "label": _("Economy"),
            "fieldname": "bowling_economy",
            "fieldtype": "Float",
            "width": 75,
        },
        {
            "label": _("Bowling Average"),
            "fieldname": "bowling_average",
            "fieldtype": "Float",
            "width": 75,
        },
        {
            "label": _("Bowling Strike Rate"),
            "fieldname": "bowling_strike_rate",
            "fieldtype": "Float",
            "width": 75,
        },
        {
            "label": _("No Balls"),
            "fieldname": "no_balls_bowled",
            "fieldtype": "Int",
            "width": 50,
        },
        {
            "label": _("Wides"),
            "fieldname": "wides_bowled",
            "fieldtype": "Int",
            "width": 50,
        },
    ]


def get_data(filters: dict | None = None) -> list[list]:
    """Return data for the report.

    The report data is a list of rows, with each row being a list of cell values.
    """

    # Load all players
    # players = frappe.get_all("Player", fields=["name", "player_name"])

    # Load filters
    filter = {}
    if filters and filters.get("classification"):
        filter["classification"] = filters.get("classification")
    if filters and filters.get("player"):
        filter["player"] = filters.get("player")

    # Load all batter scores
    batter_scores = frappe.get_all(
        "Batter Score",
        fields=[
            "player",
            "runs_scored",
            "balls_faced",
            "not_out",
            "fours_scored",
            "sixes_scored",
        ],
        filters=filter,
    )

    player_map = {}
    for bs in batter_scores:
        if bs.player not in player_map:
            player_map[bs.player] = get_empty_record(bs.player)
        # batter_map[bs.player]["matches"] += 1
        player_map[bs.player]["innings_batted"] += 1
        player_map[bs.player]["runs_scored"] += bs.runs_scored
        player_map[bs.player]["balls_faced"] += bs.balls_faced
        player_map[bs.player]["not_outs"] += bs.not_out
        player_map[bs.player]["fours_scored"] += bs.fours_scored
        player_map[bs.player]["sixes_scored"] += bs.sixes_scored

    # Load all bowler scores
    bowler_scores = frappe.get_all(
        "Bowler Score",
        fields=[
            "player",
            "runs_conceded",
            "balls_bowled",
            "wickets_taken",
            "no_balls_bowled",
            "wides_bowled",
        ],
        filters=filter,
    )

    for bs in bowler_scores:
        if bs.player not in player_map:
            player_map[bs.player] = get_empty_record(bs.player)

        # batter_map[bs.player]["matches"] += 1
        player_map[bs.player]["innings_bowled"] += 1
        player_map[bs.player]["runs_conceded"] += bs.runs_conceded
        player_map[bs.player]["balls_bowled"] += bs.balls_bowled
        player_map[bs.player]["wickets_taken"] += bs.wickets_taken
        player_map[bs.player]["no_balls_bowled"] += bs.no_balls_bowled
        player_map[bs.player]["wides_bowled"] += bs.wides_bowled

    # Calculate other values
    for player, stats in player_map.items():
        stats["batting_average"] = stats["runs_scored"] / max(
            stats["innings_batted"] - stats["not_outs"], 1
        )

        stats["batting_strike_rate"] = (
            stats["runs_scored"] / max(stats["balls_faced"], 1)
        ) * 100

        stats["bowling_average"] = stats["runs_conceded"] / max(
            stats["wickets_taken"], 1
        )

        stats["bowling_economy"] = (
            stats["runs_conceded"] / max(stats["balls_bowled"], 1)
        ) * 6

        stats["bowling_strike_rate"] = stats["balls_bowled"] / max(
            stats["wickets_taken"], 1
        )

        stats["overs_bowled"] = (
            str(stats["balls_bowled"] // 6) + "." + str(stats["balls_bowled"] % 6)
        )

        # Calculate Matches and Maidens
        stats["matches"] = len(
            set(
                frappe.get_all(
                    "Player In Match", filters={"player": player}, pluck="parent"
                )
            )
        )

        stats["maidens_bowled"] = len(
            set(
                frappe.get_all(
                    "Over",
                    filters={"bowler": player, "is_maiden": 1},
                    pluck="name",
                )
            )
        )

    data = list(
        map(
            lambda x: [
                x["player"],
                x["matches"],
                x["innings_batted"],
                x["not_outs"],
                x["runs_scored"],
                x["balls_faced"],
                x["batting_strike_rate"],
                x["batting_average"],
                x["fours_scored"],
                x["sixes_scored"],
                x["innings_bowled"],
                x["balls_bowled"],
                x["overs_bowled"],
                x["maidens_bowled"],
                x["runs_conceded"],
                x["wickets_taken"],
                x["bowling_economy"],
                x["bowling_average"],
                x["bowling_strike_rate"],
                x["no_balls_bowled"],
                x["wides_bowled"],
            ],
            player_map.values(),
        )
    )

    return data


def get_empty_record(player):
    return {
        "player": player,
        "innings_batted": 0,
        "runs_scored": 0,
        "balls_faced": 0,
        "not_outs": 0,
        "fours_scored": 0,
        "sixes_scored": 0,
        "innings_bowled": 0,
        "balls_bowled": 0,
        "overs_bowled": 0.0,
        "runs_conceded": 0,
        "wickets_taken": 0,
        "no_balls_bowled": 0,
        "wides_bowled": 0,
    }
