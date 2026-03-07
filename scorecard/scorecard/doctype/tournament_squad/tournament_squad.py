# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class TournamentSquad(Document):

    def validate(self):
        # Check if the selected team is added to the tournament
        tournament = frappe.get_doc("Tournament", self.tournament)
        valid_teams = tournament.valid_teams()
        if self.team not in valid_teams:
            frappe.throw("Team is not part of tournament!")

        # Check if only one captain is selected
        # Check if all kit numbers are unique
        kit_check = {}
        captains = 0
        for player_item in self.players:
            if player_item.captain:
                captains += 1

            if player_item.kit_number in kit_check:
                frappe.throw("Ensure kit numbers are unique!")
            else:
                kit_check[player_item.kit_number] = 1

        if captains != 1:
            frappe.throw("Select exactly one captain!")

    def before_save(self):
        team = frappe.get_doc("Team", self.team)
        tournament = frappe.get_doc("Tournament", self.tournament)
        self.title = f"{team.get_title()} in {tournament.get_title()}"
