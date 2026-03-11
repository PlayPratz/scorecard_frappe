# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from scorecard.scorecard.doctype.ball.ball import Ball


class Over(Document):

    def process_ball(self, ball: Ball):
        if ball.is_legal:
            self.balls_bowled += 1

        self.bowler_runs += ball.bowler_runs
        self.total_runs += ball.total_runs

        self.save()

    def before_save(self):
        # Assign over index number
        self.over_index = self.over_number - 1

        # Check for maiden
        self.is_maiden = (
            self.balls_bowled == self.balls_per_over
            and len(self.bowlers) == 1
            and self.bowler_runs == 0
        )

        # Set title
        innings = frappe.get_doc("Innings", self.innings)
        self.title = f"Over {self.over_number}, {innings.get_title()}"
