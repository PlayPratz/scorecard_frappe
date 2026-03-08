# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class PlayerStats(Document):

    def before_save(self):
        # Update batting stats
        self.batting_strike_rate = self.runs_scored / max(self.balls_faced, 1) * 100
        self.batting_average = self.runs_scored / max(self.outs, 1)

        # Update bowling stats
        self.bowling_average = self.runs_conceded / max(self.wickets_taken, 1)
        self.bowling_strike_rate = self.balls_bowled / max(self.wickets_taken, 1)
        self.bowling_economy = self.runs_conceded / max(self.balls_bowled, 1) * 6

        # Update batting high score
        if self.hs_batter_score:
            batter_score = frappe.get_doc("Batter Score", self.hs_batter_score)
            self.hs_runs_scored = batter_score.runs_scored
            self.hs_balls_faced = batter_score.balls_faced
            self.hs_not_out = batter_score.not_out

        # Update BBI
        if self.bbi_bowler_score:
            bowler_score = frappe.get_doc("Bowler Score", self.hs_bowler_score)
            self.bbi_wickets_taken = bowler_score.wickets_taken
            self.bbi_runs_conceded = bowler_score.runs_conceded

    @staticmethod
    def get_for(player_id, classification):
        player_stats_list = frappe.db.get_list(
            "Player Stats",
            filters={
                "player": player_id,
                "classification": classification,
            },
            fields=["name"],
        )

        if not player_stats_list:
            # List is empty, i.e., no such Player Stats object exists
            batter_stats = frappe.new_doc("Player Stats")
            batter_stats.player = player_id
            batter_stats.classification = classification
            batter_stats.insert()

        else:
            # List is not empty; fetch stats object
            batter_stats = frappe.get_doc("Player Stats", player_stats_list[0])

        return batter_stats
