# COMP90024 Assignment 2 - Team 18
# Team members:
# - Xingyu Chen - 1690300
# - Junwei Huang - 1696246
# - Zijun Xing - 1659029
# - Chenbing Zhao - 1681927
# - Xiaohan Deng - 1166088

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY backend/API/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY backend/API/app.py /app/app.py

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
