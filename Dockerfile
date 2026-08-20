FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# chroma_db/ و data/quran_docs.json المفروض يتعملهم build محليًا مرة واحدة
# (ingestion/fetch_quran.py ثم ingestion/build_index.py) قبل الـ deploy،
# وبعدين ينسخوا هنا جاهزين ضمن الـ COPY فوق.
# متشغلش الـ ingestion جوه الـ Docker build — كده هتضرب Gemini API
# على كل نشر من غير داعي.

EXPOSE 8080

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
