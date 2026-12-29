# Query performance notes

Measured with `EXPLAIN ANALYZE` on a temporary table of 100,000 synthetic employees. Each query was run once. Full output: `performance-output.txt`.

| Query | Method | Time |
|---|---|---|
| Profile with manager name | Index Scan, twice | 0.54 ms |
| Who reports to a manager, no index | Seq Scan | 36.37 ms |
| Who reports to a manager, with index | Index Scan | 0.07 ms |
| First page (offset 0) | Reads 10 rows | 0.20 ms |
| Page far at the end (offset 90,000) | Reads 90,010 rows | 48.53 ms |

Change made: an index on `employees.manager_employee_id`.

## Why is the query faster with an index?

Without an index, PostgreSQL checks all 100,000 rows. With the index, it goes straight to the 10 matching rows.

## Why is the last page slower than the first page?

PostgreSQL has to read and skip 90,000 rows before it can return the 10 rows of the last page. The first page reads only 10 rows.

## Why is the limit capped at 100?

It stops one request from asking for a huge number of rows, which would keep the database busy and slow the API for everyone.
