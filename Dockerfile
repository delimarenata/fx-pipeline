FROM apache/airflow:3.4.1
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir "apache-airflow==3.4.1" -r /tmp/requirements.txt