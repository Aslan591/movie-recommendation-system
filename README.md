# Movie Recommendation System API

ML Engineer portfolio project for personalized movie recommendations based on **collaborative filtering** and **matrix factorization**.

🇬🇧 English version below
---
## 🇷🇺 Русская версия
## О проекте


Основная цель проекта — показать не только backend-часть, но и полный ML workflow:
- хранение данных в PostgreSQL,
- обучение рекомендательной модели,
- сохранение артефактов модели,
- переобучение модели,
- выдача персональных рекомендаций через API,
- логирование результатов рекомендаций.

В качестве основной модели используется **Matrix Factorization** через **Surprise SVD**.

Проект строится вокруг идеи, что у нас есть **user-item interactions**:
- пользователь ставит оценки фильмам,
- система обучается на этих оценках,
- модель предсказывает, какие фильмы пользователь, скорее всего, оценит выше,
- API возвращает top-N рекомендаций.

---

## Основные возможности

Проект умеет:
- создавать пользователей,
- хранить фильмы,
- хранить оценки пользователей,
- получать список фильмов и оценки,
- обучать стартовую рекомендательную модель,
- переобучать модель на обновленных данных,
- хранить metadata по версиям модели,
- получать активную модель,
- генерировать персональные рекомендации,
- сохранять recommendation logs,
- работать как через REST API, так и через web-интерфейс.

---

## ML-идея проекта

В основе лежит **collaborative filtering**.

Смысл такой:
- строки матрицы — пользователи,
- столбцы — фильмы,
- значения — рейтинги,
- модель учится находить скрытые латентные факторы пользователей и фильмов,
- затем по этим факторам предсказывает рейтинг для еще не просмотренных фильмов.

Используемая модель:
- **Surprise SVD**

---

## Технологии

- **Python 3.11**
- **FastAPI**
- **PostgreSQL**
- **SQLAlchemy**
- **Pydantic / pydantic-settings**
- **Alembic**
- **pandas**
- **scikit-surprise**
- **Docker / Docker Compose**
- **Jinja2 / Starlette templates**

---

## Структура проекта

```text
movie-recommender-api/
│
├── app/
│   ├── main.py
│   ├── dependencies.py
│   │
│   ├── api/
│   │   ├── router.py
│   │   └── routes/
│   │       ├── health.py
│   │       ├── users.py
│   │       ├── movies.py
│   │       ├── ratings.py
│   │       ├── recommendations.py
│   │       ├── recommendation_logs.py
│   │       └── model_metadata.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── db/
│   │   ├── base.py
│   │   ├── init_db.py
│   │   ├── session.py
│   │   └── models.py
│   │
│   ├── schemas/
│   │   ├── user.py
│   │   ├── movie.py
│   │   ├── rating.py
│   │   ├── recommendation.py
│   │   ├── recommendation_log.py
│   │   └── model_metadata.py
│   │
│   ├── services/
│   │   ├── user_service.py
│   │   ├── movie_service.py
│   │   ├── rating_service.py
│   │   ├── recommendation_service.py
│   │   ├── recommendation_log_service.py
│   │   └── model_metadata_service.py
│   │
│   ├── repositories/
│   │   ├── user_repository.py
│   │   ├── movie_repository.py
│   │   ├── rating_repository.py
│   │   ├── recommendation_repository.py
│   │   ├── recommendation_log_repository.py
│   │   └── model_metadata_repository.py
│   │
│   ├── ml/
│   │   ├── recommender.py
│   │   ├── trainer.py
│   │   ├── inference.py
│   │   ├── dataset.py
│   │   └── artifacts.py
│   │
│   └── web/
│
├── scripts/
│   ├── seed_data.py
│   ├── train_model.py
│   └── retrain_model.py
│
├── artifacts/
│   ├── models/
│   └── metadata/
│
├── alembic/
│   └── versions/
│
├── data/
│
│
├── tests/
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
├── .env
└── README.md
```

---

## Архитектура

Проект разделен на несколько уровней:

### 1. API layer
Маршруты FastAPI принимают запросы и возвращают ответы.

Примеры:
- `/health`
- `/users`
- `/movies`
- `/ratings`
- `/recommendations`
- `/recommendation-logs`
- `/model-metadata`

### 2. Service layer
Содержит бизнес-логику.

