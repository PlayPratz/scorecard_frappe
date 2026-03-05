# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class TournamentGroup(Document):

	def validate(self):
		tournament = frappe.get_doc("Tournament", self.tournament)
		valid_teams = tournament.valid_teams()
		for team_item in self.teams:
			if team_item.team not in valid_teams:
				team = frappe.get_doc("Team", team_item.team) 
				frappe.throw(f"All teams must be a part of the tournament! (team: {team.team_name})")

	
	def before_save(self):
		phase = frappe.get_doc("Tournament Phase", self.tournament_phase)
		self.title = f"Group {self.group_code}, {phase.get_title()}"
