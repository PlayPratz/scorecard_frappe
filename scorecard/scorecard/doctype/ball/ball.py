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
            # are counted against the bowler
            return self.total_runs
        else:
            # In case of a batting extra, only the bowling extra runs
            # are counted against the bowler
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
            match = frappe.get_doc("Match", self.match)
            return match.no_ball_penalty
        elif self.bowling_extra == "Wide":
            match = frappe.get_doc("Match", self.match)
            return self.runs_scored + match.wide_penalty
        else:
            return 0

    def before_save(self):
        # Update over and ball indexes
        over = frappe.get_doc("Over", self.over)
        self.over_index = over.over_number - 1
        if self.is_legal:
            self.ball_index = over.balls_bowled + 1
        else:
            self.ball_index = over.balls_bowled

            # Update title
        bowler = frappe.get_doc("Player", self.bowler)
        batter = frappe.get_doc("Player", self.batter)
        self.title = f"{self.over_index}.{self.ball_index}, {bowler.short_name} to {batter.short_name}"

        # Set non-striker
        # innings = frappe.get_doc("Innings", self.innings)
        # if innings.striker_slot == 2:
        #     self.non_striker = innings.striker

    def on_submit(self):
        # This is where the magic happens
        self.update_batter_score()
        self.update_bowler_score()
        self.update_over_ball_count()

        self.update_batter_stats()

    def update_batter_score(self):
        batter_score = frappe.get_doc("Batter Score", self.batter_score)

        # Update the balls faced by the batter
        batter_score.balls_faced += self.count_for_batter

        # Update the runs scored by the batter
        batter_score.runs_scored += self.batter_runs

        # Update the wicket, if any, after ensuring that it's the wicket
        # of the same batter
        if self.wicket and self.wicket.batter == batter_score.player:
            batter_score.wicket = self.wicket

        # Save the batter score
        batter_score.save()

    def update_batter_stats(self):
        batter_score = frappe.get_doc("Batter Score", self.batter_score)
        batter_stats_list = frappe.db.get_list(
            "Player Stats",
            filters={
                "player": self.batter,
                "classification": batter_score.classification,
            },
            fields=["name"],
        )

        if not batter_stats_list:
            # List is empty, i.e., no such Player Stats object exists
            batter_stats = frappe.new_doc("Player Stats")
            batter_stats.player = self.batter
            batter_stats.classification = batter_score.classification
            batter_stats.insert()

        else:
            # List is not empty; fetch stats object
            batter_stats = frappe.get_doc("Player Stats", batter_stats_list[0])

        # Update the balls faced by the batter
        batter_stats.balls_faced += self.count_for_batter

        # Update the runs scored by the batter
        batter_stats.runs_scored += self.batter_runs

        # Update the outs after ensuring that it's the wicket
        # of the same batter
        if self.wicket and self.wicket.batter == batter_stats.player:
            batter_stats.outs += 1

        # Save the batter score
        if self.is_boundary:
            if self.runs_scored == 4:
                batter_stats.fours_scored += 1
            elif self.runs_score == 6:
                batter_stats.sixes_scored += 1

        if batter_score.runs_scored > batter_stats.hs_runs_scored:
            batter_stats.hs_runs_scored = batter_score.runs_scored
            batter_stats.hs_balls_faced = batter_score.balls_faced
            batter_stats.hs_not_out = batter_score.not_out

        batter_stats.save()

    def update_bowler_score(self):
        bowler_score = frappe.get_doc("Bowler Score", self.bowler_score)

        # Update the balls bowled by the bowler
        bowler_score.balls_bowled += self.count_for_bowler

        # Update the overs bowled by the bowler
        bowler_score.overs_bowled = (
            bowler_score.balls_bowled // bowler_score.balls_per_over
        )
        bowler_score.over_balls_bowled = (
            bowler_score.balls_bowled % bowler_score.balls_per_over
        )

        # Update the runs conceded by the bowler
        bowler_score.runs_conceded += self.bowler_runs

        # Update the count of wickets
        if self.wicket and self.wicket.bowler == bowler_score.player:
            bowler_score.wickets_taken += 1

        bowler_score.save()

    def update_over_ball_count(self):
        if not self.is_legal:
            return

        over = frappe.get_doc("Over", self.over)
        over.balls_bowled += 1
        over.save()
