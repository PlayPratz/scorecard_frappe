# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from scorecard.scorecard.doctype.ball.ball import Ball


class Over(Document):

    def process_ball(self, ball: Ball):
        # Update ball count
        if ball.is_legal:
            self.balls_bowled += 1

        # Update runs
        self.bowler_runs += ball.bowler_runs
        self.total_runs += ball.total_runs

        # Update bowlers
        if not any(b.bowler == ball.bowler for b in self.bowlers):
            self.append("bowlers", {"bowler": ball.bowler})

        self.save()

    def unprocess_ball(self, ball: Ball):
        # Revert ball count
        if ball.is_legal:
            self.balls_bowled -= 1

        # Revert runs
        self.bowler_runs -= ball.bowler_runs
        self.total_runs -= ball.total_runs

        # Revert bowlers
        # self.cleanup_bowlers()

        self.save()

    def cleanup_bowlers(self):
        cleanup_bowler_map = {}
        to_delete = []
        for b in self.bowlers:
            if b.bowler in cleanup_bowler_map:
                to_delete.append(b)
            else:
                cleanup_bowler_map[b.bowler] = 1

        for d in to_delete:
            self.remove(d)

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
