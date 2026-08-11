frappe.ui.form.on('Patient Meal Entry', {
	quick_description: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (!row.meal_time) {
			frappe.model.set_value(cdt, cdn, 'meal_time', frappe.datetime.now_time());
		}
	}
});
