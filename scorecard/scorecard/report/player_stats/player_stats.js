// Copyright (c) 2026, Pratik Nerurkar and contributors
// For license information, please see license.txt

frappe.query_reports["Player Stats"] = {
	filters: [
		{
			"fieldname": "player",
			"label": __("Player"),
			"fieldtype": "Link",
			"options": "Player",
			"reqd": 0,
		},
		{
			"fieldname": "classification",
			"label": __("Classification"),
			"fieldtype": "Link",
			"options": "Classification",
			"reqd": 0,
		},

	],
};
