FROM apache/airflow:2.7.3

# Копируем requirements.txt
COPY requirements.txt /tmp/requirements.txt

# Устанавливаем зависимости от имени airflow
USER airflow
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /tmp/requirements.txt
