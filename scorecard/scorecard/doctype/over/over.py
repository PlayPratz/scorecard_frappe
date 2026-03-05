# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Over(Document):
	
	def before_save(self):
		innings = frappe.get_doc("Innings", self.innings)
		self.title = f"Over {self.over_number}, Innings {innings.get_title()}"
