# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats


class Ball(Document):

    @property
    def count_for_batter(self):
        if self.bowling_extra != "Wide":
            return 1
        else:
            return 0

    @property
    def is_legal(self):
        return self.bowling_extra == ""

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
        return self.runs_scored + self.bowling_extra_runs

    @property
    def bowler_runs(self):
        if self.batting_extra == "":
            # If there is no batting extra, all the runs scored on the ball
            # are debited against the bowler
            return self.total_runs
        else:
            # In case of a batting extra, only the bowling extra runs
            # are debited against the bowler
            return self.bowling_extra_runs

    @property
    def batter_runs(self):
        if self.batting_extra == "":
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
        self.update_batter_score()
        self.update_bowler_score()
        self.update_over_ball_count()
        self.update_innings_score()
        self.update_wicket()

        self.update_bowler_stats()
        self.update_batter_stats()

    def update_batter_score(self):
        batter_score = frappe.get_doc("Batter Score", self.batter_score)

        # Update the balls faced by the batter
        batter_score.balls_faced += self.count_for_batter

        # Update the runs scored by the batter
        batter_score.runs_scored += self.batter_runs

        # Update the wicket, if any, after ensuring that it's the wicket
        # of the same batter
        if self.wicket:
            wicket_batter = frappe.get_value("Wicket", self.wicket, "batter")
            if wicket_batter == batter_score.player:
                batter_score.wicket = self.wicket

        # Update the boundaries scored by the batter
        if self.is_boundary:
            if self.runs_scored == 4:
                batter_score.fours_scored += 1
            elif self.runs_score == 6:
                batter_score.sixes_scored += 1

        # Save the batter score
        batter_score.save()

    def update_batter_stats(self):
        batter_stats = PlayerStats.get_for(self.batter, self.classification)

        # Update the balls faced by the batter
        batter_stats.balls_faced += self.count_for_batter

        # Update the runs scored by the batter
        batter_stats.runs_scored += self.batter_runs

        # Update the outs after ensuring that it's the wicket
        # of the same batter
        if self.wicket:
            wicket_batter = frappe.get_value("Wicket", self.wicket, "batter")
            if wicket_batter == batter_stats.player:
                batter_stats.outs += 1

        # Update the boundaries scored by the batter
        if self.is_boundary:
            if self.runs_scored == 4:
                batter_stats.fours_scored += 1
            elif self.runs_score == 6:
                batter_stats.sixes_scored += 1

        current_runs_scored = frappe.get_value(
            "Batter Score", self.batter_score, "runs_scored"
        )
        if current_runs_scored > batter_stats.hs_runs_scored:
            batter_stats.hs_batter_score = self.batter_score

        batter_stats.save()

    def update_bowler_score(self):
        bowler_score = frappe.get_doc("Bowler Score", self.bowler_score)

        # Update the balls bowled by the bowler
        bowler_score.balls_bowled += self.count_for_bowler

        # Update the runs conceded by the bowler
        bowler_score.runs_conceded += self.bowler_runs

        # Update the count of wickets
        if self.wicket:
            wicket_bowler = frappe.get_value("Wicket", self.wicket, "bowler")
            if wicket_bowler == bowler_score.player:
                bowler_score.wickets_taken += 1

        # Update the count of bowling extras
        if self.bowling_extra == "No Ball":
            bowler_score.no_balls_bowled += 1
        elif self.bowling_extra == "Wide":
            # All runs scored on a wide are counted as a wide
            bowler_score.wides_bowled += self.bowling_extra_runs

        bowler_score.save()

    def update_bowler_stats(self):
        bowler_stats = PlayerStats.get_for(self.bowler, self.classification)

        # Update the balls bowled by the bowler
        bowler_stats.balls_bowled += self.count_for_bowler

        # Update the overs bowled by the bowler
        bowler_stats.overs_bowled = bowler_stats.balls_bowled // 6
        bowler_stats.over_balls_bowled = bowler_stats.balls_bowled % 6

        # Update the runs conceded by the bowler
        bowler_stats.runs_conceded += self.bowler_runs

        # Update the count of wickets
        if self.wicket:
            wicket_bowler = frappe.get_value("Wicket", self.wicket, "bowler")
            if wicket_bowler == bowler_stats.player:
                bowler_stats.wickets_taken += 1

        # Update the extras
        if self.bowling_extra == "No Ball":
            bowler_stats.no_balls_bowled += 1
        elif self.bowling_extra == "Wide":
            bowler_stats.wides_bowled += self.bowling_extra_runs

        # Update the BBI
        current_wickets_taken = frappe.get_value(
            "Bowler Score", self.bowler_score, "wickets_taken"
        )
        if current_wickets_taken > bowler_stats.wickets_taken:
            bowler_stats.bbi_bowler_score = self.bowler_score

        bowler_stats.save()

    def update_innings_score(self):
        innings = frappe.get_doc("Innings", self.innings)

        # Update the runs
        innings.runs += self.total_runs
        if self.batter_runs % 2 == 1:
            innings.swap_strike()

        # Update the wickets
        if self.wicket:
            innings.wickets += 1

        # Update the balls bowled
        innings.balls_bowled += self.count_for_bowler

        # Update bowling extras
        if self.bowling_extra == "No Ball":
            innings.extras_no_balls += self.bowling_extra_runs
        elif self.bowling_extra == "Wide":
            innings.extras_wides += self.bowling_extra_runs

        # Update batting extras
        if self.batting_extra == "Bye":
            innings.extras_byes += self.runs_scored
        elif self.batting_extra == "Leg Bye":
            innings.extras_leg_byes += self.runs_scored

        innings.save()

    def update_wicket(self):
        if not self.wicket:
            return

        wicket = frappe.get_doc("Wicket", self.wicket)
        wicket.runs_at = frappe.get_value("Innings", self.innings, "runs")
        wicket.wickets_at = frappe.get_value("Innings", self.innings, "wickets")

        wicket.save()

    def update_over_ball_count(self):
        if not self.is_legal:
            return

        over = frappe.get_doc("Over", self.over)
        over.balls_bowled += 1
        over.save()
