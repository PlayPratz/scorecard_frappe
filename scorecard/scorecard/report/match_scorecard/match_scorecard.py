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
    data = get_data()

    return columns, data


def get_columns() -> list[dict]:
    """Return columns for the report.

    One field definition per column, just like a DocType field definition.
    """
    return [
        {
            "label": _("#"),
            "fieldname": "player_number",
            "fieldtype": "Int",
        },
        {
            "label": _("Player"),
            "fieldname": "player",
            "fieldtype": "Link",
            "options": "Player",
            "width": 150,
        },
        {
            "label": _("Runs Scored"),
            "fieldname": "runs_scored",
            "fieldtype": "Data",
            "width": 75,
        },
        {
            "label": _("Balls Faced"),
            "fieldname": "balls_faced",
            "fieldtype": "Int",
            "width": 75,
        },
        {
            "label": _("Wicket"),
            "fieldname": "wicket",
            "fieldtype": "Link",
            "options": "Wicket",
        },
        {
            "label": _("Strike Rate"),
            "fieldname": "batting_strike_rate",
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
            "label": _("Overs Bowled"),
            "fieldname": "overs_bowled",
            "fieldtype": "Data",
            "width": 75,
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
            "label": _("Batter Score"),
            "fieldname": "batter_score",
            "fieldtype": "Link",
            "options": "Batter Score",
            "width": 100,
        },
        {
            "label": _("Bowler Score"),
            "fieldname": "bowler_score",
            "fieldtype": "Link",
            "options": "Bowler Score",
            "width": 100,
        },
    ]


def get_data(filters: dict | None = None) -> list[list]:
    """Return data for the report.

    The report data is a list of rows, with each row being a list of cell values.
    """

    data = []

    innings = frappe.get_all(
        "Innings",
        filters={"match": filters.get("match")},
        fields=["*"],
        order_by="creation asc",
    )

    for i in innings:
        batters = frappe.get_all(
            "Batter Score",
            filters={"innings": i.name},
            fields=["*"],
            order_by="creation asc",
        )

        for b in batters:
            data.append(
                [
                    b.position,
                    b.player,
                    str(b.runs_scored) + (b.not_out == 1 and "*" or ""),
                    b.balls_faced,
                    b.wicket,
                    b.batting_strike_rate,
                    b.fours_scored,
                    b.sixes_scored,
                    None,
                    None,
                    None,
                    None,
                    b.name,
                    None,
                ]
            )

        bowlers = frappe.get_all(
            "Bowler Score",
            filters={"innings": i.name},
            fields=["*"],
            order_by="creation asc",
        )

        for b in bowlers:
            data.append(
                [
                    b.position,
                    b.player,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    str(b.overs_bowled) + "." + str(b.over_balls_bowled),
                    b.runs_conceded,
                    b.wickets_taken,
                    b.bowling_economy,
                    None,
                    b.name,
                ]
            )

    return data
