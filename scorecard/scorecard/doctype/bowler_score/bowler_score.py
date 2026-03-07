# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class BowlerScore(Document):

    def before_save(self):
        innings = frappe.get_doc("Innings", self.innings)
        player = frappe.get_doc("Player", self.player)
        self.title = f"{player.player_name} in {innings.get_title()}"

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