Например:
- проверка, существует ли пользователь,
- проверка активной модели,
- подготовка рекомендаций,
- создание логов рекомендаций.

### 3. Repository layer
Работает напрямую с базой данных.

Смысл этого слоя:
- убрать SQLAlchemy-запросы из роутеров,
- упростить читаемость кода,
- сделать архитектуру более чистой.

### 4. ML layer
Отвечает за:
- подготовку датасета,
- обучение модели,
- inference,
- сохранение и загрузку model artifacts,
- сохранение metadata файлов.

### 5. DB layer
PostgreSQL + SQLAlchemy models + Alembic migrations.

---

## База данных

Основные сущности:
- **users** — пользователи,
- **movies** — фильмы,
- **ratings** — оценки пользователей,
- **recommendation_logs** — история выданных рекомендаций,
- **model_metadata** — информация о версиях моделей.

Это нужно не только для хранения данных, но и для ML pipeline:
- ratings используются для обучения,
- model_metadata хранит активную модель,
- recommendation_logs позволяют отслеживать, что именно было рекомендовано пользователю.

---

## Конфигурация

Настройки берутся из `.env`.

Пример:

```env
APP_NAME='Movie Recommendation System API'
DEBUG=True
DATABASE_URL=postgresql://postgres:postgres123@db:5432/movies_db
MODELS_DIR=artifacts/models
METADATA_DIR=artifacts/metadata
MODEL_PATH=artifacts/models/recommender.pkl
SECRET_KEY=secretkey123
```

---

## Alembic migrations

Для схемы базы данных используется **Alembic**.

Это значит, что структура БД создается и изменяется через миграции, а не вручную.

Применение миграций:

```bash
alembic upgrade head
```

В Docker Compose это уже встроено в команду запуска приложения.

---

## Скрипты и workflow проекта

Это важная часть проекта.

Работа с проектом строится не только через API, но и через отдельные **scripts**, которые отвечают за данные и модель.

### 1. `scripts/seed_data.py`
Загружает данные MovieLens 1M в базу данных.

Что делает:
- читает `movies.dat` и `ratings.dat`,
- очищает названия фильмов,
- извлекает `release_year`,
- загружает пользователей,
- загружает фильмы,
- загружает рейтинги,
- синхронизирует sequence для `users`.

### 2. `scripts/train_model.py`
Делает **первичное обучение** модели.

Что делает:
- берет рейтинги из БД,
- строит train/test split,
- оценивает модель,
- обучает финальную модель на полном датасете,
- сохраняет `.pkl` artifact,
- сохраняет metadata JSON,
- создает запись в `model_metadata`,
- делает эту модель активной.

Стартовая версия модели:
- `svd-v1`

### 3. `scripts/retrain_model.py`
Делает **переобучение** модели на обновленных данных.

Что делает:
- формирует новую version string с timestamp,
- обучает новую модель,
- деактивирует старую активную модель,
- создает новую запись в `model_metadata`,
- помечает новую модель как active.

Именно через эти скрипты реализован основной ML lifecycle проекта.

---

## Artifacts

Проект сохраняет артефакты в папку `artifacts/`.

### `artifacts/models/`
Здесь лежат сохраненные модели `.pkl`.

### `artifacts/metadata/`
Здесь лежат metadata-файлы по обучению модели.

Это полезно для:
- воспроизводимости,
- отслеживания версий,
- разделения обучения и inference,

---

## Обучение модели

Обучение идет через `app/ml/trainer.py`.

Pipeline выглядит так:
1. загрузить рейтинги из БД,
2. превратить их в pandas DataFrame,
3. построить Surprise dataset,
4. сделать train/test split,
5. оценить качество,
6. обучить финальную модель на полном датасете,
7. сохранить artifact,
8. сохранить metadata.

Во время обучения считаются метрики:
- **RMSE**
- **MAE**

---

## Inference и рекомендации

Генерация рекомендаций устроена так:

1. API получает `user_id`.
2. Проверяется, существует ли пользователь.
3. Находится активная модель в `model_metadata`.
4. Из БД берутся фильмы, которые пользователь еще не оценивал.
5. Модель предсказывает рейтинг для candidate movies.
6. Сортируются top-N фильмов.
7. Результат возвращается пользователю.
8. Дополнительно создается recommendation log.

