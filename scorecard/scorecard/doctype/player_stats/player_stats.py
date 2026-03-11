# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from scorecard.scorecard.doctype.ball.ball import Ball


class PlayerStats(Document):

    def process_ball_for_bowler(self, ball: Ball):
        # Update the balls bowled by the bowler
        self.balls_bowled += ball.count_for_bowler

        # Update the runs conceded by the bowler
        self.runs_conceded += ball.bowler_runs

        # Update the count of wickets
        if ball.wicket:
            wicket_bowler = frappe.get_value("Wicket", ball.wicket, "bowler")
            if wicket_bowler == self.player:
                self.wickets_taken += 1

        # Update the extras
        if ball.bowling_extra == "No Ball":
            self.no_balls_bowled += 1
        elif ball.bowling_extra == "Wide":
            self.wides_bowled += ball.bowling_extra_runs

        # Update the BBI
        current_wickets_taken = frappe.get_value(
            "Bowler Score", ball.bowler_score, "wickets_taken"
        )
        if current_wickets_taken > self.wickets_taken:
            self.bbi_bowler_score = ball.bowler_score

        self.save()

    def unprocess_ball_for_bowler(self, ball: Ball):
        # Revert the balls bowled by the bowler
        self.balls_bowled -= ball.count_for_bowler

        # Revert the runs conceded by the bowler
        self.runs_conceded -= ball.bowler_runs

        # Revert the count of wickets
        if ball.wicket:
            wicket_bowler = frappe.get_value("Wicket", ball.wicket, "bowler")
            if wicket_bowler == self.player:
                self.wickets_taken += 1

        # Revert the extras
        if ball.bowling_extra == "No Ball":
            self.no_balls_bowled -= 1
        elif ball.bowling_extra == "Wide":
            self.wides_bowled -= ball.bowling_extra_runs

        # Update the BBI
        # current_wickets_taken = frappe.get_value(
        #     "Bowler Score", ball.bowler_score, "wickets_taken"
        # )
        # if current_wickets_taken > self.wickets_taken:
        #     self.bbi_bowler_score = ball.bowler_score

        self.save()

    def process_ball_for_batter(self, ball: Ball):
        # Update the balls faced by the batter
        self.balls_faced += ball.count_for_batter

        # Update the runs scored by the batter
        self.runs_scored += ball.batter_runs

        # Update the outs after ensuring that it's the wicket
        # of the same batter
        if ball.wicket:
            wicket_batter = frappe.get_value("Wicket", ball.wicket, "batter")
            if wicket_batter == self.player:
                self.outs += 1

        # Update the boundaries scored by the batter
        if ball.is_boundary:
            if ball.runs_scored == 4:
                self.fours_scored += 1
            elif ball.runs_score == 6:
                self.sixes_scored += 1

        #  Update the high score
        current_runs_scored = frappe.get_value(
            "Batter Score", ball.batter_score, "runs_scored"
        )
        if current_runs_scored > self.hs_runs_scored:
            self.hs_batter_score = ball.batter_score

        self.save()

    def unprocess_ball_for_batter(self, ball: Ball):
        # Revert the balls faced by the batter
        self.balls_faced -= ball.count_for_batter

        # Revert the runs scored by the batter
        self.runs_scored -= ball.batter_runs

        # Update the outs after ensuring that it's the wicket
        # of the same batter
        if ball.wicket:
            wicket_batter = frappe.get_value("Wicket", ball.wicket, "batter")
            if wicket_batter == self.player:
                self.outs -= 1

        # Update the boundaries scored by the batter
        if ball.is_boundary:
            if ball.runs_scored == 4:
                self.fours_scored -= 1
            elif ball.runs_score == 6:
                self.sixes_scored -= 1

        # Update the high score
        # current_runs_scored = frappe.get_value(
        #     "Batter Score", ball.batter_score, "runs_scored"
        # )
        # if current_runs_scored > self.hs_runs_scored:
        #     self.hs_batter_score = ball.batter_score

        self.save()

    def before_save(self):

        # Update the overs bowled by the bowler
        self.overs_bowled = self.balls_bowled // 6
        self.over_balls_bowled = self.balls_bowled % 6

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

        # Update title
        player = frappe.get_value("Player", self.player, "short_name")
        self.title = f"{player} in {self.classification}"

    @staticmethod
    def get_for(player_id, classification):
        player_stats_list = frappe.get_list(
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
