# -*- coding: utf-8 -*-
# Copyright (c) 2015, ESS LLP and contributors
# For license information, please see license.txt


import frappe
from frappe.model.document import Document


class DrugPrescription(Document):
	def validate(self):
		# Auto-fetch drug_code from medication linked items
		if self.medication and not self.drug_code:
			linked_item = frappe.db.get_value("Medication Linked Item",
				{"parent": self.medication},
				"item"
			)
			if linked_item:
				self.drug_code = linked_item
				self.drug_name = frappe.db.get_value("Item", linked_item, "item_name")
	
	def on_change(self):
		# Auto-fetch drug_code from medication linked items
		if self.medication and not self.drug_code:
			linked_item = frappe.db.get_value("Medication Linked Item",
				{"parent": self.medication},
				"item"
			)
			if linked_item:
				self.drug_code = linked_item
				self.drug_name = frappe.db.get_value("Item", linked_item, "item_name")
	
	def autoname(self):
		pass
	
	def set_missing_values(self):
		# Auto-fetch drug_code from medication linked items
		if self.medication and not self.drug_code:
			linked_item = frappe.db.get_value("Medication Linked Item",
				{"parent": self.medication},
				"item"
			)
			if linked_item:
				self.drug_code = linked_item
				self.drug_name = frappe.db.get_value("Item", linked_item, "item_name")

	def get_quantity(self):
		quantity = 0
		dosage = None
		period = None

		if self.dosage:
			dosage = frappe.get_doc("Prescription Dosage", self.dosage)
			for item in dosage.dosage_strength:
				quantity += item.strength
			if self.period and self.interval:
				period = frappe.get_doc("Prescription Duration", self.period)
				if self.interval < period.get_days():
					quantity = quantity * (period.get_days() / self.interval)

		elif self.interval and self.interval_uom and self.period:
			period = frappe.get_doc("Prescription Duration", self.period)
			interval_in = self.interval_uom
			if interval_in == "Day" and self.interval < period.get_days():
				quantity = period.get_days() / self.interval
			elif interval_in == "Hour" and self.interval < period.get_hours():
				quantity = period.get_hours() / self.interval
		if quantity > 0:
			return quantity
		else:
			return 1
