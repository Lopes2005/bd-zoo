# Sample Data and Validation

After creating the Zoo schema and applying the integrity constraints, load the
SQL files in [sql/02_dados/](sql/02_dados/) in filename order. This creates
zones, enclosures, species, animals, then ticket sales and access records.

As an alternative to the individual files, run [ex2_all.sql](ex2_all.sql).
Then run [validate_ex2.sql](tests/02_dados/validate_ex2.sql) against the same
database to verify the sample data.
