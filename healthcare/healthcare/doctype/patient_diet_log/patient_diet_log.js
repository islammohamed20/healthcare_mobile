frappe.ui.form.on('Patient Diet Log', {
	refresh: function(frm) {
		if (!frm.is_new() && frm.doc.vital_signs_reference) {
			frm.add_custom_button(__('View Vital Signs'), function() {
				frappe.set_route('Form', 'Vital Signs', frm.doc.vital_signs_reference);
			});
		}

		if (!frm.is_new()) {
			frm.add_custom_button(__('Patient Diet History'), function() {
				frappe.set_route('List', 'Patient Diet Log', {
					'patient': frm.doc.patient
				});
			}, __('View'));
		}

		if (frm.doc.entry_mode === 'Simple') {
			frm.page.add_inner_button(__('Calculate Estimated Calories'), function() {
				calculate_calories(frm);
			});
		}

		set_entry_mode_help(frm);
		set_simple_mode_visibility(frm);
	},

	entry_mode: function(frm) {
		set_entry_mode_help(frm);
		set_simple_mode_visibility(frm);
		frm.refresh();
	},

	quick_notes: function(frm) {
		// Auto-calculate calories after 2 seconds of inactivity
		if (frm.doc.entry_mode === 'Simple' && frm.doc.quick_notes) {
			clearTimeout(frm.calories_timeout);
			frm.calories_timeout = setTimeout(function() {
				calculate_calories(frm);
			}, 2000);
		}
	},

	onload: function(frm) {
		if (frm.is_new() && !frm.doc.patient && frappe.route_options && frappe.route_options.patient) {
			frm.set_value('patient', frappe.route_options.patient);
		}
	}
});

function calculate_calories(frm) {
	if (!frm.doc.quick_notes) {
		frappe.show_alert({
			message: __('Please enter what you ate first.'),
			indicator: 'orange'
		});
		return;
	}

	frappe.call({
		method: 'healthcare.healthcare.doctype.patient_diet_log.patient_diet_log.calculate_estimated_calories',
		args: {
			quick_notes: frm.doc.quick_notes
		},
		callback: function(r) {
			if (!r.exc) {
				frm.set_value('estimated_calories', r.message);
				frm.set_value('total_calories', r.message);

				let matched_message = r.message > 0
					? __('Estimated calories: {0} kcal. Add missing food items to the Food Item master for better accuracy.', [r.message])
					: __('No matching food items found. Add foods to Food Item master or switch to Detailed Mode.');

				frappe.show_alert({
					message: matched_message,
					indicator: r.message > 0 ? 'green' : 'orange'
				});
			}
		}
	});
}

function set_entry_mode_help(frm) {
	if (frm.doc.entry_mode === 'Simple') {
		frm.set_df_property('quick_notes', 'description', 
			__('Simply describe what you ate today in your own words. Example: Breakfast - Eggs and bread, Lunch - Chicken and rice, Dinner - Salad'));
	} else if (frm.doc.entry_mode === 'Detailed') {
		frm.set_df_property('meals', 'description', 
			__('Add each meal with details. You can track calories and macros for better analysis.'));
	}
}

function set_simple_mode_visibility(frm) {
	var is_simple = frm.doc.entry_mode === 'Simple';
	frm.set_df_property('quick_notes', 'hidden', !is_simple);
	frm.set_df_property('estimated_calories', 'hidden', !is_simple);
}
