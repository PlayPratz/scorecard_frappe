# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class TournamentPhase(Document):

    def before_save(self):
        tournament = frappe.get_doc("Tournament", self.tournament)
        self.title = f"{self.phase_name}, {tournament.get_title()}"

    def generate_fixtures(self):
        group_map = {}
        for group in self.groups:
            group_map[group.group_code] = []
