# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Over(Document):

	def before_save(self):
		# Assign over index number
		self.over_index = self.over_number - 1

		# Set title
		innings = frappe.get_doc("Innings", self.innings)
		self.title = f"Over {self.over_number}, {innings.get_title()}"
