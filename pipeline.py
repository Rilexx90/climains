import requests
import logging
import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
import pandas as pd
import ast
from typing import Optional
import json
import time

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

BASE_URL = "http://api.weatherstack.com/current"
LOCATIONS = ["Abuja", "Ibadan", "Kano", "Kaduna", "Lagos"]
API_KEY = os.getenv("API_KEY")

def extract() -> Optional[List[Dict[str, Any]]]:
    """
    Fetches current weather data for predefined locations using a requests session.

    Returns:
        list: A list of JSON responses if successful, otherwise None.
    """
    resp_json = []

    # Use a session for efficient persistent parameters and connection pooling
    with requests.Session() as session:
        session.params = {"access_key": API_KEY} # Set default parameters for all requests

        for location in LOCATIONS:
            try:
                # The 'query' parameter is added to the session's default params
                params = {"query": location}
                # Use the session to make the request
                resp = session.get(BASE_URL, params=params)

                # Raise an HTTPError for bad status codes (4xx or 5xx)
                resp.raise_for_status()

                data = resp.json()
                resp_json.append(data)
                logging.info(f"Successfully fetched data for {location}")

            except requests.exceptions.HTTPError as http_err:
                logging.error(f"HTTP error occurred for {location}: {http_err}")
            except requests.exceptions.RequestException as req_err:
                # Catches other request errors (e.g., connection, timeout)
                logging.error(f"Request error occurred for {location}: {req_err}")
            except ValueError:
                # Catches JSON decoding errors
                logging.error(f"Failed to decode JSON for {location}")

            time.sleep(1)
            
    return resp_json


def transform(data: List[Dict[str, Any]]) -> str:
    """
    Transforms a list of raw weather API JSON dictionaries into a list of cleaned, 
    flat dictionaries.

    Args:
        data: A list of raw weather API response dictionaries.

    Returns:
        A list of dictionaries containing selected weather metrics.
    """

    # Add this logic to handle the incoming string using ast.literal_eval
    if isinstance(data, str):
        print("DEBUG: Input is a string, attempting to evaluate as a Python literal using ast.literal_eval.")
        try:
            # Use ast.literal_eval instead of json.loads
            data = ast.literal_eval(data) 
        except (ValueError, SyntaxError) as e:
            # Catch errors if the string isn't a valid Python literal structure
            print(f"ERROR: Failed to evaluate string with ast.literal_eval: {e}")
            raise ValueError(f"Input data was a string but could not be converted to a Python list/dict: {e}")

    cleaned_data = [
        {
            "City": item['location']['name'],
            "Region": item['location']['region'],
            "Temperature": item['current']['temperature'],
            "Humidity": item['current']['humidity'],
            "Wind Degree": item['current']['wind_degree'],
            "Wind Speed (kph)": item['current']['wind_speed'],
            "Wind Direction": item['current']['wind_dir'],
            "Date": item['location']['localtime']
        }
        for item in data
    ]
    # Write the data to pickle
    with open("cleaned_data.pkl", "wb") as f:
        pd.to_pickle(cleaned_data, f)
        logging.info("Cleaned data written to cleaned_data.pkl")

    # return the location of the pickle file on the computer
    return "cleaned_data.pkl"

def load(data_path: str) -> Optional[int]:
    """
    Loads a DataFrame into a PostgreSQL database table named 'daily_weather'.

    Args:
        df: The pandas DataFrame to load.

    Returns:
        The number of rows loaded, or None if an error occurred.
    """
    if isinstance(data_path, str):
        # Load the cleaned data from pickle
        with open(data_path, "rb") as f:
            cleaned_data = pd.read_pickle(f)
            cleaned_data = pd.DataFrame(cleaned_data)
            print(cleaned_data.head())
            logging.info(f"Loaded cleaned data from {data_path}")
    else:
        logging.error("Invalid data_path provided, expected a string path to pickle file.")
        return None

    conn_string: Optional[str] = os.getenv("POSTGRES_STRING")
    if not conn_string:
        logging.error("POSTGRES_STRING environment variable not set.")
        return None

    engine: Engine = create_engine(conn_string)
    rows_loaded = None

    try:
        # Use a context manager for reliable connection handling
        with engine.connect() as connection:
            logging.info("Database connection established successfully.")
            
            
            cleaned_data.to_sql(
                name="daily_weather", 
                con=connection, 
                if_exists="append", 
                index=False # Assuming your DataFrame index is not relevant for the SQL table
            )
            rows_loaded = len(cleaned_data)
            logging.info(f"Successfully loaded {rows_loaded} rows into 'daily_weather'.")
            
    except Exception as e:
        logging.error(f"Failed to load data into the database: {e}")
    

    return rows_loaded

if __name__ == "__main__":
    raw = extract()
    path = transform(raw)
    rows = load(path)
    print("rows loaded:", rows)