Таким образом проект показывает полный путь:
**data -> training -> artifact -> active model -> inference -> logged recommendations**

---

## API endpoints

### Health

```http
GET /health
```

### Users

```http
POST /users/
GET /users/{user_id}
```

### Movies

```http
POST /movies/
GET /movies/
GET /movies/{movie_id}
```

### Ratings

```http
POST /ratings/
GET /ratings/
GET /ratings/users/{user_id}
```

### Recommendations

```http
GET /recommendations/users/{user_id}?limit=10
```

### Recommendation logs

```http
POST /recommendation-logs/
GET /recommendation-logs/
GET /recommendation-logs/users/{user_id}
GET /recommendation-logs/{log_id}
```

### Model metadata

```http
POST /model-metadata/
GET /model-metadata/
GET /model-metadata/active
GET /model-metadata/{model_version}
```

---

## Локальный запуск без Docker

### 1. Установить зависимости

```bash
pip install -r requirements.txt
```

### 2. Настроить `.env`

Создай `.env` по примеру `.env.example`.

### 3. Применить миграции

```bash
alembic upgrade head
```

### 4. Загрузить MovieLens данные в БД

```bash
python -m scripts.seed_data
```

### 5. Обучить первую модель

```bash
python -m scripts.train_model
```

### 6. Запустить приложение

```bash
uvicorn app.main:app --reload
```

---

## Запуск через Docker Compose

### 1. Собрать и поднять контейнеры

```bash
docker compose up --build
```

### 2. Если нужно вручную вызвать скрипты внутри контейнера

Seed данных:

```bash
docker compose exec app python -m scripts.seed_data
```

Первичное обучение:

```bash
docker compose exec app python -m scripts.train_model
```

Переобучение:

```bash
docker compose exec app python -m scripts.retrain_model
```

### 3. Приложение будет доступно по адресу

```text
http://localhost:8000
```

---

## Пример жизненного цикла проекта

Типичный сценарий работы:

1. Поднять PostgreSQL и FastAPI.
2. Применить Alembic migrations.
3. Загрузить MovieLens 1M в БД через `seed_data.py`.
4. Обучить стартовую модель через `train_model.py`.
5. Создать новых пользователей через API или web UI.
6. Добавлять новые рейтинги.
7. Получать рекомендации через `/recommendations/users/{user_id}`.
8. При накоплении новых данных запускать `retrain_model.py`.
9. Использовать новую активную модель для inference.

---

## Возможные улучшения

Что можно добавить дальше:
- автоматическое retraining по расписанию,
- cold-start стратегию для новых пользователей,
- implicit feedback модель,
- A/B testing разных рекомендательных моделей,
- мониторинг качества модели,
- отдельный endpoint для ручного retrain,
- CI/CD и автотесты в pipeline.

---

## Автор

Portfolio project by **Aslan Iakupov**.

---

## 🇬🇧 English version


## About the Project

This is a **junior / junior+ ML Engineer** portfolio project.

The main goal is to demonstrate not only backend development, but also a complete ML workflow:
- PostgreSQL data storage,
- recommendation model training,
- model artifact persistence,
- model retraining,
- personalized recommendation serving through API,
- recommendation result logging.

The core recommendation model is **Matrix Factorization** implemented with **Surprise SVD**.

The system is built around **user-item interactions**:
- users rate movies,
- the system trains on these ratings,
- the model predicts which unseen movies a user is likely to rate highly,
- the API returns top-N recommendations.

---

## Main Features

The project supports:
- user creation,
- movie storage,
- user rating storage,
- listing movies and ratings,
- initial recommendation model training,
- model retraining on updated data,
- model version metadata storage,
- active model retrieval,
- personalized recommendation generation,
- recommendation log storage,
- both REST API and web interface usage.

---

## ML Idea

The project is based on **collaborative filtering**.

The idea is simple:
- rows of the matrix represent users,
- columns represent movies,
- values represent ratings,
- the model learns latent factors for users and movies,
- those factors are then used to predict ratings for unseen movies.

Model used:
- **Surprise SVD**
---

## Tech Stack

