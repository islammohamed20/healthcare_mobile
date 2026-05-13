# -*- coding: utf-8 -*-
# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document

class PatientPrescription(Document):
	def validate(self):
		# Auto-calculate days remaining for next follow up
		if self.next_follow_up_date:
			today = frappe.utils.getdate(frappe.utils.today())
			follow_up = frappe.utils.getdate(self.next_follow_up_date)
			self.days_remaining = max(0, frappe.utils.date_diff(follow_up, today))
			self.days_remaining_html = f"<div>{self.days_remaining}</div>"
		else:
			self.days_remaining = 0
			self.days_remaining_html = "<div>-</div>"

		# Auto-fill practitioner_name when practitioner is selected
		if self.practitioner and not self.practitioner_name:
			practitioner_name = frappe.db.get_value("Healthcare Practitioner", self.practitioner, "practitioner_name")
			if practitioner_name:
				self.practitioner_name = practitioner_name
		
		# Auto-fill patient_name when patient is selected
		if self.patient and not self.patient_name:
			patient_name = frappe.db.get_value("Patient", self.patient, "patient_name")
			if patient_name:
				self.patient_name = patient_name
		
		# Auto-fill drug_code for each drug prescription
		for row in self.get("drug_prescription", []):
			if row.medication and not row.drug_code:
				linked_item = frappe.db.get_value("Medication Linked Item",
					{"parent": row.medication},
					"item"
				)
				if linked_item:
					row.drug_code = linked_item
					row.drug_name = frappe.db.get_value("Item", linked_item, "item_name")
