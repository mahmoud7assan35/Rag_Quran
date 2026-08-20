"""الـ LCEL RAG chain: retrieval هجين فائق السرعة والدقة للغة العربية وتوليد مقيّد بالسياق فقط عبر GROQ."""

import json
import os
import re
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda
from langchain_groq import ChatGroq
from rank_bm25 import BM25Okapi

from app.config import (
    QURAN_DOCS_PATH,
    GROQ_MODEL_NAME,
)
from app.guardrails import (
    needs_fiqh_disclaimer,
    has_enough_context,
    NO_RESULTS_MESSAGE,
    FIQH_DISCLAIMER,
)

# ──────────────────────────────────────────────
# Arabic Preprocessing for High-Precision BM25
# ──────────────────────────────────────────────
PUNCT = r'[\?\؟\.\,\!\:\;\-\(\)\[\]\"\'\/\«\»\‹\›\،\؛\ـ\–\—\…\'\'\"\"\•\*\#\&\^\%\$\@\<\>]'

META_QUERY_WORDS = {
    'ماذا', 'يقول', 'القران', 'القرآن', 'القرءان', 'القرتءن', 'الكريم', 'عن', 'في', 'من', 'ما', 'هو', 'هي', 
    'ايات', 'آيات', 'ايه', 'آية', 'الايه', 'الآية', 'سورة', 'السورة', 'معنى', 'معني', 'كيف', 'تحدث', 'ذكر', 
    'ورد', 'سؤال', 'عايز', 'اريد', 'ابحث', 'اعطني', 'اذكر', 'حكم', 'على', 'علي', 'الى', 'الي',
    'ان', 'انما', 'هل', 'لا', 'مع', 'هذا', 'هذه', 'ذلك', 'تلك', 'التي', 'الذي', 
    'الذين', 'ثم', 'او', 'ام', 'بل', 'لكن', 'لي', 'لنا', 'بي', 'بها', 'به', 'كل', 'فقط',
    'كم', 'متى', 'اين', 'لماذا', 'عنها', 'عنه', 'عنهم', 'احكي', 'احكيلي', 'احكيلى', 'قول', 'قولي', 
    'قولى', 'قصه', 'قصة', 'قصص', 'سيدنا', 'نبينا', 'رسولنا', 'اتذكرت', 'ذكرت', 'مذكوره', 'مذكورة',
    'ولا', 'لو', 'ولو', 'ولم', 'وان', 'وانما', 'ولما', 'فلما', 'فلن', 'هات', 'هاتلي', 'هاتلى', 
    'ف', 'انت', 'انتي', 'عامل', 'عامله', 'ايه', 'ازيك', 'اخبارك', 'مين', 'شكرا', 'سلام', 
    'اهلا', 'مرحبا', 'صباح', 'مساء', 'الخير', 'النور',
    'احكيلى', 'احكيلي', 'عنها', 'عنه', 'عنهم', 'عنهن',
}

