// Copyright (c) 2026, Pratik Nerurkar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Match", {
    refresh(frm) {
        frm.add_custom_button(__('Show Scorecard'), function () {
            // Open the scorecard for the match
            frappe.set_route("query-report", "Match Scorecard", { match: frm.doc.name });
        });
    }
});
