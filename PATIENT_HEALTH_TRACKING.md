# 🏥 نظام المتابعة الصحية الشامل للمرضى

## ✨ نظرة عامة

تم إضافة نظام متكامل لمتابعة الصحة والتغذية للمرضى داخل **ERPNext Healthcare**، مع مرونة كاملة تناسب جميع أنواع المرضى.

---

## 📦 المكونات المضافة

### 1️⃣ Patient Diet Log (السجل اليومي)
- **الموقع**: `Healthcare > Patient Diet Log`
- **النوع**: DocType رئيسي (Submittable)
- **الملفات**:
  - `healthcare/doctype/patient_diet_log/patient_diet_log.json`
  - `healthcare/doctype/patient_diet_log/patient_diet_log.py`
  - `healthcare/doctype/patient_diet_log/patient_diet_log.js`

### 2️⃣ Patient Meal Entry (تفاصيل الوجبات)
- **النوع**: Child Table
- **الملفات**:
  - `healthcare/doctype/patient_meal_entry/patient_meal_entry.json`
  - `healthcare/doctype/patient_meal_entry/patient_meal_entry.py`
  - `healthcare/doctype/patient_meal_entry/patient_meal_entry.js`

### 3️⃣ Patient Diet Tracking Report (التقرير)
- **الموقع**: `Healthcare > Reports > Patient Diet Tracking`
- **النوع**: Script Report مع رسوم بيانية
- **الملفات**:
  - `healthcare/report/patient_diet_tracking/patient_diet_tracking.json`
  - `healthcare/report/patient_diet_tracking/patient_diet_tracking.py`
  - `healthcare/report/patient_diet_tracking/patient_diet_tracking.js`

---

## 🎯 المميزات الرئيسية

### ✅ وضعان للإدخال

#### 🟢 Simple Mode (للمشغولين)
- إدخال نصي سريع
- مثال: "الغداء: فراخ وملوخية، العشاء: تفاحة"
- ⏱️ يستغرق دقيقة واحدة فقط

#### 🔵 Detailed Mode (للمتابعة الدقيقة)
- تسجيل كل وجبة بالتفاصيل
- الكميات بالجرام
- السعرات والبروتين والكربوهيدرات
- صور الوجبات
- 📊 حسابات تلقائية

### ✅ تتبع شامل
- **الوزن**: ربط تلقائي مع Vital Signs
- **الوجبات**: تفصيلي أو بسيط
- **الماء**: باللتر
- **الرياضة**: بالدقائق
- **النوم**: بالساعات
- **المزاج والطاقة**: تقييم يومي

### ✅ تقارير ورسوم بيانية
- تطور الوزن عبر الزمن
- السعرات اليومية
- مقارنات أسبوعية وشهرية

---

## 🚀 التثبيت

تم التثبيت بنجاح! النظام جاهز للاستخدام.

### التحقق من التثبيت:

```bash
# تأكد من وجود DocTypes
bench --site erp.local console

# في Python console:
frappe.get_meta("Patient Diet Log")
frappe.get_meta("Patient Meal Entry")
```

---

## 📖 الاستخدام

### للبدء السريع:

1. **افتح Patient Diet Log**:
   ```
   Desk > Healthcare > Patient Diet Log > New
   ```

2. **اختر المريض والتاريخ**

3. **اختر وضع الإدخال**:
   - **Simple**: للإدخال السريع
   - **Detailed**: للمتابعة التفصيلية

4. **أدخل البيانات واحفظ**

### لعرض التقارير:

```
Desk > Healthcare > Reports > Patient Diet Tracking
```

---

## 🔗 التكامل

### مع Patient DocType
تم إضافة رابط في Patient Dashboard:
- **Group**: Health Tracking
- **Link**: Patient Diet Log

### مع Vital Signs
- عند إدخال الوزن في Diet Log
- النظام ينشئ/يحدث Vital Signs تلقائياً
- ربط ثنائي الاتجاه

---

## 👥 الصلاحيات

| الدور | الصلاحيات |
|-------|-----------|
| **Physician** | كاملة (إنشاء، تعديل، حذف، اعتماد) |
| **Nursing User** | كاملة |
| **Patient** | إنشاء وتعديل سجلاته الخاصة فقط |

