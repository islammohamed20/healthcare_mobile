import frappe
from frappe import _
from frappe.model.document import Document


class PatientDietLog(Document):
	def validate(self):
		self.calculate_totals()
		self.calculate_estimated_calories_from_quick_notes()
		self.validate_duplicate_date()

	def on_update(self):
		self.create_vital_signs_if_weight_entered()

	def calculate_totals(self):
		"""Calculate total calories and macros from meal entries"""
		if self.entry_mode == "Detailed" and self.meals:
			self.total_meals = len(self.meals)
			self.total_calories = sum(meal.calories or 0 for meal in self.meals)
			self.total_protein = sum(meal.protein_grams or 0 for meal in self.meals)
			self.total_carbs = sum(meal.carbs_grams or 0 for meal in self.meals)
			self.total_fat = sum(meal.fat_grams or 0 for meal in self.meals)
		else:
			self.total_meals = 0
			self.total_protein = 0
			self.total_carbs = 0
			self.total_fat = 0

	def calculate_estimated_calories_from_quick_notes(self):
		"""Estimate total calories from quick notes text using the Food Item database"""
		if self.entry_mode != "Simple" or not self.quick_notes:
			self.estimated_calories = 0
			self.total_calories = self.total_calories or 0
			return

		estimated = estimate_calories_from_text(self.quick_notes)
		self.estimated_calories = estimated
		self.total_calories = estimated

	def validate_duplicate_date(self):
		"""Warn if another diet log exists for this patient on the same date"""
		if self.is_new():
			existing = frappe.db.exists(
				"Patient Diet Log",
				{
					"patient": self.patient,
					"log_date": self.log_date,
					"name": ("!=", self.name),
					"docstatus": ("!=", 2),
				},
			)
			if existing:
				frappe.msgprint(
					_("A diet log already exists for this patient on {0}").format(
						frappe.format(self.log_date, {"fieldtype": "Date"})
					),
					indicator="orange",
					alert=True,
				)

	def create_vital_signs_if_weight_entered(self):
		"""Create or update Vital Signs if weight is entered"""
		if not self.weight_kg:
			return

		vital_signs = frappe.db.exists(
			"Vital Signs",
			{
				"patient": self.patient,
				"signs_date": self.log_date,
				"docstatus": ("!=", 2),
			},
		)

		if vital_signs:
			doc = frappe.get_doc("Vital Signs", vital_signs)
			if doc.docstatus == 0:
				doc.weight = self.weight_kg
				doc.save(ignore_permissions=True)
				self.db_set("vital_signs_reference", doc.name)
				frappe.msgprint(
					_("Updated weight in existing Vital Signs: {0}").format(doc.name),
					indicator="green",
					alert=True,
				)
		else:
			doc = frappe.get_doc(
				{
					"doctype": "Vital Signs",
					"patient": self.patient,
					"signs_date": self.log_date,
					"weight": self.weight_kg,
					"nutrition_note": _("Weight from Diet Log {0}").format(self.name),
				}
			)
			doc.insert(ignore_permissions=True)
			self.db_set("vital_signs_reference", doc.name)
			frappe.msgprint(
				_("Created Vital Signs record: {0}").format(doc.name),
				indicator="green",
				alert=True,
			)


def estimate_calories_from_text(text):
	"""Estimate calories from free-text Arabic/English food log

	This function parses the text, looks for known food items and keywords,
	and returns an estimated total calorie count. It uses non-overlapping
	longest-match to avoid false positives like matching 'لبن' inside 'قهوة باللبن'.
	"""
	if not text:
		return 0

	# Normalize text
	normalized = text.lower().strip()

	# Replace ta marbuta with regular ha for easier matching (e.g. قهوة/قهوه)
	normalized = normalized.replace("ة", "ه")

	# Replace common Arabic and punctuation separators with spaces
	for sep in [",", "،", "\n", "-", ":", "؛", ".", "•", "(", ")", "+", "&"]:
		normalized = normalized.replace(sep, " ")

	# Load food items from database with their aliases
	food_items = frappe.get_all(
		"Food Item",
		fields=[
			"name",
			"food_name",
			"calories_per_100g",
			"default_serving_grams",
			"arabic_aliases",
			"english_aliases",
		],
	)

	# Build a flat list of all candidates (item + each alias)
	candidates = []
	for item in food_items:
		names = [item.food_name.lower()]
		if item.arabic_aliases:
			names += [a.strip().lower() for a in item.arabic_aliases.split(",") if a.strip()]
		if item.english_aliases:
			names += [a.strip().lower() for a in item.english_aliases.split(",") if a.strip()]

		for name in names:
			if name and len(name) > 1:
				# Normalize ta marbuta for consistent matching
				name = name.replace("ة", "ه")
				candidates.append({
					"name": name,
					"item": item,
				})

	# Sort by name length descending so longest phrases match first
	candidates.sort(key=lambda c: len(c["name"]), reverse=True)

	# Find all non-overlapping matches
	matched_spans = []
	for candidate in candidates:
		name = candidate["name"]
		start = 0
		while True:
			idx = normalized.find(name, start)
			if idx == -1:
				break

			# Check overlap with already matched spans
			end = idx + len(name)
			overlap = any(
				(idx < span[1] and end > span[0])
				for span in matched_spans
			)

			if not overlap:
				matched_spans.append((idx, end, candidate))
				break
			else:
				start = end

	total_calories = 0
	for span_start, span_end, candidate in matched_spans:
		item = candidate["item"]
		name = candidate["name"]

		serving_grams = detect_quantity(name, normalized, item.default_serving_grams)
		calories = (item.calories_per_100g * serving_grams) / 100
		total_calories += calories

	return round(total_calories, 2)


def detect_quantity(food_name, text, default_grams):
	"""Try to detect quantity multiplier for a matched food name"""
	text_lower = text.lower()

	# Common Arabic/English quantity indicators
	multipliers = {
		"نص": 0.5,
		"نصف": 0.5,
		"1/2": 0.5,
		"ربع": 0.25,
		"1/4": 0.25,
		"ثلث": 0.33,
		"1/3": 0.33,
		"قطعة": 1.0,
		"قطعتين": 2.0,
		"شريحة": 1.0,
		"شرائح": 1.5,
		"كوب": 240.0,
		"كوبين": 480.0,
		"كاس": 240.0,
		"كاسة": 240.0,
		"معلقة": 15.0,
		"ملعقة": 15.0,
		"معلقتين": 30.0,
		"ملعقتين": 30.0,
		"small": 0.7,
		"medium": 1.0,
		"large": 1.5,
	}

	# Find the position of food name and look back a few words
	pos = text_lower.find(food_name)
	if pos == -1:
		return default_grams

	# Get context window before the food name (last 4 words)
	before = text_lower[:pos].strip().split()[-4:]

	for word in reversed(before):
		for qty_word, multiplier in multipliers.items():
			if qty_word in word:
				if multiplier < 10:
					# Multiplier relative to default serving
					return default_grams * multiplier
				else:
					# Absolute grams/ml
					return multiplier

	return default_grams


@frappe.whitelist()
def calculate_estimated_calories(quick_notes):
	"""Server-side method called from the UI to estimate calories from quick notes"""
	if not quick_notes:
		return 0

	calories = estimate_calories_from_text(quick_notes)
	return calories
