<div align="center">
<a href="https://frappehealth.com">
    <img src="https://raw.githubusercontent.com/frappe/healthcare/develop/healthcare/public/images/healthcare.svg" height="128" alt="Marley Health Logo">
  </a>
  <h2>EMS Health</h2>
  <p align="center">
    <p>Open source & easy-to-use hospital information system(HIS) for all healthcare organisations.</p>
  </p>

  [Marley Health](https://frappehealth.com/home)

 <div align="center" style="max-height: 40px;">
    <a href="https://frappecloud.com/marley/signup">
        <img src=".github/try-on-f-cloud-button.svg" height="40">
    </a>
 </div>

</div>

### About this Repository / حول هذا المستودع

This repository (`healthcare_mobile`) is a customized version of [Marley Health](https://frappehealth.com), designed and maintained by `islammohamed20` for mobile app integration and extended patient management workflows.

يعتبر هذا المستودع (`healthcare_mobile`) نسخة مخصصة من [Marley Health](https://frappehealth.com)، تم تصميمها وصيانتها بواسطة `islammohamed20` لدعم تكامل تطبيق الموبايل وسير عمل إضافية لإدارة المرضى.

### Recent Updates / آخر التحديثات

This repository includes the following customizations and additions by `islammohamed20`:

- **Mobile App Integration**: REST APIs for patient login (OTP via WhatsApp), managing healthcare practitioners, prescriptions, and medication search.
- **Patient Health Tracking**: New `Patient Diet Log`, `Blood Glucose Reading`, `Patient Chronic Condition`, and `Patient Meal Entry` doctypes.
- **Diet & Nutrition Tracking**: `Food Item` database with fixtures, detailed meal entry, and the `Patient Diet Tracking` report.
- **Medicine Requests**: New `Request for Medicine` and `Request Medicine Item` workflow for ordering medicines.
- **Diagnosis Grouping**: New `Diagnosis Group` doctype for organizing diagnoses.
- **Patient & Encounter Enhancements**: Custom fields and client scripts for `Patient`, `Patient Encounter`, `Healthcare Practitioner`, and `Healthcare Practitioner` workspace.
- **Patient Family History**: New `Patient Family History 2` doctype.
- **Medication Alerts**: New `Patient Medication Alert` doctype for patient medication reminders.
- **Workspace Updates**: Added `Master of Mobile App` section and shortcuts for the new doctypes.
- **Documentation**: Added Arabic guides (`QUICK_START_AR.md`, `PATIENT_HEALTH_TRACKING.md`, `README_DIET_TRACKING.md`, `SYSTEM_SUMMARY_AR.md`) and usage guides for `Patient Diet Log`.

تشمل التخصيصات والإضافات من `islammohamed20`:

- **تكامل تطبيق الموبايل**: واجهات API لتسجيل الدخول عبر OTP وWhatsApp، وإدارة الأطباء، والوصفات، والبحث عن الأدوية.
- **متابعة صحة المريض**: أنواع مستندات جديدة مثل `Patient Diet Log`، `Blood Glucose Reading`، `Patient Chronic Condition`، `Patient Meal Entry`.
- **متابعة النظام الغذائي**: قاعدة بيانات `Food Item` مع fixtures، تفاصيل الوجبات، وتقرير `Patient Diet Tracking`.
- **طلب الأدوية**: سير عمل `Request for Medicine` و `Request Medicine Item`.
- **تجميع التشخيصات**: نوع مستند `Diagnosis Group`.
- **تحسينات المريض والزيارة**: حقول وscripts مخصصة لـ `Patient`، `Patient Encounter`، و `Healthcare Practitioner`.
- **التاريخ العائلي للمريض**: نوع مستند `Patient Family History 2`.
- **تنبيهات الأدوية**: نوع مستند `Patient Medication Alert`.
- **تحديثات Workspace**: إضافة قسم `Master of Mobile App` واختصارات للأنواع الجديدة.
- **التوثيق**: إضافة أدلة عربية (`QUICK_START_AR.md`، `PATIENT_HEALTH_TRACKING.md`، `README_DIET_TRACKING.md`، `SYSTEM_SUMMARY_AR.md`) وأدلة استخدام لـ `Patient Diet Log`.

### Introduction

Marley Health enables the health domain in ERPNext and has various features that will help healthcare practitioners, clinics and hospitals to leverage the power of Frappe and ERPNext. It is built on Frappe, a full-stack, meta-data driven, web framework, and integrates seamlessly with ERPNext, the most agile ERP software. Marley Health helps to manage healthcare workflows efficiently and most of the design is based on HL7 FHIR (Fast Health Interoperability Resources).


### Key Features

![Key Features](https://raw.githubusercontent.com/frappe/health/develop/key-features.png)

Key feature sets include Patient management, Outpatient / Inpatient management, Clinical Procedures, Rehabilitation and Physiotherapy, Laboratory management etc. and supports configuring multiple Medical Code Standards. It allows mapping any healthcare facility as Service Units and specialities as Medical Departments.

By integrating with ERPNext, features of ERPNext can also be utilized to manage Pharmacy and supplies, Purchases, Human Resources, Accounts and Finance, Asset Management, Quality etc. Along with authentication and role based access permissions, RESTfullness, extensibility, responsiveness and other goodies, the framework also allows setting up Website, payment integration and Patient portal.


### Installation

Using bench, [install ERPNext](https://github.com/frappe/bench#installation) as mentioned here.

Once ERPNext is installed, add health app to your bench by running

```sh
$ bench get-app healthcare
```

After that, you can install health app on required site by running

```sh
$ bench --site demo.com install-app healthcare
```


### Documentation

Complete documentation for Marley Health is available at https://frappehealth.com/docs


### License

GNU GPL V3. See [license.txt](https://github.com/earthians/marley/blob/develop/license.txt) for more information.


### Credits

Marley Health module is developed & maintained by Earthians and community contributors.
