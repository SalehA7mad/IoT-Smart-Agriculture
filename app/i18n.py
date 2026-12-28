"""UI strings as (Arabic, English) pairs."""
T = {
 "brand": ("الزراعة الذكية", "Smart Agriculture"), "about": ("عن المشروع", "About"), "services": ("الخدمات", "Services"),
 "contact": ("تواصل معنا", "Contact us"), "lang": ("English", "العربية"), "dark": ("وضع داكن", "Dark mode"), "light": ("وضع فاتح", "Light mode"),
 "farmer": ("عرض المزارع", "Farmer view"), "expert": ("العرض الهندسي", "Engineering view"), "settings": ("الإعدادات", "Settings"),
 "field": ("الحقل", "Field"), "weather": ("مصدر الطقس", "Weather source"), "live": ("حي", "Live"), "manual": ("تجربة يدوية", "What-if"),
 "sensors": ("استخدم آخر قراءات الحساسات", "Use latest sensor readings"), "reset": ("إعادة الضبط", "Reset"),
 "map": ("الخريطة", "Map"), "tables": ("الجداول", "Tables"), "feed": ("الحساسات", "Sensor feed"), "status": ("حالة الخصائص", "Method status"),
 "layer": ("طبقة الخريطة", "Map layer"), "area": ("المساحة حسب القيمة (هكتار)", "Area by value (ha)"), "rec": ("التوصية", "Recommendation"),
 "factors": ("العوامل", "Factors"), "eng": ("التفسير الهندسي", "Engineering"), "sim": ("بيانات محاكاة، ليست للاستخدام الحقلي", "Simulated data, not for field use"),
}
SERVICES = {"lsa": ("ملاءمة الأراضي", "Land suitability"), "vrt": ("التسميد المتغير", "Variable fertiliser"), "vri": ("الري المتغير", "Variable irrigation")}
SIMPLE = {"lsa": ["crop"], "vri": ["et0", "rain_mm", "horizon"], "vrt": ["yield_t", "rain_mm"]}
ARABIC = {"crop": "المحصول", "et0": "البخر نتح (مم/يوم)", "rain_mm": "المطر المتوقع (مم)", "horizon": "فترة التنبؤ (يوم)", "yield_t": "الإنتاج المستهدف (طن/هكتار)"}
ENGINEERING = {
 "lsa": ("S = 100 × Σ(w·s) × c", ("أوزان AHP ودمج موزون وفئات FAO.", "AHP weights, weighted overlay, FAO classes.")),
 "vrt": ("N = (yield × uptake − soil N − mineral N) / efficiency", ("Kriging ثم مناطق K-means ثم ميزان النيتروجين والقيود.", "Kriging, K-means zones, N balance, constraints.")),
 "vri": ("D = Dmodel + K·(Dobs − Dmodel)\nGross = Net / efficiency", ("ميزان رطوبة التربة مع دمج قراءات الحساسات.", "Soil water balance with sensor assimilation.")),
}
ABOUT = ("بوابة للزراعة الدقيقة فيها ثلاث خدمات: ملاءمة الأراضي، والتسميد متغير المعدل، والري متغير المعدل. تعرض خرائط وتوصيات استشارية. البيانات الحالية محاكاة.",
 "A precision agriculture portal with three services: land suitability, variable rate fertiliser and variable rate irrigation. It shows maps and advisory recommendations. Current data is simulated.")
TEAM = ["Saleh Ahmad", "Nehal Ali", "Mohamed Wael", "Nourhan Abd El Khaleq", "Shimaa Mohamed", "Ibrahim Mostafa"]
