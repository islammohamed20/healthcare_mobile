import frappe
from frappe.model.document import Document

class RequestforMedicine(Document):
	def autoname(self):
		"""Generate name based on patient"""
		if self.patient:
			patient_name = frappe.db.get_value("Patient", self.patient, "patient_name")
			if patient_name:
				# Use patient name as prefix with timestamp
				import time
				timestamp = str(int(time.time()))[-6:]
				self.name = f"{patient_name}-{timestamp}"
		else:
			self.name = "REQ-" + frappe.generate_hash("", 6)

	def validate(self):
		self.check_restricted_medicines()
		self.calculate_total()
		self.update_delivery_address_from_manual()

	def check_restricted_medicines(self):
		"""Check if patient has restricted medicines and prevent addition"""
		if not self.patient:
			return

		# Get patient's restricted medicines from Patient Medication Alert
		patient_alerts = frappe.db.get_list("Patient Medication Alert",
			filters={"patient": self.patient},
			fields=["medication", "medication_name", "reason"]
		)

		if not patient_alerts:
			return

		restricted_medications = {alert.medication: alert.reason for alert in patient_alerts}
		items_to_remove = []

		for item in self.items:
			if item.medicine in restricted_medications:
				reason = restricted_medications[item.medicine]
				msg = f"الدواء {item.medicine_name or item.medicine} محظور للمريض بسبب: {reason}"
				frappe.msgprint(msg, title="دواء محظور", indicator="red")
				items_to_remove.append(item)

		# Remove restricted items
		for item in items_to_remove:
			self.remove(item)

		if items_to_remove:
			frappe.throw("تم إزالة الأدوية المحظورة من القائمة")

	def calculate_total(self):
		"""Calculate total amount from items"""
		total = 0
		for item in self.items:
			if item.price and item.quantity:
				item.amount = item.price * item.quantity
				total += item.amount
			elif item.amount:
				total += item.amount
		self.total_amount = total

	def on_update_after_submit(self):
		"""Handle updates after submission"""
		pass

	def update_delivery_address_from_manual(self):
		"""Convert manual address to geolocation if it contains coordinates"""
		import re
		import json
		
		if not self.manual_delivery_address:
			return
		
		# Check if input is coordinates (lat, lng)
		coords_pattern = r'^(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)$'
		coords_match = re.match(coords_pattern, self.manual_delivery_address.strip())
		
		if coords_match:
			lat = float(coords_match.group(1))
			lng = float(coords_match.group(2))
			
			# Validate coordinates
			if -90 <= lat <= 90 and -180 <= lng <= 180:
				geojson = {
					"type": "FeatureCollection",
					"features": [{
						"type": "Feature",
						"properties": {},
						"geometry": {
							"type": "Point",
							"coordinates": [lng, lat]  # GeoJSON uses [longitude, latitude]
						}
					}]
				}
				
				self.delivery_address = json.dumps(geojson)

@frappe.whitelist()
def make_sales_invoice(source_name):
	"""Create a Sales Invoice from Request for Medicine"""
	request = frappe.get_doc("Request for Medicine", source_name)

	si = frappe.new_doc("Sales Invoice")
	si.patient = request.patient
	si.patient_name = request.patient_name
	si.customer = frappe.db.get_value("Patient", request.patient, "customer") or request.patient_name

	# Get default income account from company settings
	default_income_account = frappe.db.get_value("Company", si.company, "default_income_account")
	
	for item in request.items:
		# Get Item details including UOM
		item_details = frappe.db.get_value("Item", item.medicine, ["stock_uom", "description"])
		
		# Get income account from Item Default for the company
		income_account = frappe.db.get_value(
			"Item Default",
			{"parent": item.medicine, "company": si.company},
			"income_account"
		) or default_income_account
		
		si.append("items", {
			"item_code": item.medicine,
			"item_name": item.medicine_name or item.medicine,
			"qty": item.quantity,
			"uom": item_details[0] if item_details and item_details[0] else "Nos",
			"rate": item.price,
			"amount": item.amount,
			"description": item_details[1] if item_details and item_details[1] else "",
			"income_account": income_account
		})

	return si
