# SQL Concept Map

| SQL / SQLite concept | Where demonstrated |
|---|---|
| DDL, DML, CRUD | `sql/01_schema.sql`, generator |
| Primary/foreign keys, UNIQUE, CHECK, NOT NULL | schema |
| STRICT tables | schema |
| WHERE, ORDER BY, LIMIT | analytics queries |
| GROUP BY, HAVING, aggregates | views and analytics |
| CASE, NULLIF, COALESCE | views and analytics |
| INNER JOIN, LEFT JOIN | views and analytics |
| EXISTS / NOT EXISTS | analytics query 9 |
| CTEs | analytics queries 2, 3, 4, 5, 6, 8 |
| Recursive CTE | analytics query 10 |
| Window functions | RANK, LAG, running total |
| Date functions | monthly and cohort analysis |
| Views | `sql/03_views.sql` |
| Indexes | `sql/02_indexes_triggers.sql` |
| Triggers | audit logging |
| Transactions | generator uses transaction context |
| PRAGMA | connection setup and runner |
| EXPLAIN QUERY PLAN | runner |
| UPSERT | recommended extension exercise |
| FTS5 | optional customer full-text search setup |
| JSON1 | JSON validation constraint and event properties |

## SQLite notes

- SQLite does not support `RIGHT JOIN` in all older versions; a right-side result can be expressed by reversing table order in a `LEFT JOIN`.
- SQLite has no stored-procedure language built in. Encapsulate reusable workflows in Python functions and SQL views.
- SQLite uses dynamic typing by default; `STRICT` tables provide stronger type enforcement.
- FTS5 and JSON support depend on the SQLite build. The project treats FTS5 as optional and checks JSON validity in the schema.
- SQLite does not provide server-style table partitioning. Date-based indexes and summary tables are appropriate alternatives for this project.
