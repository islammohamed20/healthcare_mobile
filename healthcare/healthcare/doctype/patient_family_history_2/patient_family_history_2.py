# Copyright (c) 2026, earthians Health Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class PatientFamilyHistory2(Document):
	def before_validate(self):
		self.preserve_owner()

	def validate(self):
		self.preserve_owner()

	def preserve_owner(self):
		previous_doc = self.get_doc_before_save()
		if previous_doc and previous_doc.owner:
			self.owner = previous_doc.owner
