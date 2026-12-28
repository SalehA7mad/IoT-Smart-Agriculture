AR = "العربية"
EN = "English"

MESSAGES = {
    AR: {
        "simple": "الشكل للمزارع", "expert": "الإعدادات الهندسية",
        "weather_live": "طقس حي", "weather_manual": "تجربة يدوية", "language": "اللغة",
        "live_data": "بيانات الطقس الحية", "simulated_data": "بيانات محاكاة — ليست قياسات حقيقية",
        "basic_settings": "الإعدادات الأساسية", "advanced_settings": "إعدادات هندسية متقدمة",
        "run": "احسب التوصية", "map": "الخريطة", "why": "النتيجة والشرح", "features": "الخدمات", "sensor_feed": "قراءات الحساسات",
        "decision": "القرار والتوصية الآن", "field": "الحقل", "crop": "المحصول", "data_source": "مصدر البيانات",
        "live_unavailable": "الطقس الحي غير متاح حاليًا؛ أدخل سيناريو يدويًا أو اتصل بالإنترنت.",
        "recommendation": "التوصية",
    },
    EN: {
        "simple": "Farmer view", "expert": "Engineering view",
        "weather_live": "Live weather", "weather_manual": "What-if / Manual", "language": "Language",
        "live_data": "Live weather forecast", "simulated_data": "Simulated data — not a measured reading",
        "basic_settings": "Basic settings", "advanced_settings": "Advanced engineering settings",
        "run": "Calculate recommendation", "map": "Map", "why": "Result & explanation", "features": "Features", "sensor_feed": "Sensor feed",
        "decision": "Decision & recommendation", "field": "Field", "crop": "Crop", "data_source": "Data source",
        "live_unavailable": "Live weather is unavailable. Enter a what-if scenario or check your connection.",
        "recommendation": "Recommendation",
    },
}


def t(lang, key):
    return MESSAGES[lang][key]
