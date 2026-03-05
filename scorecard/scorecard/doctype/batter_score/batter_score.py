# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class BatterScore(Document):
	def before_save(self):
		innings = frappe.get_doc("Innings", self.innings)
		player = frappe.get_doc("Player", self.player)
		self.title = f"({self.position}) {player.player_name} in {innings.get_title()}"