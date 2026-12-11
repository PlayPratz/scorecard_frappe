# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from scorecard.scorecard.doctype.ball.ball import Ball


class BowlerScore(Document):

    def process_ball(self, ball: Ball):
        # Update the balls bowled by the bowler
        self.balls_bowled += ball.count_for_bowler

        # Update the runs conceded by the bowler
        self.runs_conceded += ball.bowler_runs

        # Update the count of wickets
        if ball.wicket:
            wicket_bowler = frappe.get_value("Wicket", ball.wicket, "bowler")
            if wicket_bowler == self.player:
                self.wickets_taken += 1

        # Update the count of bowling extras
        if ball.bowling_extra == "No Ball":
            self.no_balls_bowled += 1
        elif ball.bowling_extra == "Wide":
            # All runs scored on a wide are counted as a wide
            self.wides_bowled += ball.bowling_extra_runs

        self.save()

        # Update career stats
        self.update_bowler_stats(ball)

    def unprocess_ball(self, ball: Ball):
        # Revert the balls bowled by the bowler
        self.balls_bowled -= ball.count_for_bowler

        # Revert the runs conceded by the bowler
        self.runs_conceded -= ball.bowler_runs

        # Revert the count of wickets
        if ball.wicket:
            wicket_bowler = frappe.get_value("Wicket", ball.wicket, "bowler")
            if wicket_bowler == self.player:
                self.wickets_taken -= 1

        # Revert the count of bowling extras
        if ball.bowling_extra == "No Ball":
            self.no_balls_bowled -= 1
        elif ball.bowling_extra == "Wide":
            # All runs scored on a wide are counted as a wide
            self.wides_bowled -= ball.bowling_extra_runs

        self.save()

        # Revert career stats
        self.revert_bowler_stats(ball)

    def update_bowler_stats(self, ball: Ball):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        bowler_stats = PlayerStats.get_for(self.player, self.classification)
        bowler_stats.process_ball_for_bowler(ball)

    def revert_bowler_stats(self, ball: Ball):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        bowler_stats = PlayerStats.get_for(self.player, self.classification)
        bowler_stats.unprocess_ball_for_bowler(ball)

    def before_save(self):
        # Update the overs bowled by the bowler
        self.overs_bowled = self.balls_bowled // self.balls_per_over
        self.over_balls_bowled = self.balls_bowled % self.balls_per_over

        # Update the economy
        self.bowling_economy = (
            self.balls_per_over * self.runs_conceded / max(self.balls_bowled, 1)
        )

        # Update the title
        innings = frappe.get_value("Innings", self.innings, "title")
        player = frappe.get_value("Player", self.player, "short_name")
        self.title = f"{player} in {innings}"

    def on_trash(self):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        bowler_stats = PlayerStats.get_for(self.player, self.classification)
        if bowler_stats.bbi_bowler_score == self.name:
            bowler_stats.bbi_bowler_score = None
            bowler_stats.save()


@frappe.whitelist()
def refresh(*args, **kwargs):
    return refresh_score(frappe.parse_json(kwargs["doc"])["name"])


def refresh_score(name):
    frappe.get_doc("Bowler Score", name).save()
