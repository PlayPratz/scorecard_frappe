# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Tournament(Document):
	
	def valid_teams(self):
		return list(map(lambda x: x.team, self.teams))
