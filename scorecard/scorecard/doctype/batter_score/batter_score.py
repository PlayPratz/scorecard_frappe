# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from scorecard.scorecard.doctype.ball.ball import Ball


class BatterScore(Document):

    def process_ball(self, ball: Ball):

        # Update the balls faced by the batter
        self.balls_faced += ball.count_for_batter

        # Update the runs scored by the batter
        self.runs_scored += ball.batter_runs

        # Update the wicket, if any, after ensuring that it's the wicket
        # of the same batter
        if ball.wicket:
            wicket_batter = frappe.get_value("Wicket", ball.wicket, "batter")
            if wicket_batter == self.player:
                self.wicket = ball.wicket

        # Update the boundaries scored by the batter
        if ball.is_boundary:
            if ball.runs_scored == 4:
                self.fours_scored += 1
            elif ball.runs_score == 6:
                self.sixes_scored += 1

        # Save the batter score
        self.save()

    def unprocess_ball(self, ball: Ball):

        # Revert the balls faced by the batter
        self.balls_faced -= ball.count_for_batter

        # Revert the runs scored by the batter
        self.runs_scored -= ball.batter_runs

        # Revert the wicket, if any, after ensuring that it's the wicket
        # of the same batter
        if ball.wicket:
            wicket_batter = frappe.get_value("Wicket", ball.wicket, "batter")
            if wicket_batter == self.player:
                self.wicket = None

        # Revert the boundaries scored by the batter
        if ball.is_boundary:
            if ball.runs_scored == 4:
                self.fours_scored -= 1
            elif ball.runs_score == 6:
                self.sixes_scored -= 1

        # Save the batter score
        self.save()

    def before_save(self):
        # Update not_out
        if self.wicket:
            self.not_out = 0

        # Update the strike rate
        self.batting_strike_rate = self.runs_scored / max(self.balls_faced * 100, 1)

        # Update the title
        innings = frappe.get_value("Innings", self.innings, "title")
        player = frappe.get_value("Player", self.player, "player_name")
        self.title = f"({self.position}) {player} in {innings}"
