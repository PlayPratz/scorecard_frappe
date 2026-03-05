# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Innings(Document):

	@property
	def striker_score(self):
		if(self.striker_slot == 1):
			return self.batter_1_score
		elif(self.striker_slot == 2):
			return self.batter_2_score
		return None

	def before_save(self):
		# Set innings title
		match = frappe.get_doc("Match", self.match)
		self.title = f"Innings {self.innings_number}, {match.get_title()}"

	def increment(self):
		self.over_balls_bowled += 1
		if(self.over_balls_bowled == self.balls_per_over):
			self.overs_bowled += 1
			self.over_balls_bowled = 0
		self.save()

	def decrement(self):
		self.over_balls_bowled -= 1
		if(self.over_balls_bowled == -1):
			self.overs_bowled -= 1
			self.over_balls_bowled = self.balls_per_over - 1
		self.save()

