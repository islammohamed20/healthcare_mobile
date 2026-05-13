import frappe

def test_sync():
	"""Test that saving a Healthcare Practitioner updates linked Patient Practitioner rows."""
	# Get a practitioner that has linked Patient Practitioner rows
	practitioners = frappe.get_all("Patient Practitioner", fields=["practitioner"], distinct=True)
	if not practitioners:
		print("No Patient Practitioner rows found")
		return

	practitioner_name = practitioners[0].practitioner
	print(f"Testing with practitioner: {practitioner_name}")

	# Get current hospital in Patient Practitioner
	pp_rows = frappe.get_all("Patient Practitioner", 
		filters={"practitioner": practitioner_name}, 
		fields=["name", "hospital"])
	print(f"Current PP rows: {pp_rows}")

	# Get current hospital in Healthcare Practitioner
	hp_hospital = frappe.db.get_value("Healthcare Practitioner", practitioner_name, "hospital")
	print(f"HP hospital: {hp_hospital}")

	# Now save the Healthcare Practitioner (this should trigger on_update)
	doc = frappe.get_doc("Healthcare Practitioner", practitioner_name)
	doc.save(ignore_permissions=True)

	# Check if Patient Practitioner rows were updated
	pp_rows_after = frappe.get_all("Patient Practitioner", 
		filters={"practitioner": practitioner_name}, 
		fields=["name", "hospital"])
	print(f"PP rows after save: {pp_rows_after}")

	# Compare
	for row in pp_rows_after:
		if row.hospital != hp_hospital:
			print(f"MISMATCH: row {row.name} hospital='{row.hospital}' vs HP hospital='{hp_hospital}'")
		else:
			print(f"OK: row {row.name} hospital='{row.hospital}' matches HP")

if __name__ == "__main__":
	test_sync()
