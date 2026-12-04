"""One-screen syntax refreshers per exam objective (markdown)."""

CHEATS = {
"modeling-1": """```sql
CREATE DATABASE IF NOT EXISTS shop;
SHOW DATABASES;  USE shop;  DROP DATABASE shop;
```""",
"modeling-2": """```sql
CREATE TABLE db.t
(
    id UInt64, ts DateTime, kind LowCardinality(String), amount Decimal(10,2)
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(ts)        -- optional
ORDER BY (kind, ts);             -- sorting key: always specify it (defaults to () since 25.11)

CREATE TABLE t2 AS t1;                       -- same structure
CREATE TABLE t3 ENGINE = MergeTree ORDER BY tuple() AS SELECT * FROM file('x.csv'); -- from query
DESCRIBE file('x.csv', CSVWithNames);        -- inferred schema
SHOW CREATE TABLE t;  SELECT * FROM system.tables WHERE name = 't';
```""",
"modeling-3": """| need | type |
|---|---|
| small ints | `UInt8/16/32/64`, `Int8…` – smallest that fits |
| few distinct strings | `LowCardinality(String)` / `Enum8` |
| fixed-length codes | `FixedString(N)` |
| seconds / ms timestamps | `DateTime` / `DateTime64(3)`, dates: `Date`, `Date32` |
| money | `Decimal(P,S)` |
| boolean | `Bool` |
| ids | `UUID`, `IPv4`, `IPv6` |
| semi-structured | `Array(T)`, `Map(K,V)`, `Tuple`, `JSON` |

Avoid `Nullable` unless NULL has meaning (extra null-mask column).""",
"modeling-4": """* Sparse primary index: one mark per **granule** (8192 rows).
* Put columns you **filter on** first, **low cardinality → high cardinality**, timestamps usually last.
* Only a **prefix** of the key prunes well.
* Not unique.

```sql
EXPLAIN indexes = 1 SELECT … WHERE service = 'api' AND ts > now() - INTERVAL 1 DAY;
-- look at Granules: selected/total
```""",
"modeling-5": """```sql
CREATE DICTIONARY lab.country_dict
(
    id UInt64,
    name String DEFAULT 'unknown'
)
PRIMARY KEY id
SOURCE(CLICKHOUSE(TABLE 'countries' DB 'lab'))      -- or FILE(path 'x.csv' format 'CSVWithNames'), HTTP(...)
LAYOUT(FLAT())                                       -- HASHED(), COMPLEX_KEY_HASHED() for String/composite keys
LIFETIME(MIN 300 MAX 600);

SELECT dictGet('lab.country_dict', 'name', toUInt64(1));
SELECT dictGetOrDefault('lab.country_dict', 'name', id, 'n/a'), dictHas('lab.country_dict', id);
SELECT * FROM system.dictionaries;                  -- status, layout, lifetime
SYSTEM RELOAD DICTIONARY lab.country_dict;
```""",
"inserting-1": """```sql
INSERT INTO t SELECT * FROM file('data/events.csv', CSVWithNames);
-- clickhouse-client:
--   INSERT INTO t FROM INFILE 'events.csv' FORMAT CSVWithNames
--   clickhouse-client -q "INSERT INTO t FORMAT CSVWithNames" < events.csv
```""",
"inserting-2": """```sql
INSERT INTO t SELECT * FROM s3('https://bucket.s3.region.amazonaws.com/path/file_{0..9}.parquet', 'Parquet');
SELECT * FROM s3('https://…/*.csv.gz', 'CSVWithNames') LIMIT 5;     -- compression auto-detected
DESCRIBE s3('https://…', 'TabSeparatedWithNames');
-- also url(), gcs(), azureBlobStorage()
```""",
"inserting-3": """| format | notes |
|---|---|
| `CSV` | no header |
| `CSVWithNames` | header skipped / used for names |
| `TSV` / `TabSeparated` | no header |
| `TSVWithNames` | header |
| `Parquet` | schema embedded |
| `JSONEachRow` | one JSON per line |

```sql
SELECT * FROM file('f.csv', CSV, 'a UInt32, b String');   -- explicit structure
SET format_csv_delimiter = ';';  SET input_format_skip_unknown_fields = 1;
```""",
"inserting-4": """```sql
INSERT INTO t
SELECT id, lower(email), toDate(parseDateTime(s, '%d-%b-%Y')), upper(cc), cents / 100
FROM file('raw.csv', CSVWithNames, 'id UInt32, email String, s String, cc String, cents UInt32');
-- DEFAULT / MATERIALIZED columns can also derive values at insert time
```""",
"inserting-5": """```sql
INSERT INTO target SELECT cols FROM source WHERE …;
INSERT INTO target (a, b) SELECT x, y FROM source;
CREATE TABLE t2 ENGINE = MergeTree ORDER BY id AS SELECT * FROM t1;
-- Batch ≥ 1000 rows/insert; async_insert=1 for many small producers.
```""",
"analyzing-1": """```sql
SELECT col, count() AS c FROM t
WHERE ts >= '2024-01-01' AND device = 'desktop'
GROUP BY col
HAVING c > 10
ORDER BY c DESC, col
LIMIT 5;

SELECT … ORDER BY k, v DESC LIMIT 2 BY k;     -- top-2 per k
WITH x AS (SELECT …) SELECT … FROM x;          -- CTE;  aliases usable in WHERE
```""",
"analyzing-2": """* Strings: `lower upper length substring(s,off,len) concat splitByChar replaceAll position positionCaseInsensitive startsWith endsWith like ilike match(regex) extract trim`
* URLs: `domain path protocol extractURLParameter`
* Time: `toDate toStartOfHour toStartOfDay toStartOfWeek toMonday toStartOfMonth toStartOfInterval(ts, INTERVAL 15 MINUTE) toYYYYMM formatDateTime dateDiff now() today()`
* Conversion: `toUInt32 toString toDateTime parseDateTimeBestEffort CAST(x AS T)`
* Conditional: `if multiIf coalesce ifNull`""",
"analyzing-3": """```sql
count(), count(DISTINCT x), min, max, sum, avg,
uniq(x) -- approx   uniqExact(x) -- exact   uniqCombined(x)
quantile(0.95)(x)   quantileExact(0.5)(x)   quantiles(0.5, 0.9, 0.99)(x)   median(x)
argMax(arg, val)  argMin(arg, val)  any(x)  topK(5)(x)  groupArray(x)
-- combinators: countIf(c)  sumIf(x, c)  avgIf  uniqIf  sumArray  uniqState / uniqMerge
```""",
"analyzing-4": """```sql
SELECT toStartOfInterval(ts, INTERVAL 15 MINUTE) AS bucket, count(), sum(x)
FROM t WHERE ts >= now() - INTERVAL 1 DAY
GROUP BY bucket ORDER BY bucket
WITH FILL STEP INTERVAL 15 MINUTE;      -- fill gaps

GROUP BY a, b WITH TOTALS;  GROUP BY ROLLUP(a, b);
```""",
"optimizing-1": """```sql
CREATE TABLE target (…) ENGINE = MergeTree ORDER BY …;
CREATE MATERIALIZED VIEW mv TO target AS
SELECT a, b FROM source WHERE kind = 'purchase';
-- Only NEW inserts into `source` flow through; backfill with INSERT … SELECT.
```""",
"optimizing-2": """```sql
-- SummingMergeTree (sums numeric non-key columns at merge)
CREATE TABLE daily (day Date, country String, total UInt64)
ENGINE = SummingMergeTree ORDER BY (day, country);
CREATE MATERIALIZED VIEW daily_mv TO daily AS
SELECT toDate(ts) AS day, country, sum(amount) AS total FROM sales GROUP BY day, country;
SELECT day, sum(total) FROM daily GROUP BY day;          -- always re-aggregate

-- AggregatingMergeTree
CREATE TABLE stats (day Date, users AggregateFunction(uniq, UInt32), p95 AggregateFunction(quantile(0.95), UInt32))
ENGINE = AggregatingMergeTree ORDER BY day;
… SELECT toDate(ts) AS day, uniqState(user_id) AS users, quantileState(0.95)(ms) AS p95 … GROUP BY day;
SELECT day, uniqMerge(users), quantileMerge(0.95)(p95) FROM stats GROUP BY day;
```""",
"optimizing-3": """```sql
ALTER TABLE t ADD PROJECTION p_user (SELECT * ORDER BY user_id);
ALTER TABLE t ADD PROJECTION p_agg (SELECT country, count(), sum(x) GROUP BY country);
ALTER TABLE t MATERIALIZE PROJECTION p_user;     -- build for existing parts
ALTER TABLE t DROP PROJECTION p_user;
-- or inline: CREATE TABLE t (… , PROJECTION p (SELECT * ORDER BY user_id)) …
EXPLAIN SELECT … ;   SELECT * FROM system.projections;  SELECT * FROM system.projection_parts;
```""",
"optimizing-4": """```sql
ALTER TABLE t ADD INDEX idx_dur duration_ms TYPE minmax GRANULARITY 4;
ALTER TABLE t ADD INDEX idx_sc status_code TYPE set(100) GRANULARITY 2;   -- set(0) = unlimited
ALTER TABLE t MATERIALIZE INDEX idx_dur;          -- existing parts
ALTER TABLE t DROP INDEX idx_dur;
-- inline: INDEX idx_dur duration_ms TYPE minmax GRANULARITY 4
SELECT * FROM system.data_skipping_indices WHERE table = 't';
EXPLAIN indexes = 1 SELECT …;
```""",
"dedup-1": """```sql
DELETE FROM t WHERE is_test = 1;                  -- lightweight (masks rows)
ALTER TABLE t DELETE WHERE is_test = 1;           -- heavy mutation (rewrites parts)
ALTER TABLE t DROP PARTITION '202401';            -- cheapest for whole partitions
TRUNCATE TABLE t;
SELECT * FROM system.mutations WHERE table = 't';
-- table with projections: ALTER TABLE t MODIFY SETTING lightweight_mutation_projection_mode = 'drop' | 'rebuild'
```""",
"dedup-2": """```sql
CREATE TABLE users (user_id UInt32, name String, version UInt32)
ENGINE = ReplacingMergeTree(version) ORDER BY user_id;     -- ORDER BY = identity of a row
SELECT * FROM users FINAL;                                 -- dedup at query time
-- with delete flag:  ENGINE = ReplacingMergeTree(version, is_deleted)   (is_deleted UInt8)
-- without version column the LAST inserted row wins
OPTIMIZE TABLE users FINAL;                                -- forces merge (expensive)
```""",
"dedup-3": """```sql
CREATE TABLE sessions (user_id UInt64, pages UInt32, duration UInt32, sign Int8)
ENGINE = CollapsingMergeTree(sign) ORDER BY user_id;
INSERT INTO sessions VALUES (1, 5, 146,  1);                 -- state
INSERT INTO sessions VALUES (1, 5, 146, -1), (1, 6, 185, 1); -- cancel old + new state
SELECT user_id, sum(pages * sign) AS pages, sum(duration * sign) AS duration
FROM sessions GROUP BY user_id HAVING sum(sign) > 0;
-- Order matters (cancel after state) → otherwise VersionedCollapsingMergeTree(sign, version)
```""",
}
