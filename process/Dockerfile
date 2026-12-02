FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY physics.py simulator.py ./
CMD ["python", "simulator.py"]
