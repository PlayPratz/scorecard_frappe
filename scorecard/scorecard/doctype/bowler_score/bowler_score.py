# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class BowlerScore(Document):

    def before_save(self):
        # Update the overs bowled by the bowler
        self.overs_bowled = self.balls_bowled // self.balls_per_over
        self.over_balls_bowled = self.balls_bowled % self.balls_per_over

        # Update the economy
        self.bowling_economy = (
            self.runs_conceded / self.balls_bowled * self.balls_per_over
        )

        # Update the title
        innings = frappe.get_value("Innings", self.innings, "title")
        player = frappe.get_value("Player", self.player, "player_name")
        self.title = f"{player} in {innings}"

    def increment(self):
        self.over_balls_bowled += 1
        if self.over_balls_bowled == self.balls_per_over:
            self.overs_bowled += 1
            self.over_balls_bowled = 0
        self.save()

    def decrement(self):
        self.over_balls_bowled -= 1
        if self.over_balls_bowled == -1:
            self.overs_bowled -= 1
            self.over_balls_bowled = self.balls_per_over - 1
        self.save()
