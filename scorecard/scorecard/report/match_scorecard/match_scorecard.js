// Copyright (c) 2026, Pratik Nerurkar and contributors
// For license information, please see license.txt

frappe.query_reports["Match Scorecard"] = {
	filters: [
		{
			"fieldname": "match",
			"label": __("Match"),
			"fieldtype": "Link",
			"options": "Match",
			"reqd": 1,
		},
	],
};
