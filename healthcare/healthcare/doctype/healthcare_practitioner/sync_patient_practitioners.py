import frappe

def sync():
	"""One-time sync: update all Patient Practitioner rows from their linked Healthcare Practitioner."""
	rows = frappe.get_all("Patient Practitioner", fields=["name", "practitioner"])
	updated = 0
	for row in rows:
		if not row.practitioner:
			continue
		practitioner = frappe.db.get_value(
			"Healthcare Practitioner", row.practitioner,
			["practitioner_name", "mobile_phone", "office_phone", "hospital"],
			as_dict=True
		)
		if not practitioner:
			continue
		frappe.db.set_value(
			"Patient Practitioner", row.name,
			{
				"practitioner_name": practitioner.practitioner_name,
				"mobile_phone": practitioner.mobile_phone,
				"office_phone": practitioner.office_phone,
				"hospital": practitioner.hospital,
			},
			update_modified=False,
		)
		updated += 1
	frappe.db.commit()
	print(f"Synced {updated} Patient Practitioner rows")
