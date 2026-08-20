"""طبقة الحماية: كشف الأسئلة الفقهية + التأكد من وجود سياق كافٍ قبل التوليد."""

FIQH_KEYWORDS = [
    "حكم",
    "يجوز",
    "لا يجوز",
    "حلال",
    "حرام",
    "الطلاق",
    "الميراث",
    "الزكاة",
    "الصلاة",
    "الصيام",
    "الحج",
    "الربا",
    "النكاح",
    "الزواج",
    "فتوى",
    "مكروه",
    "سنة",
    "فرض",
    "واجب",
    "محرم",
    "مباح",
    "مندوب",
    "كفارة",
    "طهارة",
    "وضوء",
    "جنابة",
    "عدة",
    "نفقة",
    "حضانة",
]

MIN_RELEVANT_DOCS = 1


def needs_fiqh_disclaimer(query: str) -> bool:
    """Check if the query contains fiqh-related keywords that require a disclaimer."""
    return any(kw in query for kw in FIQH_KEYWORDS)


def has_enough_context(retrieved_docs: list) -> bool:
    """Check if we have enough retrieved documents to generate a meaningful answer."""
    return len(retrieved_docs) >= MIN_RELEVANT_DOCS


NO_RESULTS_MESSAGE = (
    "معنديش آيات واضحة الصلة بسؤالك. جرب تصيغه بشكل تاني، أو اسأل عن "
    "موضوع مذكور في القرآن بشكل مباشر."
)

FIQH_DISCLAIMER = (
    "\n\n⚠️ السؤال ده شكله محتاج فتوى تفصيلية لحالتك. الآيات فوق للإرشاد "
    "العام فقط، وللتفاصيل الخاصة بيك ارجع لشيخ أو دار إفتاء معتمدة."
)
