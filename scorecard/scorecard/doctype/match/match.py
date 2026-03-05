# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Match(Document):

	def validate(self):
		# Toss winner should be one of the teams
		if self.toss_winner:
			if self.toss_winner != self.team_1 and self.toss_winner != self.team_2:
				frappe.throw("Toss winner must be one of the participating teams!")

