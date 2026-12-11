// Copyright (c) 2026, Pratik Nerurkar and contributors
// For license information, please see license.txt

frappe.query_reports["Player Stats"] = {
	filters: [
		{
			"fieldname": "classification",
			"label": __("Classification"),
			"fieldtype": "Link",
			"options": "Classification",
			"reqd": 0,
		},
	],
};
