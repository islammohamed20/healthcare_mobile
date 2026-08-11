// Copyright (c) 2016, ESS LLP and contributors
// For license information, please see license.txt
{% include 'healthcare/regional/india/abdm/js/patient.js' %}

frappe.ui.form.on('Patient', {
	refresh: function (frm) {
		frm.set_query('patient', 'patient_relation', function () {
			return {
				filters: [
					['Patient', 'name', '!=', frm.doc.name]
				]
			};
		});
		frm.set_query('customer_group', {'is_group': 0});
		frm.set_query('default_price_list', { 'selling': 1});

		if (frappe.defaults.get_default('patient_name_by') != 'Naming Series') {
			frm.toggle_display('naming_series', false);
		} else {
			erpnext.toggle_naming_series();
		}

		if (frappe.defaults.get_default('collect_registration_fee') && frm.doc.status == 'Disabled') {
			frm.add_custom_button(__('Invoice Patient Registration'), function () {
				invoice_registration(frm);
			});
		}

		if (frm.doc.patient_name && frappe.user.has_role('Physician')) {
			frm.add_custom_button(__('Patient Progress'), function() {
				frappe.route_options = {'patient': frm.doc.name};
				frappe.set_route('patient-progress');
			}, __('View'));

			frm.add_custom_button(__('Patient History'), function() {
				frappe.route_options = {'patient': frm.doc.name};
				frappe.set_route('patient_history');
			}, __('View'));
		}

		frappe.dynamic_link = {doc: frm.doc, fieldname: 'name', doctype: 'Patient'};
		frm.toggle_display(['address_html', 'contact_html'], !frm.is_new());

		if (!frm.is_new()) {
			if ((frappe.user.has_role('Nursing User') || frappe.user.has_role('Physician'))) {
				frm.add_custom_button(__('Medical Record'), function () {
					create_medical_record(frm);
				}, __('Create'));
				frm.toggle_enable(['customer'], 0);
			}
			update_family_history_alert(frm);
			frappe.contacts.render_address_and_contact(frm);
			erpnext.utils.set_party_dashboard_indicators(frm);
		} else {
			frappe.contacts.clear_address_and_contact(frm);
		}
	},

	before_save: function(frm) {
		// Preserve owner field for existing Patient Family History rows
		if (frm.doc.patient_family_history && frm.doc.patient_family_history.length > 0) {
			frm.doc.patient_family_history.forEach(function(row) {
				if (row.name && row.__owner_backup) {
					row.owner = row.__owner_backup;
				}
			});
		}
	},

	onload: function (frm) {
		if (frm.doc.dob) {
			$(frm.fields_dict['age_html'].wrapper).html(`${__('AGE')} : ${get_age(frm.doc.dob)}`);
		} else {
			$(frm.fields_dict['age_html'].wrapper).html('');
		}
		
		// Backup owner for existing Patient Family History rows
		if (!frm.is_new() && frm.doc.patient_family_history) {
			frm.doc.patient_family_history.forEach(function(row) {
				if (row.name && row.owner) {
					row.__owner_backup = row.owner;
				}
			});
		}
	}
	,
	patient_family_history_add: function (frm) {
		update_family_history_alert(frm);
	},
	patient_family_history_remove: function (frm) {
		update_family_history_alert(frm);
	}
});

frappe.ui.form.on('Patient Family History', {
	family_member: function (frm) {
		update_family_history_alert(frm);
	},
	disease: function (frm) {
		update_family_history_alert(frm);
	},
	relationship_side: function (frm) {
		update_family_history_alert(frm);
	},
	status: function (frm) {
		update_family_history_alert(frm);
	}
});

frappe.ui.form.on('Patient', 'dob', function(frm) {
	if (frm.doc.dob) {
		let today = new Date();
		let birthDate = new Date(frm.doc.dob);
		if (today < birthDate) {
			frappe.msgprint(__('Please select a valid Date'));
			frappe.model.set_value(frm.doctype,frm.docname, 'dob', '');
		} else {
			let age_str = get_age(frm.doc.dob);
			$(frm.fields_dict['age_html'].wrapper).html(`${__('AGE')} : ${age_str}`);
		}
	} else {
		$(frm.fields_dict['age_html'].wrapper).html('');
	}
});

