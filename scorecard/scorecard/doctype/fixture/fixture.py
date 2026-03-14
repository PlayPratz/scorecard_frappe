# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Fixture(Document):

    def before_save(self):
        match_title = []
        # if(self.team_1 and self.team_2):
        # 	match_title.append(self)

        if self.description:
            match_title.append(self.description)
        # if self.tournament_group:
        #     tournament_group = frappe.get_doc("Tournament Group", self.tournament_group)
        #     match_title.append(tournament_group.group_code)

        if self.match_number:
            match_title.append(f"Match {self.match_number}")

        if self.tournament:
            tournament = frappe.get_value("Tournament", self.tournament, "short_name")
            match_title.append(tournament)

        self.title = ", ".join(match_title)

    # def validate(self):
    # if self.tournament_group:
    #     tournament_group = frappe.get_doc("Tournament Group", self.tournament_group)
    #     valid_teams = list(map(lambda x: x.team, tournament_group.teams))
    #     if self.team_1 not in valid_teams:
    #         frappe.throw("Team 1 must be in the specified Tournament Group!")
    #     if self.team_2 not in valid_teams:
    #         frappe.throw("Team 2 must be in the specified Tournament Group!")

    def on_trash(self):
        match_id_list = frappe.get_list(
            "Match", filters={"fixture": self.name}, pluck="name"
        )
        for m in match_id_list:
            frappe.delete_doc("Match", m)
