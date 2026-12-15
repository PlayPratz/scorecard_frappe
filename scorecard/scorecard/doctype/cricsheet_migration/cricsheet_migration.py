# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from scorecard.cricsheet import add_match
from datetime import datetime


class CricsheetMigration(Document):

    @frappe.whitelist()
    def clear_files(self):
        self.set("files", [])
        self.save()

    @frappe.whitelist()
    def import_files(self):

        files = frappe.get_list(
            "File",
            filters={"attached_to_name": self.name, "file_type": "JSON"},
            fields=["name", "file_name"],
            order_by="creation asc",
        )

        migration_files = []

        # title = "Importing files"

        for index, f in enumerate(files):
            # frappe.publish_progress(
            #     percent=100 * index / len(files),
            #     title=title,
            #     description=f.file_name,
            # )
            migration_files.append(
                {
                    "file": f["name"],
                    "file_name": f["file_name"],
                    "status": "Pending",
                    "fixture": None,
                    "output": None,
                }
            )

        self.set("files", migration_files)

        # frappe.publish_progress(
        #     percent=100,
        #     title=title,
        #     description="Done!",
        # )

        self.save()

    @frappe.whitelist()
    def migrate_files(self):

        title = "Migrating Cricsheet files"

        files = self.get("files")

        for index, f in enumerate(files):

            if f.status == "Successful":
                continue

            f.status = "In Progress"

            frappe.publish_progress(
                percent=max(100 * index, 1) / len(files),
                title=title,
                description=f.file_name,
            )

            # Parse and process file
            file_doc = frappe.get_doc("File", f.file)
            json = frappe.parse_json(file_doc.get_content())
            match = add_match(json["meta"], json["info"], json["innings"])
            match.save()

            # Update values
            f.output = match.name
            f.status = "Successful"

            self.save()

        self.migrated_on = datetime.now()
        self.status = "Successful"
        self.save()

        frappe.publish_progress(
            percent=100,
            title=title,
            description="Done!",
        )
