# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Ball(Document):

    @property
    def count_for_batter(self):
        if self.bowling_extra != "Wide":
            return 1
        else:
            return 0

    @property
    def is_legal(self):
        return not self.bowling_extra

    @property
    def count_for_bowler(self):
        if self.is_legal:
            return 1
        else:
            return 0

    @property
    def total_runs(self):
        # The app's user interface ensures that the runs selected
        # by the user are
        return self.batter_runs + self.batting_extra_runs + self.bowling_extra_runs

    @property
    def bowler_runs(self):
        if not self.batting_extra:
            # If there is no batting extra, all the runs scored on the ball
            # are debited against the bowler
            return self.total_runs
        else:
            # In case of a batting extra, only the bowling extra runs
            # are debited against the bowler
            return self.bowling_extra_runs

    @property
    def batter_runs(self):
        if self.batting_extra or self.bowling_extra == "Wide":
            # In either case, the batter cannot score runs
            return 0
        else:
            return self.runs_scored

    @property
    def batting_extra_runs(self):
        if self.batting_extra:
            return self.runs_scored
        else:
            return 0

    @property
    def bowling_extra_runs(self):
        if self.bowling_extra == "No Ball":
            return frappe.get_value("Match", self.match, "no_ball_penalty")
        elif self.bowling_extra == "Wide":
            return self.runs_scored + frappe.get_value(
                "Match", self.match, "wide_penalty"
            )
        else:
            return 0

    @property
    def classification(self):
        return frappe.get_value("Innings", self.innings, "classification")

    def before_save(self):
        # Update over and ball indexes
        over = frappe.get_doc("Over", self.over)
        self.over_index = over.over_number - 1
        if self.is_legal:
            self.ball_index = over.balls_bowled + 1
        else:
            self.ball_index = over.balls_bowled

        # Update runs_at and wickets_at
        runs_before = frappe.get_value("Innings", self.innings, "runs")
        self.runs_at = runs_before + self.total_runs

        wickets_before = frappe.get_value("Innings", self.innings, "wickets")
        if self.wicket:
            self.wickets_at = wickets_before + 1
        else:
            self.wickets_at = wickets_before

        # Update title
        bowler = frappe.get_value("Player", self.bowler, "short_name")
        batter = frappe.get_value("Player", self.batter, "short_name")
        self.title = f"{self.over_index}.{self.ball_index}, {bowler} to {batter}"

        # Set non-striker
        # innings = frappe.get_doc("Innings", self.innings)
        # if innings.striker_slot == 2:
        #     self.non_striker = innings.striker

    def on_submit(self):
        # This is where the magic happens
        self.update_bowler_score()
        self.update_batter_score()
        self.update_over_score()
        self.update_innings_score()
        self.update_wicket()

        self.update_bowler_stats()
        self.update_batter_stats()

    def on_cancel(self):
        # This is where the black magic happens
        self.revert_bowler_score()
        self.revert_batter_score()
        self.revert_over_score()
        self.revert_innings_score()
        # self.revert_wicket()

        self.revert_bowler_stats()
        self.revert_batter_stats()

    def update_bowler_score(self):
        bowler_score = frappe.get_doc("Bowler Score", self.bowler_score)
        bowler_score.process_ball(self)

    def revert_bowler_score(self):
        bowler_score = frappe.get_doc("Bowler Score", self.bowler_score)
        bowler_score.unprocess_ball(self)

    def update_batter_score(self):
        batter_score = frappe.get_doc("Batter Score", self.batter_score)
        batter_score.process_ball(self)

    def revert_batter_score(self):
        batter_score = frappe.get_doc("Batter Score", self.batter_score)
        batter_score.unprocess_ball(self)

    def update_bowler_stats(self):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        bowler_stats = PlayerStats.get_for(self.bowler, self.classification)
        bowler_stats.process_ball_for_bowler(self)

    def revert_bowler_stats(self):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        bowler_stats = PlayerStats.get_for(self.bowler, self.classification)
        bowler_stats.unprocess_ball_for_bowler(self)

    def update_batter_stats(self):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        batter_stats = PlayerStats.get_for(self.batter, self.classification)
        batter_stats.process_ball_for_batter(self)

    def revert_batter_stats(self):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        batter_stats = PlayerStats.get_for(self.batter, self.classification)
        batter_stats.unprocess_ball_for_batter(self)

    def update_over_score(self):
        over = frappe.get_doc("Over", self.over)
        over.process_ball(self)

    def revert_over_score(self):
        over = frappe.get_doc("Over", self.over)
        over.unprocess_ball(self)

    def update_innings_score(self):
        innings = frappe.get_doc("Innings", self.innings)
        innings.process_ball(self)

    def revert_innings_score(self):
        innings = frappe.get_doc("Innings", self.innings)
        innings.unprocess_ball(self)

    def update_wicket(self):
        if not self.wicket:
            return

        wicket = frappe.get_doc("Wicket", self.wicket)
        wicket.runs_at = self.runs_at
        wicket.wickets_at = self.wickets_at
        wicket.save()
