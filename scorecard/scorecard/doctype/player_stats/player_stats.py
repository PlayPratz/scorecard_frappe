# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

# import frappe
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