- **Python 3.11**
- **FastAPI**
- **PostgreSQL**
- **SQLAlchemy**
- **Pydantic / pydantic-settings**
- **Alembic**
- **pandas**
- **scikit-surprise**
- **Docker / Docker Compose**
- **Jinja2 / Starlette templates**

---

## Project Structure

```text
movie-recommender-api/
│
├── app/
│   ├── main.py
│   ├── dependencies.py
│   │
│   ├── api/
│   │   ├── router.py
│   │   └── routes/
│   │       ├── health.py
│   │       ├── users.py
│   │       ├── movies.py
│   │       ├── ratings.py
│   │       ├── recommendations.py
│   │       ├── recommendation_logs.py
│   │       └── model_metadata.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── db/
│   │   ├── base.py
│   │   ├── init_db.py
│   │   ├── session.py
│   │   └── models.py
│   │
│   ├── schemas/
│   │   ├── user.py
│   │   ├── movie.py
│   │   ├── rating.py
│   │   ├── recommendation.py
│   │   ├── recommendation_log.py
│   │   └── model_metadata.py
│   │
│   ├── services/
│   │   ├── user_service.py
│   │   ├── movie_service.py
│   │   ├── rating_service.py
│   │   ├── recommendation_service.py
│   │   ├── recommendation_log_service.py
│   │   └── model_metadata_service.py
│   │
│   ├── repositories/
│   │   ├── user_repository.py
│   │   ├── movie_repository.py
│   │   ├── rating_repository.py
│   │   ├── recommendation_repository.py
│   │   ├── recommendation_log_repository.py
│   │   └── model_metadata_repository.py
│   │
│   ├── ml/
│   │   ├── recommender.py
│   │   ├── trainer.py
│   │   ├── inference.py
│   │   ├── dataset.py
│   │   └── artifacts.py
│   │
│   └── web/
│
├── scripts/
│   ├── seed_data.py
│   ├── train_model.py
│   └── retrain_model.py
│
├── artifacts/
│   ├── models/
│   └── metadata/
│
├── alembic/
│   └── versions/
│
├── data/
│   
│
├── tests/
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
├── .env
└── README.md
```

---

## Architecture

The project is split into several layers.

### 1. API layer
FastAPI routes receive requests and return responses.

Examples:
- `/health`
- `/users`
- `/movies`
- `/ratings`
- `/recommendations`
- `/recommendation-logs`
- `/model-metadata`

### 2. Service layer
Contains business logic.

Examples:
- checking whether a user exists,
- checking whether an active model exists,
- building recommendation responses,
- creating recommendation logs.

### 3. Repository layer
Works directly with the database.

Purpose of this layer:
- keep SQLAlchemy queries out of routers,
- improve readability,
- make the architecture cleaner.

### 4. ML layer
Responsible for:
- dataset preparation,
- model training,
- inference,
- model artifact save/load logic,
- metadata file generation.

### 5. DB layer
PostgreSQL + SQLAlchemy models + Alembic migrations.

---

## Database

Main entities:
- **users**
- **movies**
- **ratings**
- **recommendation_logs**
- **model_metadata**

The database is not just for storage. It is part of the ML pipeline:
- ratings are used for training,
- model metadata stores the active model,
- recommendation logs keep track of what was recommended to each user.

---

## Configuration

Settings are loaded from `.env`.

Example:

```env
APP_NAME='Movie Recommendation System API'
DEBUG=True
DATABASE_URL=postgresql://postgres:postgres123@db:5432/movies_db
MODELS_DIR=artifacts/models
METADATA_DIR=artifacts/metadata
MODEL_PATH=artifacts/models/recommender.pkl
SECRET_KEY=secretkey123
```

---

## Alembic Migrations

The database schema is managed with **Alembic**.

This means the database structure is created and updated through migrations instead of manual changes.

Apply migrations with:

```bash
alembic upgrade head
```

In Docker Compose, this is already included in the app startup command.

---

## Scripts and Project Workflow

This is a very important part of the project.

The system is not driven only by API routes. It also relies on dedicated **scripts** for data preparation and model lifecycle management.

### 1. `scripts/seed_data.py`
Loads MovieLens 1M data into the database.

What it does:
- reads `movies.dat` and `ratings.dat`,
- cleans movie titles,
- extracts `release_year`,
- inserts users,
- inserts movies,
- inserts ratings,
- synchronizes the `users` sequence.