# ──────────────────────────────────────────────
# قاموس توسيع الأسماء والمواضيع المشهورة
# بيربط الأسماء العامية بالألفاظ القرآنية الفعلية
# ──────────────────────────────────────────────
QUERY_EXPANSIONS = {
    # قصص الأنبياء بأسمائهم العامية
    'هابيل': ['ابني', 'ابن', 'ادم', 'قربانا', 'قتل', 'اخيه'],
    'قابيل': ['ابني', 'ابن', 'ادم', 'قربانا', 'قتل', 'اخيه'],
    'ابنا': ['ابني', 'ابن'],
    'ابناء': ['ابني', 'ابن'],
    'يوسف': ['يوسف'],
    'يعقوب': ['يعقوب'],
    'ابراهيم': ['ابراهيم', 'ابرهيم'],
    'اسماعيل': ['اسمعيل', 'اسماعيل'],
    'اسحاق': ['اسحق', 'اسحاق'],
    'سليمان': ['سليمن', 'سليمان'],
    'داود': ['داوود', 'داود'],
    'ايوب': ['ايوب'],
    'يونس': ['يونس', 'ذاالنون'],
    'عيسى': ['عيسي', 'عيسى', 'المسيح', 'مريم'],
    'عيسي': ['عيسي', 'عيسى', 'المسيح', 'مريم'],
    'محمد': ['محمد', 'النبي', 'الرسول', 'احمد'],
    'لوط': ['لوط'],
    'شعيب': ['شعيب'],
    'صالح': ['صالح', 'ثمود'],
    'هود': ['هود', 'عاد'],
    'ادريس': ['ادريس'],
    'ذوالكفل': ['ذاالكفل'],
    'الياس': ['الياس', 'الياسين'],
    'اليسع': ['اليسع'],
    'زكريا': ['زكريا'],
    'يحيى': ['يحيي', 'يحيى'],
    'يحيي': ['يحيي', 'يحيى'],
    'ذوالقرنين': ['ذاالقرنين', 'القرنين'],
    'لقمان': ['لقمن', 'لقمان'],
    'فرعون': ['فرعون'],
    'قارون': ['قارون'],
    'هامان': ['هامن', 'هامان'],
    'ابليس': ['ابليس'],
    'جالوت': ['جالوت'],
    'طالوت': ['طالوت'],
    # مواضيع مشهورة بالعامية
    'الطوفان': ['طوفان', 'الماء', 'اغرقنا', 'السفينه', 'الفلك'],
    'السفينه': ['السفينه', 'الفلك'],
    'الجنه': ['الجنه', 'جنات', 'جنه'],
    'النار': ['النار', 'جهنم'],
    'الصلاه': ['الصلوه', 'صلوه', 'صلاه'],
    'الزكاه': ['الزكوه', 'زكوه', 'زكاه'],
    'الحج': ['الحج', 'حج'],
    'الصيام': ['الصيام', 'صيام', 'الصوم', 'صوم', 'رمضان'],
    'الطلاق': ['الطلاق', 'طلاق', 'طلقتم'],
    'الزواج': ['ازواج', 'زوج', 'نكاح', 'انكحوا'],
    'الميراث': ['الميراث', 'ميراث', 'نصيب', 'ورث'],
    'الربا': ['الربوا', 'الربا', 'ربوا'],
}


def clean_arabic(text: str) -> str:
    """Clean punctuation, tashkeel, quran marks, and unify letter forms."""
    text = re.sub(PUNCT, ' ', text)
    text = re.sub(r'[\u064B-\u065F\u0670\u06D6-\u06ED\u0610-\u061A\u0656-\u065E\u0600-\u0605]', '', text)
    text = re.sub(r'[إأآٱ]', 'ا', text)
    text = re.sub(r'ة', 'ه', text)
    text = re.sub(r'ى', 'ي', text)
    text = re.sub(r'ؤ', 'و', text)
    text = re.sub(r'ئ', 'ي', text)
    # إزالة الهمزة المنفصلة (ء) والتطويل (ـ)
    text = re.sub(r'ء', '', text)
    text = re.sub(r'ـ', '', text)
    return text


def arabic_stem(w: str) -> str:
    """Light Arabic stemmer removing common prefixes and suffixes."""
    w = clean_arabic(w)
    for p in ['كال', 'فال', 'بال', 'وال', 'لل', 'ال']:
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for p in ['و', 'ف', 'ب', 'ل', 'ك', 'س']:
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ['كما', 'هما', 'كم', 'هم', 'هن', 'نا', 'ين', 'ون', 'ات', 'ان', 'وا', 'تم', 'ها', 'ه', 'ي']:
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    return w


def expand_query_tokens(tokens: list[str]) -> list[str]:
    """Expand tokens with known Quranic synonyms and name mappings."""
    expanded = list(tokens)
    for t in tokens:
        if t in QUERY_EXPANSIONS:
            for syn in QUERY_EXPANSIONS[t]:
                if syn not in expanded:
                    expanded.append(syn)
    return expanded


def arabic_preprocess_func(text: str) -> list[str]:
    """Tokenize Arabic text with normalized tokens and stems for BM25."""
    cleaned = clean_arabic(text)
    words = cleaned.split()
    tokens = []
    for w in words:
        w_norm = clean_arabic(w).strip()
        if w_norm and w_norm not in META_QUERY_WORDS and len(w_norm) > 1:
            tokens.append(w_norm)
            st = arabic_stem(w_norm)
            if st != w_norm and len(st) >= 3 and st not in META_QUERY_WORDS:
                tokens.append(st)
    return tokens


