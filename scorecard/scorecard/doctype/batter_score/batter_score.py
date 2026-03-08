# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class BatterScore(Document):
    def before_save(self):

        # Update not_out
        if self.wicket:
            self.not_out = 0

        # Update the strike rate
        self.batting_strike_rate = self.runs_scored / self.balls_faced * 100

        # Update the title
        innings = frappe.get_value("Innings", self.innings, "title")
        player = frappe.get_value("Player", self.player, "player_name")
        self.title = f"({self.position}) {player} in {innings}"
