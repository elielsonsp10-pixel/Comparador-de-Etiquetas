FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements_web.txt .
RUN pip install --no-cache-dir -r requirements_web.txt
COPY servidor_etiquetas.py celular_etiquetas.html ./
ENV PORT=8080
EXPOSE 8080
CMD ["python", "servidor_etiquetas.py"]
