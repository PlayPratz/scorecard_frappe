// Copyright (c) 2026, Pratik Nerurkar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Player", {
    refresh(frm) {
        frm.add_custom_button(__('Show Stats'), function () {
            // Open the scorecard for the match
            frappe.set_route("query-report", "Player Stats", { player: frm.doc.name });
        });
    }
});
