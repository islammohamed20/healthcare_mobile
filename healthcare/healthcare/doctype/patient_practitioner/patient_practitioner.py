# -*- coding: utf-8 -*-
# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt

from __future__ import unicode_literals
from frappe.model.document import Document
import frappe


class PatientPractitioner(Document):
	def validate(self):
		if not self.practitioner:
			return

		practitioner = frappe.get_cached_doc("Healthcare Practitioner", self.practitioner)
		self.practitioner_name = practitioner.practitioner_name
		self.mobile_phone = practitioner.mobile_phone
		self.office_phone = practitioner.office_phone
		self.hospital = practitioner.hospital
