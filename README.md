# Zoo Database and Analytics

A PostgreSQL database and Flask API for a fictional zoo, developed for the
Databases course at Instituto Superior Técnico. The project covers integrity
constraints, sample data, ticket sales, enclosure votes, and SQL analysis of
attendance and revenue.

| Path | Contents |
| --- | --- |
| [app/](app/) | Flask API |
| [exercicios/](exercicios/) | Constraints, sample data, analytics queries and indexes |
| [tests/](tests/) | SQL validation scripts |
| [docs/notebook-map.md](docs/notebook-map.md) | Source map and SQL execution order |

## Run the API

Use Python 3.13 and the course PostgreSQL environment. Set DATABASE_URL
to a development database you control. The database routes need the
course's Zoo schema, which was distributed with its environment.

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