### 2. `scripts/train_model.py`
Performs **initial model training**.

What it does:
- loads ratings from the database,
- builds a train/test split,
- evaluates the model,
- trains the final model on the full dataset,
- saves a `.pkl` artifact,
- saves a metadata JSON file,
- creates a record in `model_metadata`,
- marks the model as active.

Initial model version:
- `svd-v1`

### 3. `scripts/retrain_model.py`
Performs **model retraining** on updated data.

What it does:
- builds a new timestamp-based version string,
- trains a new model,
- deactivates the previously active model,
- creates a new `model_metadata` record,
- marks the new model as active.

These scripts implement the core ML lifecycle of the project.

---

## Artifacts

The project saves artifacts inside `artifacts/`.

### `artifacts/models/`
Contains serialized model files (`.pkl`).

### `artifacts/metadata/`
Contains metadata files generated during training.

This is useful for:
- reproducibility,
- version tracking,
- clean separation between training and inference,
- showcasing a real ML pipeline in a portfolio project.

---

## Model Training

Training is implemented in `app/ml/trainer.py`.

The pipeline looks like this:
1. load ratings from the database,
2. convert them into a pandas DataFrame,
3. build a Surprise dataset,
4. create a train/test split,
5. evaluate the model,
6. train the final model on the full dataset,
7. save the artifact,
8. save metadata.

Training metrics:
- **RMSE**
- **MAE**

---

## Inference and Recommendations

Recommendation generation works like this:

1. API receives `user_id`.
2. The system checks whether the user exists.
3. The active model is loaded from `model_metadata`.
4. Candidate movies not yet rated by the user are fetched from the database.
5. The model predicts scores for candidate movies.
6. Top-N movies are selected.
7. The response is returned to the user.
8. A recommendation log is stored.

So the project demonstrates the full path:
**data -> training -> artifact -> active model -> inference -> logged recommendations**

---

## API Endpoints

### Health

```http
GET /health
```

### Users

```http
POST /users/
GET /users/{user_id}
```

### Movies

```http
POST /movies/
GET /movies/
GET /movies/{movie_id}
```

### Ratings

```http
POST /ratings/
GET /ratings/
GET /ratings/users/{user_id}
```

### Recommendations

```http
GET /recommendations/users/{user_id}?limit=10
```

### Recommendation logs

```http
POST /recommendation-logs/
GET /recommendation-logs/
GET /recommendation-logs/users/{user_id}
GET /recommendation-logs/{log_id}
```

### Model metadata

```http
POST /model-metadata/
GET /model-metadata/
GET /model-metadata/active
GET /model-metadata/{model_version}
```

---

## Local Run Without Docker

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure `.env`

Create `.env` from `.env.example`.

### 3. Apply migrations

```bash
alembic upgrade head
```

### 4. Load MovieLens data into the database

```bash
python -m scripts.seed_data
```

### 5. Train the first model

```bash
python -m scripts.train_model
```

### 6. Run the app

```bash
uvicorn app.main:app --reload
```

---

## Run with Docker Compose

### 1. Build and start containers

```bash
docker compose up --build
```

### 2. Run scripts manually inside the container if needed

Seed data:

```bash
docker compose exec app python -m scripts.seed_data
```

Initial training:

```bash
docker compose exec app python -m scripts.train_model
```

Retraining:

```bash
docker compose exec app python -m scripts.retrain_model
```

### 3. The application will be available at

```text
http://localhost:8000
```

---

## Example Project Lifecycle

Typical workflow:

1. Start PostgreSQL and FastAPI.
2. Apply Alembic migrations.
3. Load MovieLens 1M into the database with `seed_data.py`.
4. Train the initial model with `train_model.py`.
5. Create new users through API or web UI.
6. Add new ratings.
7. Get recommendations from `/recommendations/users/{user_id}`.
8. Retrain the model as more ratings accumulate using `retrain_model.py`.
9. Serve inference from the new active model.

---


## Possible Improvements

Potential future improvements:
- scheduled automatic retraining,
- cold-start strategy for new users,
- implicit feedback model,
- A/B testing between recommender models,
- model quality monitoring,
- dedicated manual retrain endpoint,
- CI/CD and automated testing pipeline.

---

## Author

Portfolio project by **Aslan Iakupov**.
