# SQL and API Source Map

Initialize the Zoo schema from the BDist environment before loading these scripts.
Use a development database and stop on SQL errors.

1. Apply the integrity constraints in [01_integridade](../exercicios/01_integridade/).
2. Load [02_dados](../exercicios/02_dados/) in filename order: zones, enclosures,
   species, animals, then ticket sales and access.
3. Run the [integrity checks](../tests/01_integridade/) and
   [data validation](../tests/02_dados/validate_ex2.sql).
4. Run the [data engineering scripts](../exercicios/04_engenharia_dados/) in
   filename order to create the sales view and populate profitability.
5. Run the [analytics queries](../exercicios/05_consultas/), then use the
   [index scripts](../exercicios/06_indices/) for query-plan comparisons.

The runnable API is in [app/app.py](../app/app.py). The
[application exercises](../exercicios/03_desenvolvimento_app/) contain the
individual implementations used during development.
