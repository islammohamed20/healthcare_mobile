import frappe
from frappe import _


def execute(filters=None):
	columns = get_columns()
	data = get_data(filters)
	chart = get_chart_data(data, filters)
	return columns, data, None, chart


def get_columns():
	return [
		{
			"fieldname": "log_date",
			"label": _("Date"),
			"fieldtype": "Date",
			"width": 100,
		},
		{
			"fieldname": "patient",
			"label": _("Patient"),
			"fieldtype": "Link",
			"options": "Patient",
			"width": 120,
		},
		{
			"fieldname": "patient_name",
			"label": _("Patient Name"),
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "weight_kg",
			"label": _("Weight (kg)"),
			"fieldtype": "Float",
			"width": 100,
		},
		{
			"fieldname": "entry_mode",
			"label": _("Mode"),
			"fieldtype": "Data",
			"width": 80,
		},
		{
			"fieldname": "total_meals",
			"label": _("Meals"),
			"fieldtype": "Int",
			"width": 70,
		},
		{
			"fieldname": "total_calories",
			"label": _("Calories"),
			"fieldtype": "Float",
			"width": 100,
		},
		{
			"fieldname": "total_protein",
			"label": _("Protein (g)"),
			"fieldtype": "Float",
			"width": 100,
		},
		{
			"fieldname": "water_intake_liters",
			"label": _("Water (L)"),
			"fieldtype": "Float",
			"width": 90,
		},
		{
			"fieldname": "exercise_minutes",
			"label": _("Exercise (min)"),
			"fieldtype": "Int",
			"width": 110,
		},
		{
			"fieldname": "sleep_hours",
			"label": _("Sleep (hrs)"),
			"fieldtype": "Float",
			"width": 100,
		},
		{
			"fieldname": "mood",
			"label": _("Mood"),
			"fieldtype": "Data",
			"width": 100,
		},
		{
			"fieldname": "energy_level",
			"label": _("Energy"),
			"fieldtype": "Data",
			"width": 100,
		},
	]


def get_data(filters):
	conditions = get_conditions(filters)
	
	data = frappe.db.sql(
		f"""
		SELECT
			log_date,
			patient,
			patient_name,
			weight_kg,
			entry_mode,
			total_meals,
			total_calories,
			total_protein,
			water_intake_liters,
			exercise_minutes,
			sleep_hours,
			mood,
			energy_level
		FROM
			`tabPatient Diet Log`
		WHERE
			docstatus = 1
			{conditions}
		ORDER BY
			log_date DESC, patient
	""",
		filters,
		as_dict=1,
	)
	
	return data


def get_conditions(filters):
	conditions = ""
	
	if filters.get("patient"):
		conditions += " AND patient = %(patient)s"
	
	if filters.get("from_date"):
		conditions += " AND log_date >= %(from_date)s"
	
	if filters.get("to_date"):
		conditions += " AND log_date <= %(to_date)s"
	
	return conditions


def get_chart_data(data, filters):
	if not data or not filters.get("patient"):
		return None
	
	labels = []
	weight_data = []
	calories_data = []
	
	for row in reversed(data):
		labels.append(str(row.log_date))
		weight_data.append(row.weight_kg or 0)
		calories_data.append(row.total_calories or 0)
	
	chart = {
		"data": {
			"labels": labels,
			"datasets": [
				{"name": _("Weight (kg)"), "values": weight_data},
				{"name": _("Calories"), "values": calories_data, "chartType": "bar"},
			],
		},
		"type": "axis-mixed",
		"height": 300,
		"colors": ["#7575ff", "#ffa00a"],
	}
	
	return chart
