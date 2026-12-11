# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe

# import datetime

# All code in this file is a REST handler for the mobile app


@frappe.whitelist(methods=["POST"])
def create_fixture():
    return "Work in Progress"


@frappe.whitelist(methods=["PUT"])
def update_ball(ball):
    return "Work in Progress"


@frappe.whitelist(methods=["GET"])
def get_fixtures():
    fixtures = frappe.get_list("Fixture", filters={"tournament": None}, fields="*")
    return fixtures
