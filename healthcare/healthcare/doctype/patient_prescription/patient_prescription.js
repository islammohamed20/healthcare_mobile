frappe.ui.form.on('Patient Prescription', {
	refresh(frm) {
		frm.trigger('update_days_remaining_html');
		frm.trigger('update_practitioner_name');

		frm.set_query('drug_code', 'drug_prescription', function(doc, cdt, cdn) {
			let row = frappe.get_doc(cdt, cdn);
			let filters = { is_stock_item: 1 };
			if (row.medication) {
				filters.medication = row.medication;
			}
			return {
				query: 'healthcare.healthcare.doctype.patient_encounter.patient_encounter.get_medications_query',
				filters: filters
			};
		});
	},

	practitioner(frm) {
		frm.trigger('update_practitioner_name');
	},

	update_practitioner_name(frm) {
		if (!frm.doc.practitioner) {
			if (frm.doc.practitioner_name) {
				frm.set_value('practitioner_name', '');
			}
			return;
		}

		frappe.db.get_value('Healthcare Practitioner', frm.doc.practitioner, 'practitioner_name')
			.then((r) => {
				const name = r && r.message ? r.message.practitioner_name : '';
				if (name && frm.doc.practitioner_name !== name) {
					frm.set_value('practitioner_name', name);
				}
			});
	},

	next_follow_up_date(frm) {
		frm.trigger('update_days_remaining_html');
	},

	update_days_remaining_html(frm) {
		let html = '<div>Days Remaining: -</div>';

		if (frm.doc.next_follow_up_date) {
			const today = frappe.datetime.get_today();
			const diff = frappe.datetime.get_diff(frm.doc.next_follow_up_date, today);
			const days = Math.max(0, diff);

			html = `<div>Days Remaining: ${days}</div>`;

			// keep numeric field in sync when editing in UI
			if (frm.doc.days_remaining !== days) {
				frm.set_value('days_remaining', days);
			}
		} else {
			// keep numeric field in sync when editing in UI
			if (frm.doc.days_remaining !== 0) {
				frm.set_value('days_remaining', 0);
			}
		}

		frm.set_df_property('days_remaining_html', 'options', html);
		frm.refresh_field('days_remaining_html');
	},
});


frappe.ui.form.on('Drug Prescription', {
	medication(frm, cdt, cdn) {
		// Match Patient Encounter behavior: set drug_code automatically if medication links to exactly one item
		let child = locals[cdt][cdn];
		if (!child.medication) {
			return;
		}

		frappe.call({
			method: 'healthcare.healthcare.doctype.patient_encounter.patient_encounter.get_medications',
			freeze: true,
			args: {
				medication: child.medication
			},
			callback: function(r) {
				if (r && !r.exc && r.message) {
					let data = r.message;
					if (data.length === 1 && data[0].item) {
						frappe.model.set_value(cdt, cdn, 'drug_code', data[0].item);
						frappe.db.get_value('Item', data[0].item, 'item_name').then((res) => {
							const item_name = res && res.message ? res.message.item_name : '';
							if (item_name) {
								frappe.model.set_value(cdt, cdn, 'drug_name', item_name);
							}
						});
					} else {
						frappe.model.set_value(cdt, cdn, 'drug_code', '');
					}
				}
			}
		});
	},
});
