# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Player(Document):

    def on_trash(self):
        # Delete Player Stats
        player_stats_id_list = frappe.get_list(
            "Player Stats", filters={"player": self.name}, pluck="name"
        )
        for ps in player_stats_id_list:
            frappe.delete_doc("Player Stats", ps)
