# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Ball(Document):

	@property
	def is_counted_for_batter(self):
		return self.bowling_extra != "Wide"
	
	@property
	def is_counted_for_bowler(self):
		return self.bowling_extra == ""

	@property
	def total_runs(self):
		return self.runs_scored + self.bowling_extra_runs()
	
	@property
	def bowler_runs(self):
		if(self.batting_extra == ""):
			return self.runs_scored + self.bowling_extra_runs()
		else:
			return self.bowling_extra_runs()
		
	@property
	def batter_runs(self):
		if(self.batting_extra == ""):
			return self.runs_scored
		else:
			return 0

	def bowling_extra_runs(self):
		if(self.bowling_extra == "No Ball"):
			match = frappe.get_doc("Match", self.match)
			return match.no_ball_penalty
		elif(self.bowling_extra == "Wide"):
			match = frappe.get_doc("Match", self.match)
			return self.runs_scored + match.wide_penalty
		else:
			return 0
		
	# def after_insert(self):

		# Update innings score
		# innings = frappe.get_doc("Innings", self.innings)
		# innings.runs += self.total_runs
		# if(self.is_counted_for_bowler):
		# 	innings.increment()
		# innings.save()

		# # Update batter score
		# batter_score = frappe.get_doc("Batter Score", self.batter_score)
		# batter_score.runs_scored += self.batter_runs
		# if(self.is_counted_for_batter):
		# 	batter_score.balls_faced += 1
		# batter_score.save()

		# # Update bowler score
		# bowler_score = frappe.get_doc("Bowler Score", self.bowler_score)
		# bowler_score.runs_conceded += self.bowler_runs
		# if(self.is_counted_for_bowler):
		# 	bowler_score.increment()
		# # if wicket
		# bowler_score.save()

		# Update batter career
		# player_batter = frappe.get_doc("Player", self.batter)
		# if not player_batter.runs_scored:
		# 	player_batter.runs_scored = 0
		# player_batter.runs_scored += self.batter_runs
		# if(self.is_counted_for_batter):
		# 	if not player_batter.balls_faced:
		# 		player_batter.balls_faced = 0
		# 	batter_score.balls_faced += 1
		# player_batter.save()

		# Update bowler career
		# player_bowler = frappe.get_doc("Player", self.bowler)
		# if not player_bowler.runs_conceded:
		# 	player_bowler.runs_conceded = 0
		# player_bowler.runs_conceded += self.bowler_runs
		# if(self.is_counted_for_bowler):
		# 	if not player_bowler.balls_bowled:
		# 		player_bowler.balls_bowled = 0
		# 	player_bowler.balls_bowled += 1
		# # if wicket
		# player_bowler.save()


	
	# def on_trash(self):
	# 	innings = frappe.get_doc("Innings", self.innings)
	# 	innings.runs -= self.total_runs
	# 	if(self.is_counted_for_bowler):
	# 		innings.decrement()
	# 	innings.save()

	# 	batter_score = frappe.get_doc("Batter Score", self.batter_score)
	# 	batter_score.runs_scored -= self.batter_runs
	# 	if(self.is_counted_for_batter):
	# 		batter_score.balls_faced -= 1
	# 	batter_score.save()

	# 	bowler_score = frappe.get_doc("Bowler Score", self.bowler_score)
	# 	bowler_score.runs_conceded -= self.bowler_runs
	# 	if(self.is_counted_for_bowler):
	# 		bowler_score.decrement()
	# 	# if wicket
	# 	bowler_score.save()

		
		


	