---

## 📋 البنية التقنية

### Patient Diet Log Fields:

**أساسي**:
- `patient`: Link to Patient
- `log_date`: Date
- `entry_mode`: Simple/Detailed
- `weight_kg`: Float

**Simple Mode**:
- `quick_notes`: Text (وصف سريع للوجبات)

**Detailed Mode**:
- `meals`: Table (Patient Meal Entry)

**Wellness**:
- `water_intake_liters`: Float
- `exercise_minutes`: Int
- `sleep_hours`: Float
- `mood`: Select
- `energy_level`: Select

**محسوبة تلقائياً**:
- `total_meals`: Int
- `total_calories`: Float
- `total_protein`: Float
- `total_carbs`: Float
- `total_fat`: Float

### Patient Meal Entry Fields:

- `meal_type`: Select (Breakfast, Lunch, Dinner, etc.)
- `meal_time`: Time
- `quick_description`: Data
- `food_item`: Small Text
- `quantity_grams`: Float
- `calories`: Float
- `protein_grams`: Float
- `carbs_grams`: Float
- `fat_grams`: Float
- `notes`: Text
- `meal_image`: Attach Image

---

## 🎨 أمثلة عملية

### مثال 1: إدخال بسيط (Simple)

```
Patient: أحمد محمد
Date: 2026-08-01
Entry Mode: Simple
Weight: 85 kg

Quick Notes:
الإفطار - بيض وخبز
الغداء - فراخ مع ملوخية وأرز
العشاء - تفاحة وزبادي
```

### مثال 2: إدخال تفصيلي (Detailed)

```
Patient: فاطمة علي
Date: 2026-08-01
Entry Mode: Detailed
Weight: 62 kg

Meal 1:
  Type: Breakfast
  Time: 08:00
  Description: بيض مسلوق وخبز أسمر
  Quantity: 200g
  Calories: 350
  Protein: 20g

Meal 2:
  Type: Lunch
  Time: 14:00
  Description: صدور دجاج مشوي مع سلطة
  Quantity: 300g
  Calories: 450
  Protein: 45g

Wellness:
  Water: 2.5 L
  Exercise: 30 min
  Sleep: 7.5 hrs
  Mood: Good
  Energy: High
```

---

## 📊 التقارير

### Patient Diet Tracking

**الفلاتر**:
- Patient (اختياري للجميع أو محدد)
- From Date
- To Date

**النتائج**:
- جدول تفصيلي بكل السجلات
- رسم بياني مزدوج:
  - خط: تطور الوزن
  - أعمدة: السعرات اليومية

**حالات الاستخدام**:
- متابعة أسبوعية
- تقييم شهري
- مراجعة طويلة المدى

---

## 🔧 الصيانة والتحديثات

### لتحديث DocTypes:

```bash
# بعد تعديل ملفات JSON
bench --site all migrate
bench --site all clear-cache
```

### للنسخ الاحتياطي:

```bash
bench --site erp.local backup
```

---

## 📚 التوثيق الكامل

- **دليل الاستخدام**: `healthcare/doctype/patient_diet_log/USAGE_GUIDE.md`
- **README**: `healthcare/doctype/patient_diet_log/README.md`

---

## ✅ قائمة التحقق

- [x] إنشاء Patient Diet Log DocType
- [x] إنشاء Patient Meal Entry Child Table
- [x] Python Controllers (حسابات تلقائية)
- [x] JavaScript (UI Enhancements)
- [x] ربط مع Patient
- [x] تكامل مع Vital Signs
- [x] Patient Diet Tracking Report
- [x] التوثيق الكامل
- [x] التثبيت والاختبار

---

## 🎉 النتيجة النهائية

نظام متكامل يحل مشكلة المتابعة الصحية مع:
- ✅ مرونة كاملة (بسيط أو تفصيلي)
- ✅ سهولة الاستخدام (دقيقة واحدة للتسجيل)
- ✅ تقارير احترافية
- ✅ ربط تلقائي مع Vital Signs
- ✅ تتبع شامل (وزن، طعام، ماء، رياضة، نوم، مزاج)

**جاهز للاستخدام الفوري! 🚀**
