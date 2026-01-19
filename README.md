# Airflow ML Pipeline для предсказания цен на автомобили
Проект по развертыванию ML пайплайна в Apache Airflow для предсказания категорий цен на автомобили.

📁 Структура проекта
text
📦 (домашняя директория в ubuntu) Проект состоит из двух частей:
├── airflow-docker/          # Контейнеризованный Airflow
│   ├── dags/hw_dag.py      # DAG с задачами ML пайплайна
│   ├── docker-compose.yml  # Конфигурация Docker
│   ├── Dockerfile          # Кастомный образ с зависимостями
│   └── requirements.txt    # Python зависимости
└── airflow_hw/             # ML код и данные
    ├── modules/            # Python модули
    │   ├── pipeline.py     # Обучение модели
    │   ├── predict.py      # Предсказания
    │   └── my.py           # Вспомогательные функции
    ├── data/               # Данные
    │   ├── models    # папка для складывания моделей
    │   ├── predictions    # папка для складывания предиктов
    │   ├── train/homework.csv    # Обучающие данные
    │   └── test/*.json           # Тестовые данные для предсказаний
    ├── dags/               # файлы dag которые потом необходимо переместить в airflow-docker/gags, т.е. файлы из этой папки также содержатся в папке airflow-docker/dags
    │   └── hw_dag.py           # файл dag разрабатывал здесь, а потом перемещал его в папку airflow-docker/dags
    └── requirements.txt - для проекта pycharm в этой папке
	
Вначале тестируем pipeline.py, predict.py в проекте Pycharm в папке airflow_hw - необходимо раскомментировать пути для проекта в pycharm (комменты есть), закомментировать для airflow
Затем комментируем обратно и раскооментируем пути для работы при airflow

🚀 Быстрый старт
Предварительные требования
Docker и Docker Compose
Python 3.8+
Git

Установка и запуск
Клонировать репозиторий:

bash
git clone <repository-url>
cd airflow-ml-project
Запустить Airflow:

bash
cd airflow-docker
docker-compose up -d
Открыть Airflow UI:

Перейти по адресу: http://localhost:8080

Логин: airflow
Пароль: airflow

Запустить DAG:

Найти DAG car_price_prediction в интерфейсе

Включить его (Toggle On)

Запустить вручную (Trigger DAG)

📊 Описание пайплайна
DAG состоит из 4 последовательных задач:

welcome - Тестовая Bash задача

my - Тестовая Python задача

pipeline - Обучение ML модели

Загрузка данных из homework.csv

Предобработка данных (фильтрация, удаление выбросов, создание признаков)

Обучение и сравнение трех моделей:

Logistic Regression

Random Forest

SVM

Сохранение лучшей модели в data/models/

predict - Предсказания на новых данных

Загрузка последней обученной модели

Обработка JSON файлов из data/test/

Сохранение предсказаний в data/predictions/

⚡ Основные сложности и их решения
🐳 1. Проблема: Ошибки при запуске Docker контейнеров
Симптомы:

port is already allocated (порт 8080 занят)

invalid volume specification (неправильные пути монтирования)

Решение:

Убрать из системы контейнеры которые заняли эти порты или

Изменение порта в docker-compose.yml: "8080:8080" → "8088:8080" 

Проверка занятых портов: sudo lsof -i :8080

Корректное указание путей монтирования:

yaml
volumes:
  - /home/user/airflow_hw:/opt/airflow/airflow_hw
📦 2. Проблема: Отсутствие зависимостей в контейнерах
Симптомы:

ModuleNotFoundError: No module named 'sklearn'

ModuleNotFoundError: No module named 'dill'

Решение:

Создание Dockerfile с установкой зависимостей:

dockerfile
FROM apache/airflow:2.7.3
USER airflow
COPY requirements.txt /tmp/requirements.txt
RUN pip install --user -r /tmp/requirements.txt
Корректный requirements.txt для Python 3.8:

txt
scikit-learn==1.3.0
pandas==2.0.3
dill==0.3.7
numpy==1.24.3
🛣️ 3. Проблема: Неправильные пути в контейнерах
Симптомы:

FileNotFoundError при чтении данных

PermissionError при записи файлов

Решение:

Абсолютные пути внутри контейнера:

python
# В pipeline.py и predict.py:
path = '/opt/airflow/airflow_hw'  # вместо os.path.expanduser('~')
Монтирование папки хоста в контейнер:

yaml
# В docker-compose.yml:
volumes:
  - /home/user/airflow_hw:/opt/airflow/airflow_hw
🔐 4. Проблема: Права доступа к файлам
Симптомы:

PermissionError: [Errno 13] Permission denied

Дать права на запись всем
docker exec airflow-docker_airflow-worker_1 chmod -R 777 /opt/airflow/airflow_hw/data/

Или изменить владельца
docker exec airflow-docker_airflow-worker_1 chown -R 50000:0 /opt/airflow/airflow_hw/data/

Проверить
docker exec airflow-docker_airflow-worker_1 ls -la /opt/airflow/airflow_hw/data/

Проверить права
docker exec airflow-docker_airflow-worker_1 ls -la /opt/airflow/airflow_hw/data/models/

Решение: даем права на эту папку (примеры ниже, может есть и другие команды)

bash
Вариант A: Дать всем права на запись
sudo chmod -R 777 ~/airflow_hw/data/

Вариант B: Изменить владельца на airflow (50000)
sudo chown -R 50000:50000 ~/airflow_hw/data/

Вариант C: Добавить права записи для группы
sudo chmod -R g+w ~/airflow_hw/data/

docker exec airflow-docker_airflow-worker_1 chmod -R 777 /opt/airflow/airflow_hw/data/
docker exec airflow-worker chmod 777 /opt/airflow/airflow_hw/data/models/
docker exec airflow-docker_airflow-worker_1 chmod 777 /opt/airflow/airflow_hw/data/predictions/

🔄 5. Проблема: Совместимость версий NumPy
Симптомы:

ModuleNotFoundError: No module named 'numpy._core'

Модель сохранена с NumPy 2.x, а загружается с NumPy 1.x

Решение:

Установка совместимых версий:

txt
# requirements.txt
numpy>=1.24.0,<2.0.0  # для Python 3.8
Исправление в predict.py:

python
# Патч для совместимости
import sys
import numpy
sys.modules['numpy._core'] = sys.modules['numpy.core']
🎯 6. Проблема: Задачи DAG не запускаются
Симптомы:

DAG завершается за 0.01 секунду

Задачи остаются в состоянии "queued"

Решение:

Корректный start_date в прошлом:

python
'start_date': dt.datetime(2022, 6, 10)  # НЕ будущая дата
catchup=False для предотвращения запуска старых DAG

Очистка состояния DAG:

bash
docker-compose exec airflow-webserver airflow dags delete car_price_prediction -y
🐛 7. Проблема: Импорт модулей в DAG
Симптомы:

ModuleNotFoundError: No module named 'modules'

Broken DAG ошибки

Решение:

Добавление пути к модулям в sys.path:

python
import sys
sys.path.insert(0, '/opt/airflow/airflow_hw/modules')
# Импорт БЕЗ префикса modules:
from pipeline import pipeline  # было: from modules.pipeline import pipeline
🛠️ Технические детали
Конфигурация Airflow
Executor: CeleryExecutor (для распределенной обработки)

База данных: PostgreSQL

Брокер сообщений: Redis

Версия Airflow: 2.7.3

ML Модели
Целевая переменная: price_category (категория цены)

Признаки: год, модель, состояние, тип трансмиссии и др.

Алгоритмы: Logistic Regression, Random Forest, SVM

Метрика: Accuracy

Мониторинг
Airflow UI: http://localhost:8080

Flower (мониторинг Celery): http://localhost:5555

Логи: airflow-docker/logs/

📈 Результаты
После успешного запуска:

Обученная модель сохраняется в: airflow_hw/data/models/cars_pipe_YYYYMMDDHHMM.pkl

Предсказания сохраняются в: airflow_hw/data/predictions/predictions_YYYYMMDDHHMM.csv

Лучшая модель: SVM с accuracy ~0.787

🔧 Устранение неполадок
Если DAG не появляется в UI:
bash
docker-compose restart airflow-scheduler
docker-compose exec airflow-webserver airflow dags reserialize
Если задачи не запускаются:
bash
# Проверить логи scheduler
docker-compose logs --tail=50 airflow-scheduler

# Проверить здоровье worker
docker-compose ps | grep worker
Если нет прав на запись:
bash
docker exec airflow-worker chmod -R 777 /opt/airflow/airflow_hw/data/
📝 Лицензия
MIT License

# Проблема с правами вставки файла в папку airflow-docker/dags
в папке airflow-docker в терминале (user этой мой user)
sudo chown -R user:user dags

🙏 Благодарности
Проект разработан в рамках учебного задания с использованием:

Apache Airflow

Scikit-learn

Docker

PostgreSQL и Redis

Статус проекта: ✅ Завершен и рабочий
Последнее обновление: Январь 2026
Автор: Виталий