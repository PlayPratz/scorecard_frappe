# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from scorecard.scorecard.doctype.ball.ball import Ball


class Innings(Document):

    # @property
    # def striker_score(self):
    #     if self.striker_slot == 1:
    #         return self.batter_1_score
    #     elif self.striker_slot == 2:
    #         return self.batter_2_score
    #     return None

    @property
    def balls_left(self):
        return self.over_limit * self.balls_per_over - self.balls_bowled

    @property
    def runs_required(self):
        if not self.target or self.target == 0:
            return -1
        elif self.target <= self.runs_scored:
            return 0
        else:
            return self.target - self.runs_scored

    def process_ball(self, ball: Ball):

        # Update the runs
        self.runs += ball.total_runs
        # if ball.batter_runs % 2 == 1:
        #     self.swap_strike()

        # Update the wickets
        if ball.wicket:
            self.wickets += 1

        # Update the balls bowled
        self.balls_bowled += ball.count_for_bowler

        # Update bowling extras
        if ball.bowling_extra == "No Ball":
            self.extras_no_balls += ball.bowling_extra_runs
        elif ball.bowling_extra == "Wide":
            self.extras_wides += ball.bowling_extra_runs

        # Update batting extras
        if ball.batting_extra == "Bye":
            self.extras_byes += ball.runs_scored
        elif ball.batting_extra == "Leg Bye":
            self.extras_leg_byes += ball.runs_scored

        self.save()

    def unprocess_ball(self, ball: Ball):

        # Revert the runs
        self.runs -= ball.total_runs
        # if ball.batter_runs % 2 == 1:
        #     self.swap_strike()

        # Revert the wickets
        if ball.wicket:
            self.wickets -= 1

        # Revert the balls bowled
        self.balls_bowled -= ball.count_for_bowler

        # Revert bowling extras
        if ball.bowling_extra == "No Ball":
            self.extras_no_balls -= ball.bowling_extra_runs
        elif ball.bowling_extra == "Wide":
            self.extras_wides -= ball.bowling_extra_runs

        # Revert batting extras
        if ball.batting_extra == "Bye":
            self.extras_byes -= ball.runs_scored
        elif ball.batting_extra == "Leg Bye":
            self.extras_leg_byes -= ball.runs_scored

        self.save()

    def before_save(self):
        # Set innings title
        match = frappe.get_doc("Match", self.match)
        self.title = f"Innings {self.innings_number}, {match.get_title()}"

        # Convert striker_slot to int
        self.striker_slot = int(self.striker_slot)

        # Set striker
        if self.striker_slot == 2:
            self.striker_score = self.batter_2_score
        else:
            self.striker_score = self.batter_1_score

        self.overs_bowled = self.balls_bowled // self.balls_per_over
        self.over_balls_bowled = self.balls_bowled % self.balls_per_over

    def swap_strike(self):
        self.striker_slot = (self.striker_slot + 1) % 2