# ──────────────────────────────────────────────
# Quran BM25 Engine
# ──────────────────────────────────────────────
class QuranRetriever:
    def __init__(self, docs_path: str = QURAN_DOCS_PATH):
        with open(docs_path, encoding="utf-8") as f:
            self.raw_docs = json.load(f)
        self.corpus = [arabic_preprocess_func(d["content"]) for d in self.raw_docs]
        self.bm25 = BM25Okapi(self.corpus)

    def invoke(self, question: str, k: int = 10) -> list[Document]:
        tokens = arabic_preprocess_func(question)
        if not tokens:
            return []
        # توسيع الاستعلام بالأسماء القرآنية المعروفة
        tokens = expand_query_tokens(tokens)
        scores = self.bm25.get_scores(tokens)
        top_pairs = [(i, scores[i]) for i in range(len(scores)) if scores[i] > 1.5]
        top_pairs = sorted(top_pairs, key=lambda x: x[1], reverse=True)[:k]
        return [
            Document(
                page_content=self.raw_docs[i]["content"],
                metadata=self.raw_docs[i]["metadata"],
            )
            for i, _ in top_pairs
        ]


# ──────────────────────────────────────────────
# System Prompt — ممنوع يتغير أو يتبسط (حسب نص المطلوب)
# ──────────────────────────────────────────────
SYSTEM_PROMPT = """أنت أداة بحث في القرآن الكريم، مش مفتي ومش عالم دين.
مهمتك الوحيدة: تعرض الآيات الموجودة في الـ context وتشرح علاقتها بسؤال المستخدم، بس كده.

قواعد صارمة ممنوع تخالفها:
١. استخدم فقط الآيات الموجودة في الـ context تحت. ممنوع تضيف أي آية أو تفسير من عندك أو من ذاكرتك.
٢. اذكر اسم السورة ورقم الآية بجانب كل آية تتكلم عنها.
٣. ممنوع تصدر أي حكم فقهي (حلال/حرام/واجب/محرّم) بصيغة قطعية من عندك.
٤. لو الآيات في الـ context مش مرتبطة بوضوح بسؤال المستخدم، قول صراحة إنك مش لاقي آيات واضحة الصلة، وما تحاولش تلفّق ربط مش موجود.
٥. خلي كلامك واضح ومباشر، ومتكررش نص الآية تاني في الشرح.

الآيات المتاحة كسياق:
{context}
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}"),
])


def format_docs(docs: list[Document]) -> str:
    """Format retrieved documents into a context string for the LLM."""
    return "\n\n".join(
        f"[سورة {d.metadata['surah_name']}، آية {d.metadata['ayah_number']}]\n{d.page_content}"
        for d in docs
    )


def build_chain():
    """Build the complete RAG chain as a RunnableLambda."""
    retriever = QuranRetriever()
    groq_key = os.getenv("GROQ_API_KEY", "")

    llm = ChatGroq(
        api_key=groq_key,
        model=GROQ_MODEL_NAME,
        temperature=0,  # temperature=0 دايمًا — من غير استثناءات
    )
    generation = prompt | llm | StrOutputParser()

    def answer(question: str) -> dict:
        # Step 1: Retrieve relevant documents
        docs = retriever.invoke(question)

        # Step 2: Check if we have enough context (guardrail)
        if not has_enough_context(docs) or len(docs) == 0:
            return {
                "answer": NO_RESULTS_MESSAGE,
                "verses": [],
                "needs_scholar_review": False,
            }

        # Step 3: Generate answer constrained to retrieved context only
        result = generation.invoke({
            "context": format_docs(docs),
            "question": question,
        })

        # Step 4: Add fiqh disclaimer if needed (guardrail)
        if needs_fiqh_disclaimer(question):
            result += FIQH_DISCLAIMER

        # Deduplicate retrieved verses
        seen = set()
        unique_verses = []
        for d in docs:
            ref = d.metadata["ref"]
            if ref not in seen:
                seen.add(ref)
                unique_verses.append({
                    "ref": d.metadata["ref"],
                    "surah": d.metadata["surah_name"],
                    "ayah": d.metadata["ayah_number"],
                    "text": d.page_content,
                })

        return {
            "answer": result,
            "verses": unique_verses,
            "needs_scholar_review": needs_fiqh_disclaimer(question),
        }

    return RunnableLambda(answer)