frappe.ui.form.on('Patient Relation', {
	patient_relation_add: function(frm){
		frm.fields_dict['patient_relation'].grid.get_field('patient').get_query = function(doc){
			let patient_list = [];
			if(!doc.__islocal) patient_list.push(doc.name);
			$.each(doc.patient_relation, function(idx, val){
				if (val.patient) patient_list.push(val.patient);
			});
			return { filters: [['Patient', 'name', 'not in', patient_list]] };
		};
	}
});

frappe.ui.form.on('Patient Practitioner', {
	practitioner: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.practitioner) {
			frappe.call({
				method: 'frappe.client.get_value',
				args: {
					doctype: 'Healthcare Practitioner',
					filters: { name: row.practitioner },
					fieldname: ['practitioner_name', 'mobile_phone', 'office_phone', 'hospital']
				},
				callback: function(r) {
					if (r.message) {
						frappe.model.set_value(cdt, cdn, 'practitioner_name', r.message.practitioner_name);
						frappe.model.set_value(cdt, cdn, 'mobile_phone', r.message.mobile_phone);
						frappe.model.set_value(cdt, cdn, 'office_phone', r.message.office_phone);
						frappe.model.set_value(cdt, cdn, 'hospital', r.message.hospital);
					}
				}
			});
		}
	}
});

let create_medical_record = function (frm) {
	frappe.route_options = {
		'patient': frm.doc.name,
		'status': 'Open',
		'reference_doctype': 'Patient Medical Record',
		'reference_owner': frm.doc.owner
	};
	frappe.new_doc('Patient Medical Record');
};

let update_family_history_alert = function (frm) {
	if (!frm || !frm.doc || !Array.isArray(frm.doc.patient_family_history)) {
		return;
	}

	// Clear previous alerts
	frm.dashboard.set_headline('');

	// Get all unique diseases from family history
	const diseases = [];
	frm.doc.patient_family_history.forEach((row) => {
		if (row && row.disease) {
			// Avoid duplicates
			if (!diseases.includes(row.disease)) {
				diseases.push(row.disease);
			}
		}
	});

	// If there are diseases, show alerts
	if (diseases.length > 0) {
		let headline_messages = [];
		
		diseases.forEach((disease, index) => {
			const alert_message = __('يوجد تاريخ عائلي لـ {0} — يُنصح بمتابعة دورية', [disease]);
			headline_messages.push(`<span class="text-warning">${alert_message}</span>`);
			
			// Show popup alert with delay for each disease
			setTimeout(() => {
				frappe.show_alert({
					message: alert_message,
					indicator: 'orange'
				}, 5);
			}, index * 500); // 500ms delay between each alert
		});

		// Set dashboard headline with all diseases
		if (headline_messages.length > 0) {
			frm.dashboard.set_headline(headline_messages.join('<br>'));
		}
	}
};

let get_age = function (birth) {
	let birth_moment = moment(birth);
	let current_moment = moment(Date());
	let diff = moment.duration(current_moment.diff(birth_moment));
	return `${diff.years()} ${__('Year(s)')} ${diff.months()} ${__('Month(s)')} ${diff.days()} ${__('Day(s)')}`
};

let create_vital_signs = function (frm) {
	if (!frm.doc.name) {
		frappe.throw(__('Please save the patient first'));
	}
	frappe.route_options = {
		'patient': frm.doc.name,
	};
	frappe.new_doc('Vital Signs');
};

let create_encounter = function (frm) {
	if (!frm.doc.name) {
		frappe.throw(__('Please save the patient first'));
	}
	frappe.route_options = {
		'patient': frm.doc.name,
	};
	frappe.new_doc('Patient Encounter');
};

let invoice_registration = function (frm) {
	frappe.call({
		doc: frm.doc,
		method: 'invoice_patient_registration',
		callback: function(data) {
			if (!data.exc) {
				if (data.message) {
					var doc = frappe.model.sync(data.message);
					frappe.set_route("Form", doc[0].doctype, doc[0].name);
				}
			}
		}
	});
};
