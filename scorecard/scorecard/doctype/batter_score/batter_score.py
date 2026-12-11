# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from scorecard.scorecard.doctype.ball.ball import Ball


class BatterScore(Document):

    def process_ball(self, ball: Ball):

        # Update the balls faced by the batter
        self.balls_faced += ball.count_for_batter

        # Update the runs scored by the batter
        self.runs_scored += ball.batter_runs

        # Update the wicket, if any, after ensuring that it's the wicket
        # of the same batter
        if ball.wicket:
            wicket_batter = frappe.get_value("Wicket", ball.wicket, "batter")
            if wicket_batter == self.player:
                self.wicket = ball.wicket

        # Update the boundaries scored by the batter
        if ball.boundary:
            if ball.runs_scored == 4:
                self.fours_scored += 1
            elif ball.runs_scored == 6:
                self.sixes_scored += 1

        # Save the batter score
        self.save()

        # Update career stats
        self.update_batter_stats(ball)

    def unprocess_ball(self, ball: Ball):

        # Revert the balls faced by the batter
        self.balls_faced -= ball.count_for_batter

        # Revert the runs scored by the batter
        self.runs_scored -= ball.batter_runs

        # Revert the wicket, if any, after ensuring that it's the wicket
        # of the same batter
        if ball.wicket:
            wicket_batter = frappe.get_value("Wicket", ball.wicket, "batter")
            if wicket_batter == self.player:
                self.wicket = None

        # Revert the boundaries scored by the batter
        if ball.boundary:
            if ball.runs_scored == 4:
                self.fours_scored -= 1
            elif ball.runs_scored == 6:
                self.sixes_scored -= 1

        # Save the batter score
        self.save()

        # Revert career stats
        self.revert_batter_stats(ball)

    def update_batter_stats(self, ball: Ball):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        batter_stats = PlayerStats.get_for(self.player, self.classification)
        batter_stats.process_ball_for_batter(ball)

    def revert_batter_stats(self, ball: Ball):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        batter_stats = PlayerStats.get_for(self.player, self.classification)
        batter_stats.unprocess_ball_for_batter(ball)

    def before_insert(self):
        # Update innings count in career
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        player_stats = PlayerStats.get_for(self.player, self.classification)
        player_stats.innings_played += 1
        player_stats.save()

    def after_delete(self):
        # Revert innings count in career
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        player_stats = PlayerStats.get_for(self.player, self.classification)
        player_stats.innings_played = max(player_stats.innings_played - 1, 0)
        player_stats.save()

    def before_save(self):
        # Update not_out
        if self.wicket:
            self.not_out = 0
        else:
            self.not_out = 1

        # Update the strike rate
        self.batting_strike_rate = 100 * self.runs_scored / max(self.balls_faced, 1)

        # Update the title
        innings = frappe.get_value("Innings", self.innings, "title")
        player = frappe.get_value("Player", self.player, "short_name")
        self.title = f"({self.position}) {player} in {innings}"

    def on_trash(self):
        from scorecard.scorecard.doctype.player_stats.player_stats import PlayerStats

        batter_stats = PlayerStats.get_for(self.player, self.classification)
        if batter_stats.hs_batter_score == self.name:
            batter_stats.hs_batter_score = None
            batter_stats.save()


@frappe.whitelist()
def refresh(*args, **kwargs):
    refresh_score(frappe.parse_json(kwargs["doc"])["name"])


def refresh_score(name):
    frappe.get_doc("Batter Score", name).save()
