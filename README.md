# Zoo Database and Analytics

A PostgreSQL database and Flask API for a fictional zoo. The API handles
ticket sales and enclosure votes. SQL scripts enforce data integrity,
load sample data, and analyze attendance and revenue.

| Path | Contents |
| --- | --- |
| [app/](app/) | Flask API |
| [exercicios/](exercicios/) | Constraints, sample data, analytics queries and indexes |
| [tests/](tests/) | SQL validation scripts |
| [docs/notebook-map.md](docs/notebook-map.md) | Source map and SQL execution order |

## Run the API

Use Python 3.13 and a PostgreSQL development database you control. Set
DATABASE_URL to point to it. The data-backed routes require the Zoo schema
from the BDist environment.

~~~sh
cd app
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m flask --app app run
~~~

In another terminal, run the health check.

~~~sh
curl -fsS http://127.0.0.1:5000/ping
~~~

Expected response: a JSON object with message "pong!" and status "success".
This checks the API process. To validate the SQL and data-backed routes,
initialize the Zoo schema and load the scripts in the order listed in the
[source map](docs/notebook-map.md).

## Credits

Lopes wrote the integrity constraints, database population, analytics queries
and indexes. Esteves developed the Flask application features. Santiago worked
on the data engineering scripts. The Flask starter code is credited to the
BDist Development Team. See the [app license](app/LICENSE.md).
