# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Result(Document):
	
	def validate(self):
		# Ensure victory_margin is not 0 if type is Win
		if (self.type == "Win by Runs" or self.type == "Win by Wickets") and self.victory_margin == 0:
			frappe.throw("Margin of victory cannot be 0 in case of Win!")

		# Ensure a winner and loser is selected if the type is Win
		# if (self.type == "Win by Runs" or self.type == "Win by Wickets") 

		# Ensure both winner and loser are selected
		if self.winner == self.loser:
			frappe.throw("Winner and loser must be different!")

		# Ensure both winner and loser are participants of the match
		if self.winner or self.loser:
			match = frappe.get_doc("Match", self.match)
			teams = [match.team_1, match.team_2]
			if self.winner not in teams:
				frappe.throw("Winner must be a participant of the match!")
			if self.loser not in teams:
				frappe.throw("Loser must be a participant of the match!")

