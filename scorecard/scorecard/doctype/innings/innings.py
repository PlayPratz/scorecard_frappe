# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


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

    def swap_strike(self):
        self.striker_slot = (self.striker_slot + 1) % 2

    def increment(self):
        self.over_balls_bowled += 1
        if self.over_balls_bowled == self.balls_per_over:
            self.overs_bowled += 1
            self.over_balls_bowled = 0

    def decrement(self):
        self.over_balls_bowled -= 1
        if self.over_balls_bowled == -1:
            self.overs_bowled -= 1
            self.over_balls_bowled = self.balls_per_over - 1
