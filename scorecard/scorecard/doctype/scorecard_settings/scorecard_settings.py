# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

# import scorecard


class ScorecardSettings(Document):
    pass


@frappe.whitelist()
def refresh_scores(*args, **kwargs):

    batter_scores = frappe.get_all("Batter Score", pluck="name")
    bowler_scores = frappe.get_all("Bowler Score", pluck="name")

    title = "Refresh Scores"

    total = len(batter_scores) + len(bowler_scores)

    # Refresh batter scores
    for index, bs in enumerate(batter_scores):
        frappe.publish_progress(
            percent=max(100 * (index), 1) / total,
            title=title,
            description="Refreshing Batter Scores, please wait...",
        )
        frappe.call(
            "scorecard.scorecard.doctype.batter_score.batter_score.refresh_score", bs
        )

    # Refresh bowler scores
    for index, bs in enumerate(bowler_scores):
        frappe.publish_progress(
            percent=100 * max((len(batter_scores) + index), 1) / total,
            title=title,
            description="Refreshing Bowler Scores, please wait...",
        )
        frappe.call(
            "scorecard.scorecard.doctype.bowler_score.bowler_score.refresh_score", bs
        )

    frappe.publish_progress(
        percent=100,
        title=title,
        description="Done!",
    )
