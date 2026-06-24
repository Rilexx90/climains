# Climains — Weather ETL Pipeline

This is a class project I built to learn data engineering concepts. It automatically pulls live weather data for 5 Nigerian cities every hour, cleans it up, and stores it in a database — all without me having to do anything once it's running.

## What it does

Every hour, the pipeline:
1. Calls the weatherstack API to get current weather for **Abuja, Ibadan, Kano, Kaduna and Lagos**
2. Flattens the raw JSON into clean, structured records
3. Appends the records into a PostgreSQL table called `daily_weather`

## Tools used

- **requests** — to call the weatherstack API
- **pandas** — to clean and structure the data
- **SQLAlchemy + psycopg2** — to connect to and load into PostgreSQL
- **Apache Airflow** — to schedule and automate the whole pipeline

## How to run it yourself

1. Clone this repo
2. Create and activate a virtual environment
3. Install dependencies: `pip install -r requirements.txt`
4. Create a `.env` file with your `API_KEY` and `POSTGRES_STRING`
5. Start Airflow: `airflow standalone`
6. Open http://localhost:8080 and trigger the `weather_etl_pipeline` DAG
