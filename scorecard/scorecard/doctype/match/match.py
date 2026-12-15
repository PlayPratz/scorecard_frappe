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
        ) and self.margin_of_victory == 0:
            frappe.throw("Margin of victory cannot be 0 in case of Win!")

        # Ensure winner is one of the participanting teams
        if self.fixture and self.winner:
            fixture = frappe.get_doc("Fixture", self.fixture)
            teams = [fixture.team_1, fixture.team_2]
            if self.winner not in teams:
                frappe.throw("Winner must be one of the participating teams!")

    def before_save(self):
        # Derive loser
        if self.fixture and self.winner:
            fixture = frappe.get_doc("Fixture", self.fixture)
            if self.winner == fixture.team_1:
                self.loser = fixture.team_2
            elif self.winner == fixture.team_1:
                self.loser = fixture.team_2

        # Fix title
        if self.fixture:
            self.title = frappe.get_value("Fixture", self.fixture, "title")

    def on_update(self):
        if self.has_value_changed("title"):
            innings = frappe.get_all(
                "Innings", filters={"match": self.name}, pluck="name"
            )
            for i in innings:
                inn = frappe.get_doc("Innings", i)
                inn.save()

    def on_trash(self):
        # Delete all innings
        innings_id_list = frappe.get_list(
            "Innings", filters={"match": self.name}, pluck="name"
        )
        for i in innings_id_list:
            frappe.delete_doc("Innings", i)
