FROM python:3.13-slim
WORKDIR /project
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["sh", "-c", "python app/load_data.py && python app/train.py && streamlit run app/dashboard.py --server.address=0.0.0.0"]
