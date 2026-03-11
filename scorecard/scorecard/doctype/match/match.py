# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Match(Document):

    def validate(self):
        # Ensure toss_winner is one of the participanting teams
        if self.fixture and self.toss_winner:
            fixture = frappe.get_doc("Fixture", self.fixture)
            if (
                self.toss_winner != fixture.team_1
                and self.toss_winner != fixture.team_2
            ):
                frappe.throw("Toss winner must be one of the participating teams!")

        # Ensure victory_margin is not 0 if type is Win
        if (
            self.result_type == "Win by Runs" or self.result_type == "Win by Wickets"
        ) and self.result_margin_of_victory == 0:
            frappe.throw("Margin of victory cannot be 0 in case of Win!")

        # Ensure result_winner is one of the participanting teams
        if self.fixture and self.result_winner:
            fixture = frappe.get_doc("Fixture", self.fixture)
            teams = [fixture.team_1, fixture.team_2]
            if self.result_winner not in teams:
                frappe.throw("Winner must be one of the participating teams!")

    def before_save(self):
        # Derive loser
        if self.fixture and self.result_winner:
            fixture = frappe.get_doc("Fixture", self.fixture)
            if self.result_winner == fixture.team_1:
                self.result_loser = fixture.team_2
            elif self.result_winner == fixture.team_1:
                self.result_loser = fixture.team_2

        # Fix title
        if self.fixture:
            self.title = frappe.get_value("Fixture", self.fixture, "title")
