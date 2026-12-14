# Country Data Project(Capstone Project: End-to-End Country Data Pipeline & Analytics System )

This project collects country information, stores it in SQLite, and provides a
FastAPI service for viewing and managing the data. A Python client can export
the data to CSV and create a population-versus-area chart.

## Local address

- API: [http://127.0.0.1:8001](http://127.0.0.1:8001)
- Swagger UI: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)
- Health check: [http://127.0.0.1:8001/health](http://127.0.0.1:8001/health)

The server and client are configured to use port **8001** by default.

## How it works

1. `scraper.py` fetches country names, capitals, populations and areas from
   [Scrape This Site](https://www.scrapethissite.com/pages/simple/).
2. `database_manager.py` manages the `countries` table in `countries.db`.
   Country names are the primary key.
3. `app.py` provides a REST API for reading, adding, updating and deleting
   countries, as well as viewing statistics.
4. `client.py` retrieves records from the API, displays their statistics, and
   writes `exported_countries.csv` and `population_vs_area.png`.

The API creates the table if necessary, but it does not automatically scrape
or import records. The CSV is an export; editing it does not update the database.

## Setup and run

From PowerShell in the project folder:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Keep the server running and open the Swagger UI link above. In another terminal,
activate the same virtual environment and run the client:

```powershell
.\venv\Scripts\Activate.ps1
python client.py
```

Running the client overwrites the existing CSV and chart in the current
directory. It requires the API to be running and contain country records.

To scrape and insert countries without deleting existing records, run this from
the project folder:

```powershell
python -c "from scraper import scrape_countries; from database_manager import CountryDatabaseManager; db = CountryDatabaseManager(); print('Inserted:', db.insert_many(scrape_countries(20)))"
```

Existing country names are skipped. Scraping requires an internet connection.
Running `database_manager.py` directly is a test that **deletes existing
records** before scraping; use the command above instead to keep them.

## API endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | API information |
| GET | `/health` | Health and record count |
| GET | `/countries` | List countries |
| GET | `/countries/{country_name}` | Find a country |
| POST | `/countries` | Add a country |
| PUT | `/countries/{country_name}` | Update a country |
| DELETE | `/countries/{country_name}` | Delete a country |
| GET | `/statistics` | Population and area statistics |

Use Swagger UI to try these endpoints and see their request formats.

## Viewing the database in DBeaver

Create or open a SQLite connection to the `countries.db` file in this project
folder, then refresh the connection and open the `countries` table. Make sure
DBeaver points to the same file as the API.
