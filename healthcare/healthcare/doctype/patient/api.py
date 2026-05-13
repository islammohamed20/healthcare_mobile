import random
import requests
import frappe

def _get_evolution_config():
    cfg = frappe.get_site_config()
    return {
        "base_url": cfg.get("evolution_api_url"),
        "api_key": cfg.get("evolution_api_key"),
        "instance": cfg.get("evolution_instance_name"),
    }

def _normalize_number(mobile):
    mobile = mobile.strip().replace(" ", "").replace("-", "").replace("+", "")
    if mobile.startswith("010") or mobile.startswith("011") or mobile.startswith("012") or mobile.startswith("015"):
        mobile = "20" + mobile[1:]
    return mobile

def _send_whatsapp(number, text):
    cfg = _get_evolution_config()
    if not cfg["base_url"] or not cfg["api_key"] or not cfg["instance"]:
        frappe.throw("Evolution API config missing")
    number = _normalize_number(number)
    url = f'{cfg["base_url"]}/message/sendText/{cfg["instance"]}'
    headers = {"apikey": cfg["api_key"], "Content-Type": "application/json"}
    payload = {"number": number, "text": text}
    res = requests.post(url, json=payload, headers=headers, timeout=15)
    if res.status_code >= 300:
        frappe.throw(res.text)

@frappe.whitelist(allow_guest=True)
def send_otp(mobile, channel="whatsapp", length=6, expiry_minutes=5):
    if not mobile:
        return {"success": False, "message": "mobile required"}

    otp = "".join(random.choice("0123456789") for _ in range(int(length)))
    ttl = int(expiry_minutes) * 60

    cache_key = f"otp:{mobile}"
    frappe.cache().set_value(cache_key, otp, expires_in_sec=ttl)

    msg = f"رمز التحقق الخاص بك هو: {otp}\nصالح لمدة {expiry_minutes} دقائق"
    _send_whatsapp(mobile, msg)

    return {"success": True, "message": "OTP sent"}

@frappe.whitelist(allow_guest=True)
def verify_otp(mobile, otp):
    if not mobile or not otp:
        return {"success": False, "message": "mobile/otp required"}

    cache_key = f"otp:{mobile}"
    stored = frappe.cache().get_value(cache_key)

    if not stored:
        return {"success": False, "message": "OTP expired"}

    if str(stored) != str(otp):
        return {"success": False, "message": "Invalid OTP"}

    frappe.cache().delete_value(cache_key)
    return {"success": True, "message": "OTP verified"}

@frappe.whitelist()
def add_practitioner(patient_email, first_name, last_name, mobile_phone, office_phone, hospital):
    """
    Add a new healthcare practitioner and link it to the patient
    """
    if not patient_email:
        return {"success": False, "message": "patient_email required"}
    
    if not first_name or not last_name:
        return {"success": False, "message": "first_name and last_name required"}
    
    # Get patient
    patient = frappe.db.get_value("Patient", {"email": patient_email}, "name")
    if not patient:
        return {"success": False, "message": "Patient not found"}
    
    # Create healthcare practitioner
    practitioner = frappe.new_doc("Healthcare Practitioner")
    practitioner.first_name = first_name
    practitioner.last_name = last_name
    practitioner.mobile_phone = mobile_phone
    practitioner.office_phone = office_phone
    practitioner.hospital = hospital
    practitioner.status = "Active"
    practitioner.insert()

    patient_doc = frappe.get_doc("Patient", patient)
    patient_doc.append(
        "patient_practitioner",
        {
            "practitioner": practitioner.name,
            "is_active": 1,
        },
    )
    patient_doc.save()
    
    return {
        "success": True,
        "message": "Practitioner added successfully",
        "practitioner_name": practitioner.practitioner_name,
        "practitioner_id": practitioner.name
    }

@frappe.whitelist()
def get_patient_practitioners(patient_email):
    """
    Get list of practitioners linked to the patient
    """
    if not patient_email:
        return {"success": False, "message": "patient_email required"}
    
    patient = frappe.db.get_value("Patient", {"email": patient_email}, "name")
    if not patient:
        return {"success": False, "message": "Patient not found"}

    linked = frappe.db.get_all(
        "Patient Practitioner",
        filters={"parent": patient, "parenttype": "Patient", "parentfield": "patient_practitioner", "is_active": 1},
        pluck="practitioner",
    )

    if not linked:
        return {"success": True, "practitioners": []}

    practitioners = frappe.db.get_all(
        "Healthcare Practitioner",
        filters={"name": ["in", linked], "status": "Active"},
        fields=["name", "practitioner_name", "mobile_phone", "office_phone", "hospital"],
        order_by="modified desc",
    )

    return {"success": True, "practitioners": practitioners}


@frappe.whitelist()
def get_patient_prescriptions(patient_email, limit=20):
    if not patient_email:
        return {"success": False, "message": "patient_email required"}

    patient = frappe.db.get_value("Patient", {"email": patient_email}, "name")
    if not patient:
        return {"success": False, "message": "Patient not found"}

    prescriptions = frappe.db.get_all(
        "Patient Prescription",
        filters={"patient": patient},
        fields=["name", "prescription_date", "status", "practitioner", "practitioner_name"],
        order_by="prescription_date desc, modified desc",
        limit=int(limit),
    )

    return {"success": True, "prescriptions": prescriptions}

@frappe.whitelist()
def create_prescription(patient_email, practitioner_id, drug_prescriptions):
    """
    Create a new prescription for the patient
    """
    if not patient_email:
        return {"success": False, "message": "patient_email required"}
    
    if not practitioner_id:
        return {"success": False, "message": "practitioner_id required"}
    
    if not drug_prescriptions:
        return {"success": False, "message": "drug_prescriptions required"}
    
    # Get patient
    patient = frappe.db.get_value("Patient", {"email": patient_email}, "name")
    if not patient:
        return {"success": False, "message": "Patient not found"}
    
    # Create prescription
    prescription = frappe.new_doc("Patient Prescription")
    prescription.patient = patient
    prescription.practitioner = practitioner_id
    prescription.prescription_date = frappe.utils.today()
    prescription.status = "Active"
    
    # Add drug prescriptions
    import json
    drug_prescriptions = json.loads(drug_prescriptions)
    
    for drug in drug_prescriptions:
        prescription.append("drug_prescription", {
            "medication": drug.get("medication"),
            "drug_code": drug.get("drug_code"),
            "drug_name": drug.get("drug_name"),
            "dosage": drug.get("dosage"),
            "period": drug.get("period"),
            "dosage_form": drug.get("dosage_form"),
            "comment": drug.get("comment", "")
        })
    
    prescription.save()
    
    return {
        "success": True,
        "message": "Prescription created successfully",
        "prescription_id": prescription.name
    }

@frappe.whitelist()
def search_medications(query):
    """
    Search medications by name
    """
    if not query:
        return {"success": False, "message": "query required"}
    
    medications = frappe.db.get_all("Medication",
        filters={"generic_name": ["like", f"%{query}%"]},
        fields=["name", "generic_name", "strength", "strength_uom", "abbr"],
        limit=20
    )
    
    return {"success": True, "medications": medications}
