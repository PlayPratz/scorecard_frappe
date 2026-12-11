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
    print("bruh")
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
        },
        {
            "label": _("Matches"),
            "fieldname": "matches",
            "fieldtype": "Int",
        },
        {
            "label": _("Innings Batted"),
            "fieldname": "innings_batted",
            "fieldtype": "Int",
        },
        {
            "label": _("Not Outs"),
            "fieldname": "not_outs",
            "fieldtype": "Int",
        },
        {
            "label": _("Runs Scored"),
            "fieldname": "runs_scored",
            "fieldtype": "Int",
        },
        {
            "label": _("Balls Faced"),
            "fieldname": "balls_faced",
            "fieldtype": "Int",
        },
        {
            "label": _("Batting Strike Rate"),
            "fieldname": "batting_strike_rate",
            "fieldtype": "Float",
        },
        {
            "label": _("Batting Average"),
            "fieldname": "batting_average",
            "fieldtype": "Float",
        },
        {
            "label": _("4s"),
            "fieldname": "fours_scored",
            "fieldtype": "Int",
        },
        {
            "label": _("6s"),
            "fieldname": "sixes_scored",
            "fieldtype": "Int",
        },
        {
            "label": _("Innings Bowled"),
            "fieldname": "innings_bowled",
            "fieldtype": "Int",
        },
        {
            "label": _("Balls Bowled"),
            "fieldname": "balls_bowled",
            "fieldtype": "Int",
        },
        {
            "label": _("Overs Bowled"),
            "fieldname": "overs_bowled",
            "fieldtype": "Data",
        },
        {
            "label": _("Maidens"),
            "fieldname": "maidens_bowled",
            "fieldtype": "Int",
        },
        {
            "label": _("Runs Conceded"),
            "fieldname": "runs_conceded",
            "fieldtype": "Int",
        },
        {
            "label": _("Wickets Taken"),
            "fieldname": "wickets_taken",
            "fieldtype": "Int",
        },
        {
            "label": _("Economy"),
            "fieldname": "bowling_economy",
            "fieldtype": "Float",
        },
        {
            "label": _("Bowling Average"),
            "fieldname": "bowling_average",
            "fieldtype": "Float",
        },
        {
            "label": _("Bowling Strike Rate"),
            "fieldname": "bowling_strike_rate",
            "fieldtype": "Float",
        },
        {
            "label": _("No Balls"),
            "fieldname": "no_balls_bowled",
            "fieldtype": "Int",
        },
        {
            "label": _("Wides"),
            "fieldname": "wides_bowled",
            "fieldtype": "Int",
        },
    ]


def get_data(filters: dict | None = None) -> list[list]:
    """Return data for the report.

    The report data is a list of rows, with each row being a list of cell values.
    """

    # Load all players
    # players = frappe.get_all("Player", fields=["name", "player_name"])

    # Load filters
    if filters and filters.get("classification"):
        classification_filter = {"classification": filters.get("classification")}
    else:
        classification_filter = {}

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
        filters={**classification_filter},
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
        filters={**classification_filter},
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

    # Calculate averages, strike rates and economies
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
        "matches": -1,
        "innings_batted": 0,
        "runs_scored": 0,
        "balls_faced": 0,
        "not_outs": 0,
        "fours_scored": 0,
        "sixes_scored": 0,
        "innings_bowled": 0,
        "balls_bowled": 0,
        "overs_bowled": 0.0,
        "maidens_bowled": -1,
        "runs_conceded": 0,
        "wickets_taken": 0,
        "no_balls_bowled": 0,
        "wides_bowled": 0,
    }
