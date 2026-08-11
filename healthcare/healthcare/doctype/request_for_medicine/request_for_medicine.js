// Copyright (c) 2026, earthians Health Informatics Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.ui.form.on("Request Medicine Item", {
	medicine(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (row.medicine) {
			frappe.db.get_value("Item", row.medicine, ["item_name", "item_code"])
				.then(r => {
					if (r && r.message) {
						frappe.model.set_value(cdt, cdn, "medicine_name", r.message.item_name || "");
						frappe.model.set_value(cdt, cdn, "medicine_code", r.message.item_code || "");
					}
				});

			// Fetch price from Item Price list
			frappe.call({
				method: "frappe.client.get_list",
				args: {
					doctype: "Item Price",
					filters: { item_code: row.medicine, selling: 1 },
					fields: ["price_list_rate", "price_list"],
					order_by: "modified desc",
					limit: 1
				},
				callback(r) {
					if (r.message && r.message.length > 0) {
						frappe.model.set_value(cdt, cdn, "price", r.message[0].price_list_rate);
					}
				}
			});
		}
	},
	price(frm, cdt, cdn) {
		calculate_amount(cdt, cdn);
	},
	quantity(frm, cdt, cdn) {
		calculate_amount(cdt, cdn);
	}
});

function calculate_amount(cdt, cdn) {
	const row = locals[cdt][cdn];
	if (row.price && row.quantity) {
		frappe.model.set_value(cdt, cdn, "amount", row.price * row.quantity);
	}
}

frappe.ui.form.on("Request for Medicine", {
	refresh(frm) {
		if (!frm.is_new() && frm.doc.status !== "تم الدفع") {
			frm.add_custom_button(__("Sales Invoice"), function() {
				show_invoice_preview(frm);
			}, __("Create"));
		}
	},
	
	manual_delivery_address(frm) {
		if (frm.doc.manual_delivery_address) {
			geocode_address(frm, frm.doc.manual_delivery_address);
		}
	}
});

function show_invoice_preview(frm) {
	let items_html = "";
	
	// Build items table HTML
	frm.doc.items.forEach(item => {
		items_html += `
			<tr>
				<td>${item.medicine_name || item.medicine}</td>
				<td class="text-right">${item.quantity}</td>
				<td class="text-right">${item.price}</td>
				<td class="text-right">${item.amount}</td>
			</tr>
		`;
	});

	let dialog = new frappe.ui.Dialog({
		title: __("Invoice Preview"),
		size: 'large',
		fields: [
			{
				fieldtype: 'HTML',
				fieldname: 'preview_html'
			}
		],
		primary_action_label: __("Create Invoice"),
		primary_action(values) {
			frappe.call({
				method: "healthcare.healthcare.doctype.request_for_medicine.request_for_medicine.make_sales_invoice",
				args: { source_name: frm.doc.name },
				callback(r) {
					if (r.message) {
						const doc = frappe.model.sync(r.message)[0];
						frappe.set_route("Form", "Sales Invoice", doc.name);
						dialog.hide();
					}
				}
			});
		}
	});

	// Set the HTML content
	let html = `
		<div class="invoice-preview">
			<div class="row">
				<div class="col-md-6">
					<h5>Patient: ${frm.doc.patient_name}</h5>
					<p><strong>Date:</strong> ${frappe.datetime.get_today()}</p>
				</div>
				<div class="col-md-6 text-right">
					<h4>Invoice Preview</h4>
				</div>
			</div>
			<hr>
			<table class="table table-bordered">
				<thead>
					<tr>
						<th>Medicine</th>
						<th class="text-right">Qty</th>
						<th class="text-right">Price</th>
						<th class="text-right">Amount</th>
					</tr>
				</thead>
				<tbody>
					${items_html}
				</tbody>
				<tfoot>
					<tr>
						<th colspan="3" class="text-right">Total:</th>
						<th class="text-right">${frm.doc.total_amount}</th>
					</tr>
				</tfoot>
			</table>
		</div>
	`;

	dialog.fields_dict.preview_html.$wrapper.html(html);
	dialog.show();
}

function geocode_address(frm, address) {
	// Check if input is coordinates (lat, lng)
	const coordsPattern = /^(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)$/;
	const coordsMatch = address.trim().match(coordsPattern);
	
	if (coordsMatch) {
		// Direct coordinates input
		const lat = parseFloat(coordsMatch[1]);
		const lng = parseFloat(coordsMatch[2]);
		
		// Validate coordinates
		if (lat < -90 || lat > 90 || lng < -180 || lng > 180) {
			frappe.show_alert({
				message: __("Invalid coordinates. Latitude must be between -90 and 90, Longitude between -180 and 180."),
				indicator: "red"
			});
			return;
		}
		
		const geojson = {
			type: "FeatureCollection",
			features: [{
				type: "Feature",
				properties: {},
				geometry: {
					type: "Point",
					coordinates: [lng, lat]  // GeoJSON uses [longitude, latitude]
				}
			}]
		};
		
		// Set the value and refresh the field
		frm.set_value("delivery_address", JSON.stringify(geojson)).then(() => {
			setTimeout(() => {
				frm.refresh_field("delivery_address");
			}, 300);
		});
		
		frappe.show_alert({
			message: __(`Coordinates set: ${lat}, ${lng}`),
			indicator: "green"
		});
		return;
	}
	
	// Otherwise, geocode the address using OpenStreetMap
	const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(address)}&format=json&limit=1`;
	
	frappe.show_alert({
		message: __("Searching for location..."),
		indicator: "blue"
	});
	
	fetch(url)
		.then(response => response.json())
		.then(data => {
			if (data && data.length > 0) {
				const location = data[0];
				const geojson = {
					type: "FeatureCollection",
					features: [{
						type: "Feature",
						properties: {},
						geometry: {
							type: "Point",
							coordinates: [parseFloat(location.lon), parseFloat(location.lat)]
						}
					}]
				};
				
				frm.set_value("delivery_address", JSON.stringify(geojson));
				
				frappe.show_alert({
					message: __("Location found on map!"),
					indicator: "green"
				});
			} else {
				frappe.show_alert({
					message: __("Could not find location. Please try a more specific address."),
					indicator: "orange"
				});
			}
		})
		.catch(error => {
			console.error("Geocoding error:", error);
			frappe.show_alert({
				message: __("Error finding location. Please check your internet connection."),
				indicator: "red"
			});
		});
}
