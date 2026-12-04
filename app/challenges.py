"""Hands-on challenges. Each maps to an exam objective (see crawler/topics.py).

Fields
  id, objective, title, difficulty (1-3), minutes
  prompt     markdown shown to the learner
  setup      SQL statements run in a clean sandbox (database `lab`, cwd-relative `data/` folder)
  checks     list of {msg, sql, expect | expect_sql, pre?}  - sql result must equal expectation
  answer     optional reference SELECT; the learner's last statement is compared against it
  ordered    compare `answer` rows order-sensitively
  tolerance  optional relative tolerance for numeric values in the `answer` comparison (for approximate
             functions like uniq/quantile). Default: whole numbers exact, fractions within 0.01
  solution   list of statements (the last one is the learner query when `answer` is set)
  hint, needs_internet
"""

W = "SETTINGS engine_file_truncate_on_insert=1"

HITS = [
    "CREATE TABLE lab.hits (id UInt64, user_id UInt32, ts DateTime, url String, duration_ms UInt32, "
    "country LowCardinality(String), device LowCardinality(String)) ENGINE = MergeTree ORDER BY ts",
    "INSERT INTO lab.hits SELECT number, number % 1000, toDateTime('2024-01-01 00:00:00') + number * 37, "
    "concat('https://example.com/', ['home','products/shoes','products/hats','blog/ClickHouse','checkout'][1 + number % 5]), "
    "(number * 7919) % 5000, ['US','DE','JP','BR','IN'][1 + (number % 7) % 5], "
    "['mobile','desktop','tablet'][1 + (number % 11) % 3] FROM numbers(100000)",
]

EVENTS = [
    "CREATE TABLE lab.events (event_id UInt32, user_id UInt32, event_type LowCardinality(String), "
    "amount Decimal(10,2), created_at DateTime) ENGINE = MergeTree ORDER BY (user_id, created_at)",
    "INSERT INTO lab.events SELECT number, number % 500, ['view','click','purchase','refund'][1 + number % 4], "
    "toDecimal64((number * 37) % 20000 / 100, 2), toDateTime('2024-02-01 00:00:00') + number * 61 FROM numbers(50000)",
]

SALES = [
    "CREATE TABLE lab.sales (sale_time DateTime, user_id UInt32, country LowCardinality(String), product String, "
    "amount UInt32) ENGINE = MergeTree ORDER BY sale_time",
    "INSERT INTO lab.sales SELECT toDateTime('2024-05-01 00:00:00') + number * 43, number % 700, "
    "['US','DE','JP','BR','IN'][1 + number % 5], ['pen','book','lamp','desk'][1 + number % 4], "
    "5 + (number * 17) % 200 FROM numbers(20000)",
]

CHALLENGES = [
    # ───────────────────────── Modeling data ─────────────────────────
    {
        "id": "m1-create-db", "objective": "modeling-1", "title": "Create a database", "difficulty": 1, "minutes": 2,
        "prompt": "Create a database named **`shop`** (default engine).",
        "setup": [],
        "checks": [
            {"msg": "database `shop` exists", "sql": "SELECT count() FROM system.databases WHERE name = 'shop'", "expect": 1},
            {"msg": "uses the default Atomic engine", "sql": "SELECT engine FROM system.databases WHERE name = 'shop'", "expect": "Atomic"},
        ],
        "solution": ["CREATE DATABASE shop"],
        "hint": "`CREATE DATABASE [IF NOT EXISTS] name`. Verify with `SHOW DATABASES`.",
    },
    {
        "id": "m2-csv-table", "objective": "modeling-2", "title": "Create a table matching a CSV file", "difficulty": 2, "minutes": 6,
        "prompt": (
            "A file `data/trips.csv` (CSV **with header**) was generated for you.\n\n"
            "1. Inspect it: `DESCRIBE file('data/trips.csv', CSVWithNames)` and `SELECT * FROM file(...) LIMIT 5`.\n"
            "2. Create **`lab.trips`** (MergeTree, `ORDER BY pickup_time`) whose columns match the file. "
            "Pick the *tightest* types: `passenger_count` must be `UInt8`, `pickup_time` a `DateTime`, `fare` a float/decimal "
            "(not String), `payment_type` a `LowCardinality(String)`.\n"
            "3. Load all rows from the file into it."
        ),
        "setup": [
            "INSERT INTO FUNCTION file('data/trips.csv', 'CSVWithNames') SELECT number + 1 AS trip_id, "
            "toDateTime('2024-03-01 00:00:00') + number * 600 AS pickup_time, 1 + number % 4 AS passenger_count, "
            "round(5 + (number * 13) % 400 / 10, 2) AS fare, ['card','cash','app'][1 + number % 3] AS payment_type "
            "FROM numbers(1000) " + W,
        ],
        "checks": [
            {"msg": "table lab.trips exists with MergeTree engine", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='trips'", "expect": "MergeTree"},
            {"msg": "ORDER BY pickup_time", "sql": "SELECT sorting_key FROM system.tables WHERE database='lab' AND name='trips'", "expect": "pickup_time"},
            {"msg": "passenger_count is UInt8", "sql": "SELECT type FROM system.columns WHERE database='lab' AND table='trips' AND name='passenger_count'", "expect": "UInt8"},
            {"msg": "pickup_time is DateTime", "sql": "SELECT type LIKE 'DateTime%' FROM system.columns WHERE database='lab' AND table='trips' AND name='pickup_time'", "expect": 1},
            {"msg": "fare is numeric", "sql": "SELECT type NOT LIKE '%String%' FROM system.columns WHERE database='lab' AND table='trips' AND name='fare'", "expect": 1},
            {"msg": "payment_type is LowCardinality(String)", "sql": "SELECT type FROM system.columns WHERE database='lab' AND table='trips' AND name='payment_type'", "expect": "LowCardinality(String)"},
            {"msg": "all 1000 rows loaded", "sql": "SELECT count() FROM lab.trips", "expect": 1000},
        ],
        "solution": [
            "CREATE TABLE lab.trips (trip_id UInt32, pickup_time DateTime, passenger_count UInt8, fare Float32, "
            "payment_type LowCardinality(String)) ENGINE = MergeTree ORDER BY pickup_time",
            "INSERT INTO lab.trips SELECT * FROM file('data/trips.csv', CSVWithNames)",
        ],
        "hint": "`INSERT INTO t SELECT * FROM file('data/trips.csv', CSVWithNames)`. In clickhouse-client you can also use `INSERT INTO t FROM INFILE 'x.csv' FORMAT CSVWithNames`.",
    },
    {
        "id": "m2-criteria-table", "objective": "modeling-2", "title": "Create a table from written criteria", "difficulty": 2, "minutes": 5,
        "prompt": (
            "Create **`lab.web_events`** with exactly these columns/types:\n\n"
            "| column | type |\n|---|---|\n| event_id | UInt64 |\n| user_id | UInt32 |\n| event_time | DateTime |\n"
            "| event_type | LowCardinality(String) |\n| country | FixedString(2) |\n| url | String |\n| amount | Decimal(10,2) |\n\n"
            "Engine: MergeTree, **partitioned by month** of `event_time`, sorted by `(event_type, user_id, event_time)`."
        ),
        "setup": [],
        "checks": [
            {"msg": "MergeTree engine", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='web_events'", "expect": "MergeTree"},
            {"msg": "column list & types match", "sql": "SELECT arrayStringConcat(groupArray(name || ' ' || type), ', ') FROM (SELECT name, type FROM system.columns WHERE database='lab' AND table='web_events' ORDER BY position)",
             "expect": "event_id UInt64, user_id UInt32, event_time DateTime, event_type LowCardinality(String), country FixedString(2), url String, amount Decimal(10, 2)"},
            {"msg": "PARTITION BY toYYYYMM(event_time)", "sql": "SELECT partition_key FROM system.tables WHERE database='lab' AND name='web_events'", "expect": "toYYYYMM(event_time)"},
            {"msg": "ORDER BY (event_type, user_id, event_time)", "sql": "SELECT sorting_key FROM system.tables WHERE database='lab' AND name='web_events'", "expect": "event_type, user_id, event_time"},
        ],
        "solution": [
            "CREATE TABLE lab.web_events (event_id UInt64, user_id UInt32, event_time DateTime, event_type LowCardinality(String), "
            "country FixedString(2), url String, amount Decimal(10,2)) ENGINE = MergeTree "
            "PARTITION BY toYYYYMM(event_time) ORDER BY (event_type, user_id, event_time)"
        ],
        "hint": "The PARTITION BY clause goes before ORDER BY in the MergeTree DDL.",
    },
    {
        "id": "m3-datatypes", "objective": "modeling-3", "title": "Choose efficient data types", "difficulty": 2, "minutes": 6,
        "prompt": (
            "Create **`lab.sensor_readings`** (MergeTree, `ORDER BY (sensor_id, recorded_at)`) choosing the most efficient type for each column:\n\n"
            "| column | description |\n|---|---|\n"
            "| sensor_id | integers 0 … 50 000 |\n"
            "| status | one of `OK`, `WARN`, `FAIL` |\n"
            "| temperature | −50.0 … 60.0 with one decimal |\n"
            "| recorded_at | timestamp with second precision |\n"
            "| recorded_date | calendar date |\n"
            "| country_code | ISO 3166 alpha-2 code (always 2 chars) |\n"
            "| is_active | boolean flag |\n"
            "| battery_pct | integer 0 … 100 |"
        ),
        "setup": [],
        "checks": [
            {"msg": "sensor_id → UInt16", "sql": "SELECT type FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='sensor_id'", "expect": "UInt16"},
            {"msg": "status → LowCardinality(String) or Enum8", "sql": "SELECT type = 'LowCardinality(String)' OR type LIKE 'Enum8%' FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='status'", "expect": 1},
            {"msg": "temperature → Float32 or Decimal", "sql": "SELECT type = 'Float32' OR type LIKE 'Decimal%' FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='temperature'", "expect": 1},
            {"msg": "recorded_at → DateTime", "sql": "SELECT type LIKE 'DateTime%' AND type NOT LIKE 'DateTime64%' FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='recorded_at'", "expect": 1},
            {"msg": "recorded_date → Date", "sql": "SELECT type FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='recorded_date'", "expect": "Date"},
            {"msg": "country_code → FixedString(2) or LowCardinality(String)", "sql": "SELECT type IN ('FixedString(2)', 'LowCardinality(String)', 'LowCardinality(FixedString(2))') FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='country_code'", "expect": 1},
            {"msg": "is_active → Bool (or UInt8)", "sql": "SELECT type IN ('Bool', 'UInt8') FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='is_active'", "expect": 1},
            {"msg": "battery_pct → UInt8", "sql": "SELECT type FROM system.columns WHERE database='lab' AND table='sensor_readings' AND name='battery_pct'", "expect": "UInt8"},
            {"msg": "ORDER BY (sensor_id, recorded_at)", "sql": "SELECT sorting_key FROM system.tables WHERE database='lab' AND name='sensor_readings'", "expect": "sensor_id, recorded_at"},
        ],
        "solution": [
            "CREATE TABLE lab.sensor_readings (sensor_id UInt16, status LowCardinality(String), temperature Float32, recorded_at DateTime, "
            "recorded_date Date, country_code FixedString(2), is_active Bool, battery_pct UInt8) ENGINE = MergeTree ORDER BY (sensor_id, recorded_at)"
        ],
        "hint": "Smallest integer that fits; LowCardinality for <~10k distinct strings; DateTime (not DateTime64) when seconds are enough.",
    },
    {
        "id": "m4-primary-key", "objective": "modeling-4", "title": "Define an efficient primary key", "difficulty": 3, "minutes": 8,
        "prompt": (
            "`lab.logs_raw` has 200 000 log lines (`ts`, `service` – 8 values, `level` – 4 values, `trace_id` – unique, `msg`) with `ORDER BY tuple()`.\n\n"
            "Almost every query is:\n```sql\nSELECT … FROM logs WHERE service = 'api' [AND level = 'ERROR'] AND ts >= now() - INTERVAL 1 DAY\n```\n\n"
            "Create **`lab.logs`** (MergeTree) with a sorting key that serves these queries well (low-cardinality filter columns first, then `ts`; "
            "don't put `trace_id` or `msg` in the key) and copy all rows from `lab.logs_raw`."
        ),
        "setup": [
            "CREATE TABLE lab.logs_raw (ts DateTime, service LowCardinality(String), level LowCardinality(String), trace_id String, msg String) ENGINE = MergeTree ORDER BY tuple()",
            "INSERT INTO lab.logs_raw SELECT toDateTime('2024-06-01 00:00:00') + number * 3, "
            "['api','web','db','auth','cache','queue','cron','mail'][1 + number % 8], ['DEBUG','INFO','WARN','ERROR'][1 + (number % 13) % 4], "
            "hex(cityHash64(number)), concat('message ', toString(number)) FROM numbers(200000)",
        ],
        "checks": [
            {"msg": "table lab.logs is MergeTree", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='logs'", "expect": "MergeTree"},
            {"msg": "key starts with service/level, contains ts after them, excludes trace_id & msg",
             "sql": "SELECT arr[1] IN ('service','level') AND has(arr,'ts') AND indexOf(arr,'ts') > 1 AND NOT has(arr,'trace_id') AND NOT has(arr,'msg') "
                    "FROM (SELECT splitByString(', ', sorting_key) AS arr FROM system.tables WHERE database='lab' AND name='logs')", "expect": 1},
            {"msg": "all 200 000 rows copied", "sql": "SELECT count() FROM lab.logs", "expect": 200000},
        ],
        "solution": [
            "CREATE TABLE lab.logs AS lab.logs_raw ENGINE = MergeTree ORDER BY (service, level, ts)",
            "INSERT INTO lab.logs SELECT * FROM lab.logs_raw",
        ],
        "hint": "Order key columns from lowest to highest cardinality. Check pruning with `EXPLAIN indexes = 1 SELECT …`.",
    },
    {
        "id": "m5-dictionary", "objective": "modeling-5", "title": "Define and query a dictionary", "difficulty": 2, "minutes": 8,
        "prompt": (
            "`lab.countries (id UInt64, name String)` and `lab.orders (order_id, country_id UInt64, amount)` exist.\n\n"
            "1. Create dictionary **`lab.country_dict`**: key `id`, attribute `name String`, source = ClickHouse table `lab.countries`, "
            "**FLAT** layout, lifetime **MIN 300 MAX 600**.\n"
            "2. Using `dictGet`, return order count and total amount per country *name*, "
            "ordered by name. Columns: `name`, `orders`, `total`."
        ),
        "setup": [
            "CREATE TABLE lab.countries (id UInt64, name String) ENGINE = MergeTree ORDER BY id",
            "INSERT INTO lab.countries VALUES (1,'United States'),(2,'Germany'),(3,'Japan'),(4,'Brazil'),(5,'India')",
            "CREATE TABLE lab.orders (order_id UInt32, country_id UInt64, amount UInt32) ENGINE = MergeTree ORDER BY order_id",
            "INSERT INTO lab.orders SELECT number, 1 + number % 5, 10 + number % 90 FROM numbers(10000)",
        ],
        "checks": [
            {"msg": "dictionary lab.country_dict exists", "sql": "SELECT count() FROM system.dictionaries WHERE database='lab' AND name='country_dict'", "expect": 1},
            {"msg": "layout is Flat", "pre": ["SYSTEM RELOAD DICTIONARY lab.country_dict"], "sql": "SELECT type FROM system.dictionaries WHERE database='lab' AND name='country_dict'", "expect": "Flat"},
            {"msg": "lifetime 300–600", "pre": ["SYSTEM RELOAD DICTIONARY lab.country_dict"], "sql": "SELECT lifetime_min = 300 AND lifetime_max = 600 FROM system.dictionaries WHERE database='lab' AND name='country_dict'", "expect": 1},
            {"msg": "attribute `name` defined", "sql": "SELECT has(`attribute.names`, 'name') FROM system.dictionaries WHERE database='lab' AND name='country_dict'", "expect": 1},
        ],
        "answer": "SELECT c.name, count() AS orders, sum(o.amount) AS total FROM lab.orders o JOIN lab.countries c ON o.country_id = c.id GROUP BY c.name ORDER BY c.name",
        "ordered": True,
        "solution": [
            "CREATE DICTIONARY lab.country_dict (id UInt64, name String) PRIMARY KEY id "
            "SOURCE(CLICKHOUSE(TABLE 'countries' DB 'lab')) LAYOUT(FLAT()) LIFETIME(MIN 300 MAX 600)",
            "SELECT dictGet('lab.country_dict', 'name', country_id) AS name, count() AS orders, sum(amount) AS total FROM lab.orders GROUP BY name ORDER BY name",
        ],
        "hint": "`dictGet('lab.country_dict','name', country_id)`. `SELECT * FROM system.dictionaries` shows status and layout.",
    },
    # ───────────────────────── Inserting data ─────────────────────────
    {
        "id": "i1-local-file", "objective": "inserting-1", "title": "Insert a local file into a table", "difficulty": 1, "minutes": 4,
        "prompt": "`lab.events_local` already exists. Load every row of `data/events.csv` (CSV with header) into it.",
        "setup": [
            "CREATE TABLE lab.events_local (event_id UInt32, user_id UInt32, event_type String, amount Float32, created_at DateTime) ENGINE = MergeTree ORDER BY event_id",
            "INSERT INTO FUNCTION file('data/events.csv', 'CSVWithNames') SELECT number AS event_id, number % 100 AS user_id, ['view','click','buy'][1 + number % 3] AS event_type, "
            "toFloat32((number * 37) % 1000) AS amount, toDateTime('2024-01-01 00:00:00') + number * 60 AS created_at FROM numbers(5000) " + W,
        ],
        "checks": [
            {"msg": "5000 rows loaded", "sql": "SELECT count() FROM lab.events_local", "expect": 5000},
            {"msg": "data identical to file", "sql": "SELECT sum(amount), uniqExact(event_id) FROM lab.events_local",
             "expect_sql": "SELECT sum(amount), uniqExact(event_id) FROM file('data/events.csv', 'CSVWithNames')"},
        ],
        "solution": ["INSERT INTO lab.events_local SELECT * FROM file('data/events.csv', CSVWithNames)"],
        "hint": "Run the load only once – duplicates fail the row count. `TRUNCATE TABLE lab.events_local` resets it.",
    },
    {
        "id": "i2-cloud-storage", "objective": "inserting-2", "title": "Insert a file from cloud storage", "difficulty": 2, "minutes": 8, "needs_internet": True,
        "prompt": (
            "Public S3 object (gzip TSV with header):\n"
            "`https://datasets-documentation.s3.eu-west-3.amazonaws.com/nyc-taxi/trips_0.gz`\n\n"
            "Create **`lab.taxi_sample`** (any schema; schema inference is fine) and load the **first 1000 rows** from it using the `s3` (or `url`) table function. "
            "Tip: use `DESCRIBE s3(...)` first, and a `LIMIT` so you don't download the entire 80 MB file."
        ),
        "setup": [],
        "checks": [
            {"msg": "lab.taxi_sample has 1000 rows", "sql": "SELECT count() FROM lab.taxi_sample", "expect": 1000},
            {"msg": "has more than 5 columns", "sql": "SELECT count() > 5 FROM system.columns WHERE database='lab' AND table='taxi_sample'", "expect": 1},
        ],
        "solution": [
            "CREATE TABLE lab.taxi_sample ENGINE = MergeTree ORDER BY tuple() AS SELECT * FROM s3('https://datasets-documentation.s3.eu-west-3.amazonaws.com/nyc-taxi/trips_0.gz', 'TabSeparatedWithNames') LIMIT 1000 SETTINGS schema_inference_make_columns_nullable = 0"
        ],
        "hint": "`CREATE TABLE … ENGINE=MergeTree ORDER BY tuple() AS SELECT * FROM s3('<url>', 'TabSeparatedWithNames') LIMIT 1000`.",
    },
    {
        "id": "i3-formats", "objective": "inserting-3", "title": "Load CSV, TSV and Parquet files", "difficulty": 2, "minutes": 8,
        "prompt": (
            "Three empty tables exist: `lab.sales_csv`, `lab.sales_tsv`, `lab.sales_parquet` (same columns).\n\n"
            "Load each from its file:\n* `data/sales.csv` – CSV **with header**\n* `data/sales.tsv` – TSV, **no header**\n* `data/sales.parquet` – Parquet"
        ),
        "setup": [
            "CREATE TABLE lab.sales_csv (id UInt32, product String, qty UInt16, price Float64) ENGINE = MergeTree ORDER BY id",
            "CREATE TABLE lab.sales_tsv AS lab.sales_csv",
            "CREATE TABLE lab.sales_parquet AS lab.sales_csv",
            "INSERT INTO FUNCTION file('data/sales.csv','CSVWithNames') SELECT number AS id, ['pen','book','lamp'][1+number%3] AS product, toUInt16(1+number%9) AS qty, 1+(number%50)*0.5 AS price FROM numbers(300) " + W,
            "INSERT INTO FUNCTION file('data/sales.tsv','TSV') SELECT number AS id, ['pen','book','lamp'][1+number%3] AS product, toUInt16(2+number%9) AS qty, 1+(number%40)*0.5 AS price FROM numbers(300) " + W,
            "INSERT INTO FUNCTION file('data/sales.parquet','Parquet') SELECT number AS id, ['pen','book','lamp'][1+number%3] AS product, toUInt16(3+number%9) AS qty, 1+(number%30)*0.5 AS price FROM numbers(300) " + W,
        ],
        "checks": [
            {"msg": "sales_csv matches the CSV", "sql": "SELECT count(), sum(qty), sum(price) FROM lab.sales_csv", "expect_sql": "SELECT count(), sum(qty), sum(price) FROM file('data/sales.csv','CSVWithNames')"},
            {"msg": "sales_tsv matches the TSV", "sql": "SELECT count(), sum(qty), sum(price) FROM lab.sales_tsv", "expect_sql": "SELECT count(), sum(c3), sum(c4) FROM file('data/sales.tsv','TSV')"},
            {"msg": "sales_parquet matches the Parquet", "sql": "SELECT count(), sum(qty), sum(price) FROM lab.sales_parquet", "expect_sql": "SELECT count(), sum(qty), sum(price) FROM file('data/sales.parquet','Parquet')"},
        ],
        "solution": [
            "INSERT INTO lab.sales_csv SELECT * FROM file('data/sales.csv', CSVWithNames)",
            "INSERT INTO lab.sales_tsv SELECT * FROM file('data/sales.tsv', TSV)",
            "INSERT INTO lab.sales_parquet SELECT * FROM file('data/sales.parquet', Parquet)",
        ],
        "hint": "`TSV` has no header; `CSVWithNames` skips it. Parquet carries its own schema.",
    },
    {
        "id": "i4-transform", "objective": "inserting-4", "title": "Transform columns while inserting", "difficulty": 2, "minutes": 8,
        "prompt": (
            "`data/users_raw.csv` (with header) has columns `id, email, signup, country, amount_cents`. "
            "Emails are mixed-case, `signup` is a string like `15-Mar-2024` (**dd-Mon-yyyy**; careful – schema inference may guess `DateTime`, so pass an explicit structure to `file()`), country codes are mixed-case, and amounts are in cents.\n\n"
            "Load it into the existing `lab.users_clean (id, email, signup_date Date, country, amount Decimal(10,2))` so that:\n"
            "* email is **lower-case**\n* signup_date is a proper `Date`\n* country is **upper-case**\n* amount is in currency units (cents / 100)"
        ),
        "setup": [
            "CREATE TABLE lab.users_clean (id UInt32, email String, signup_date Date, country LowCardinality(String), amount Decimal(10,2)) ENGINE = MergeTree ORDER BY id",
            "INSERT INTO FUNCTION file('data/users_raw.csv','CSVWithNames') SELECT number AS id, concat(if(number%2=0,'John','JANE'), toString(number), '@Example.COM') AS email, "
            "formatDateTime(toDate('2024-01-01') + number % 300, '%d-%b-%Y') AS signup, if(number%3=0,'us',if(number%3=1,'De','jp')) AS country, number*125 AS amount_cents FROM numbers(2000) " + W,
        ],
        "checks": [
            {"msg": "2000 rows loaded", "sql": "SELECT count() FROM lab.users_clean", "expect": 2000},
            {"msg": "all emails lower-case", "sql": "SELECT countIf(email != lower(email)) FROM lab.users_clean", "expect": 0},
            {"msg": "all countries upper-case", "sql": "SELECT countIf(country != upper(country)) FROM lab.users_clean", "expect": 0},
            {"msg": "dates parsed as dd-Mon-yyyy", "sql": "SELECT sum(toUInt32(signup_date)) FROM lab.users_clean",
             "expect_sql": "SELECT sum(toUInt32(toDate(parseDateTime(signup, '%d-%b-%Y')))) FROM file('data/users_raw.csv','CSVWithNames', 'id UInt32, email String, signup String, country String, amount_cents UInt32')"},
            {"msg": "amount converted from cents", "sql": "SELECT sum(amount) FROM lab.users_clean", "expect_sql": "SELECT sum(amount_cents) / 100 FROM file('data/users_raw.csv','CSVWithNames', 'id UInt32, email String, signup String, country String, amount_cents UInt32')"},
        ],
        "solution": [
            "INSERT INTO lab.users_clean SELECT id, lower(email), toDate(parseDateTime(signup, '%d-%b-%Y')), upper(country), amount_cents / 100 "
            "FROM file('data/users_raw.csv', CSVWithNames, 'id UInt32, email String, signup String, country String, amount_cents UInt32')"
        ],
        "hint": "Select transformed expressions from `file(...)`: `lower()`, `parseDateTime(s,'%d-%b-%Y')`, `upper()`. If schema inference guesses a wrong type, pass the structure explicitly: `file('data/users_raw.csv', CSVWithNames, 'id UInt32, email String, signup String, country String, amount_cents UInt32')`.",
    },
    {
        "id": "i5-insert-select", "objective": "inserting-5", "title": "Insert from one table into another", "difficulty": 1, "minutes": 4,
        "prompt": (
            "`lab.events` has 50 000 rows. Fill the empty `lab.purchases (user_id, created_at, amount)` with the "
            "`user_id, created_at, amount` of every event where `event_type = 'purchase'` **and** `amount >= 50`."
        ),
        "setup": EVENTS + ["CREATE TABLE lab.purchases (user_id UInt32, created_at DateTime, amount Decimal(10,2)) ENGINE = MergeTree ORDER BY (user_id, created_at)"],
        "checks": [
            {"msg": "row count and sum match", "sql": "SELECT count(), sum(amount) FROM lab.purchases",
             "expect_sql": "SELECT count(), sum(amount) FROM lab.events WHERE event_type = 'purchase' AND amount >= 50"},
        ],
        "solution": ["INSERT INTO lab.purchases SELECT user_id, created_at, amount FROM lab.events WHERE event_type = 'purchase' AND amount >= 50"],
        "hint": "`INSERT INTO target SELECT … FROM source WHERE …`",
    },
    # ───────────────────────── Analyzing data ─────────────────────────
    {
        "id": "a1-top-users", "objective": "analyzing-1", "title": "Filter, group, order, limit", "difficulty": 1, "minutes": 5,
        "prompt": (
            "Table `lab.hits` (100 000 rows: `id, user_id, ts, url, duration_ms, country, device`).\n\n"
            "Return the **5 users with the most hits** from `device = 'desktop'` on or after `2024-01-15`. "
            "Order by hit count desc, then `user_id` asc. Columns: `user_id`, `hits`."
        ),
        "setup": HITS,
        "answer": "SELECT user_id, count() AS hits FROM lab.hits WHERE device = 'desktop' AND ts >= '2024-01-15' GROUP BY user_id ORDER BY hits DESC, user_id ASC LIMIT 5",
        "ordered": True, "checks": [],
        "solution": ["SELECT user_id, count() AS hits FROM lab.hits WHERE device = 'desktop' AND ts >= '2024-01-15' GROUP BY user_id ORDER BY hits DESC, user_id ASC LIMIT 5"],
        "hint": "WHERE → GROUP BY → ORDER BY → LIMIT.",
    },
    {
        "id": "a1-limit-by", "objective": "analyzing-1", "title": "Top-N per group with LIMIT BY", "difficulty": 2, "minutes": 5,
        "prompt": (
            "For **each country**, return the 2 longest hits (`duration_ms` desc, ties by `id` asc). Columns: `country, id, duration_ms`. "
            "Order the final result by `country`, `duration_ms` desc, `id`."
        ),
        "setup": HITS,
        "answer": "SELECT country, id, duration_ms FROM lab.hits ORDER BY country, duration_ms DESC, id ASC LIMIT 2 BY country",
        "ordered": True, "checks": [],
        "solution": ["SELECT country, id, duration_ms FROM lab.hits ORDER BY country, duration_ms DESC, id ASC LIMIT 2 BY country"],
        "hint": "ClickHouse has `LIMIT n BY col` – no window function needed.",
    },
    {
        "id": "a2-string-functions", "objective": "analyzing-2", "title": "Substring search + day bucketing", "difficulty": 2, "minutes": 6,
        "prompt": (
            "For the **first 5 days** (ordered by day) return the number of hits whose URL contains `blog` (**case-insensitive**: the data has `blog`, `Blog` and `BLOG`). "
            "Columns: `day` (a `Date`), `hits`."
        ),
        "setup": HITS + [
            "INSERT INTO lab.hits VALUES (900001, 1, '2024-01-01 10:00:00', 'https://example.com/Blog/Intro', 120, 'US', 'mobile'), "
            "(900002, 2, '2024-01-02 11:00:00', 'https://example.com/BLOG/news', 340, 'DE', 'desktop'), "
            "(900003, 3, '2024-01-04 12:00:00', 'https://example.com/blog/ClickHouse', 99, 'JP', 'tablet')",
        ],
        "answer": "SELECT toDate(ts) AS day, count() AS hits FROM lab.hits WHERE positionCaseInsensitive(url, 'BLOG') > 0 GROUP BY day ORDER BY day LIMIT 5",
        "ordered": True, "checks": [],
        "solution": ["SELECT toDate(ts) AS day, count() AS hits FROM lab.hits WHERE positionCaseInsensitive(url, 'blog') > 0 GROUP BY day ORDER BY day LIMIT 5"],
        "hint": "`positionCaseInsensitive`, `ilike`, `multiSearchAnyCaseInsensitive`, `toDate`/`toStartOfDay`.",
    },
    {
        "id": "a2-url-path", "objective": "analyzing-2", "title": "Extract URL parts", "difficulty": 2, "minutes": 5,
        "prompt": (
            "Return each distinct URL **path** (the part starting with `/`, e.g. `/home`) and its hit count; "
            "order by count desc, then path. Columns: `path`, `hits`."
        ),
        "setup": HITS,
        "answer": "SELECT path(url) AS path, count() AS hits FROM lab.hits GROUP BY path ORDER BY hits DESC, path",
        "ordered": True, "checks": [],
        "solution": ["SELECT path(url) AS path, count() AS hits FROM lab.hits GROUP BY path ORDER BY hits DESC, path"],
        "hint": "See URL functions: `path`, `domain`, `protocol`, `extractURLParameter`.",
    },
    {
        "id": "a3-aggregates", "objective": "analyzing-3", "title": "min / max / avg / uniq / quantile", "difficulty": 2, "minutes": 7,
        "prompt": (
            "Per `country` (ordered by country) return: `min_ms`, `max_ms` of `duration_ms`, `avg_ms` rounded to 2 decimals, "
            "`users` (distinct `user_id`) and `p95_ms` (95th percentile of `duration_ms`).\n\n"
            "Columns in order: `country, min_ms, max_ms, avg_ms, users, p95_ms`. (Small numeric tolerance is allowed for approximations.)"
        ),
        "setup": HITS,
        "answer": "SELECT country, min(duration_ms), max(duration_ms), round(avg(duration_ms), 2), uniqExact(user_id), quantileExact(0.95)(duration_ms) FROM lab.hits GROUP BY country ORDER BY country",
        "ordered": True, "checks": [], "tolerance": 0.03,
        "solution": ["SELECT country, min(duration_ms) AS min_ms, max(duration_ms) AS max_ms, round(avg(duration_ms), 2) AS avg_ms, uniq(user_id) AS users, quantile(0.95)(duration_ms) AS p95_ms FROM lab.hits GROUP BY country ORDER BY country"],
        "hint": "`quantile(0.95)(x)` is approximate; `quantileExact` is exact; `uniq` is approximate; `uniqExact` is exact.",
    },
    {
        "id": "a3-argmax", "objective": "analyzing-3", "title": "argMax: the row with the maximum", "difficulty": 2, "minutes": 6,
        "prompt": (
            "For each `country` (ordered by country) return the `id` and `url` of its **longest** hit (`duration_ms`; if tied, the smallest `id`), "
            "plus that max duration. Columns: `country, top_id, top_url, max_ms`.\n\n"
            "Hint: one `GROUP BY` with `argMax`. To break ties by smallest `id`, use a tuple as the value: `argMax(col, (duration_ms, -toInt64(id)))`. Don't reuse a column name as an alias inside the same SELECT."
        ),
        "setup": HITS,
        "answer": "SELECT country, argMax(id, (duration_ms, -toInt64(id))), argMax(url, (duration_ms, -toInt64(id))), max(duration_ms) FROM lab.hits GROUP BY country ORDER BY country",
        "ordered": True, "checks": [],
        "solution": ["SELECT country, argMax(id, (duration_ms, -toInt64(id))) AS top_id, argMax(url, (duration_ms, -toInt64(id))) AS top_url, max(duration_ms) AS max_ms FROM lab.hits GROUP BY country ORDER BY country"],
        "hint": "`argMax(arg, val)` returns `arg` at the row with maximal `val`; `val` can be a tuple.",
    },
    {
        "id": "a4-time-buckets", "objective": "analyzing-4", "title": "GROUP BY 6-hour buckets", "difficulty": 2, "minutes": 6,
        "prompt": (
            "For `2024-01-02` only (`ts >= '2024-01-02' AND ts < '2024-01-03'`), return one row per **6-hour bucket** (ordered by bucket): "
            "`bucket` (bucket start `DateTime`), `hits`, `total_ms` (sum of duration)."
        ),
        "setup": HITS,
        "answer": "SELECT toStartOfInterval(ts, INTERVAL 6 HOUR) AS bucket, count(), sum(duration_ms) FROM lab.hits WHERE ts >= '2024-01-02' AND ts < '2024-01-03' GROUP BY bucket ORDER BY bucket",
        "ordered": True, "checks": [],
        "solution": ["SELECT toStartOfInterval(ts, INTERVAL 6 HOUR) AS bucket, count() AS hits, sum(duration_ms) AS total_ms FROM lab.hits WHERE ts >= '2024-01-02' AND ts < '2024-01-03' GROUP BY bucket ORDER BY bucket"],
        "hint": "`toStartOfInterval(ts, INTERVAL 6 HOUR)`; also `toStartOfHour/Day/Week/Month`.",
    },
    {
        "id": "a4-group-having", "objective": "analyzing-4", "title": "GROUP BY month + device with HAVING", "difficulty": 2, "minutes": 6,
        "prompt": (
            "Per **month** and `device`, return `hits` and distinct `users`; keep only groups with **more than 5000 hits**. "
            "Order by month, device. Columns: `month` (`Date`, first day of the month), `device, hits, users`."
        ),
        "setup": HITS,
        "answer": "SELECT toStartOfMonth(ts) AS month, device, count() AS hits, uniqExact(user_id) AS users FROM lab.hits GROUP BY month, device HAVING hits > 5000 ORDER BY month, device",
        "ordered": True, "checks": [],
        "solution": ["SELECT toStartOfMonth(ts) AS month, device, count() AS hits, uniq(user_id) AS users FROM lab.hits GROUP BY month, device HAVING hits > 5000 ORDER BY month, device"],
        "hint": "Filter *after* aggregation with HAVING (aliases can be used).",
    },
    # ───────────────────────── Optimizing query performance ─────────────────────────
    {
        "id": "o1-mv-plain", "objective": "optimizing-1", "title": "Materialized view (non-aggregating)", "difficulty": 2, "minutes": 8,
        "prompt": (
            "`lab.events` receives all events. Route **new** `purchase` events into a dedicated table:\n\n"
            "1. Create target table **`lab.purchases_log (user_id UInt32, created_at DateTime, amount Decimal(10,2))`** (MergeTree, `ORDER BY (user_id, created_at)`).\n"
            "2. Create materialized view **`lab.purchases_mv`** writing into it (`TO`), selecting only `event_type = 'purchase'` rows.\n\n"
            "No backfill needed. The checker will insert test rows into `lab.events`."
        ),
        "setup": EVENTS,
        "checks": [
            {"msg": "lab.purchases_mv is a MaterializedView", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='purchases_mv'", "expect": "MaterializedView"},
            {"msg": "purchases_log exists", "sql": "SELECT count() FROM system.tables WHERE database='lab' AND name='purchases_log'", "expect": 1},
            {"msg": "10 purchase rows reach the target; clicks are filtered out",
             "pre": ["INSERT INTO lab.events SELECT 900000 + number, 999999, 'purchase', toDecimal64(5, 2), now() FROM numbers(10)",
                     "INSERT INTO lab.events SELECT 910000 + number, 999999, 'click', toDecimal64(5, 2), now() FROM numbers(10)"],
             "sql": "SELECT count() FROM lab.purchases_log WHERE user_id = 999999", "expect": 10},
        ],
        "solution": [
            "CREATE TABLE lab.purchases_log (user_id UInt32, created_at DateTime, amount Decimal(10,2)) ENGINE = MergeTree ORDER BY (user_id, created_at)",
            "CREATE MATERIALIZED VIEW lab.purchases_mv TO lab.purchases_log AS SELECT user_id, created_at, amount FROM lab.events WHERE event_type = 'purchase'",
        ],
        "hint": "An MV is an insert trigger on the *source* table. `CREATE MATERIALIZED VIEW v TO target AS SELECT …`.",
    },
    {
        "id": "o2-mv-summing", "objective": "optimizing-2", "title": "MV + SummingMergeTree rollup", "difficulty": 3, "minutes": 10,
        "prompt": (
            "Maintain a daily rollup of `lab.sales`.\n\n"
            "1. Create **`lab.daily_sales (day Date, country LowCardinality(String), total_amount UInt64, sales_count UInt64)`** "
            "using **SummingMergeTree**, `ORDER BY (day, country)`.\n"
            "2. Create MV **`lab.daily_sales_mv`** `TO lab.daily_sales` that groups `lab.sales` by day & country (`sum(amount)`, `count()`).\n"
            "3. **Backfill** the existing 20 000 rows into `daily_sales`.\n\nThe checker will insert extra rows into `lab.sales` and compare totals."
        ),
        "setup": SALES,
        "checks": [
            {"msg": "daily_sales uses SummingMergeTree", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='daily_sales'", "expect": "SummingMergeTree"},
            {"msg": "daily_sales_mv is a MaterializedView", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='daily_sales_mv'", "expect": "MaterializedView"},
            {"msg": "totals equal source after backfill + live inserts",
             "pre": ["INSERT INTO lab.sales SELECT now(), 1, 'ZZ', 'pen', 10 FROM numbers(5)"],
             "sql": "SELECT sum(total_amount), sum(sales_count) FROM lab.daily_sales",
             "expect_sql": "SELECT sum(amount), count() FROM lab.sales"},
        ],
        "solution": [
            "CREATE TABLE lab.daily_sales (day Date, country LowCardinality(String), total_amount UInt64, sales_count UInt64) ENGINE = SummingMergeTree ORDER BY (day, country)",
            "CREATE MATERIALIZED VIEW lab.daily_sales_mv TO lab.daily_sales AS SELECT toDate(sale_time) AS day, country, sum(amount) AS total_amount, count() AS sales_count FROM lab.sales GROUP BY day, country",
            "INSERT INTO lab.daily_sales SELECT toDate(sale_time), country, sum(amount), count() FROM lab.sales GROUP BY 1, 2",
        ],
        "hint": "SummingMergeTree sums numeric columns of rows with the same sorting key *at merge time* – always aggregate again with `sum()` when reading.",
    },
    {
        "id": "o2-mv-aggregating", "objective": "optimizing-2", "title": "MV + AggregatingMergeTree (-State/-Merge)", "difficulty": 3, "minutes": 12,
        "prompt": (
            "1. Create **`lab.sales_by_country`** with columns `day Date`, `country LowCardinality(String)`, "
            "`users AggregateFunction(uniq, UInt32)`, `avg_amount AggregateFunction(avg, UInt32)`; "
            "engine **AggregatingMergeTree**, `ORDER BY (day, country)`.\n"
            "2. Create MV **`lab.sales_by_country_mv`** `TO lab.sales_by_country` using `uniqState(user_id)` and `avgState(amount)` grouped by day & country.\n"
            "3. Backfill the existing rows from `lab.sales`.\n\n"
            "The checker will add rows to `lab.sales` and compare `uniqMerge(users)` / `avgMerge(avg_amount)` with the source."
        ),
        "setup": SALES,
        "checks": [
            {"msg": "AggregatingMergeTree engine", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='sales_by_country'", "expect": "AggregatingMergeTree"},
            {"msg": "AggregateFunction columns present", "sql": "SELECT count() FROM system.columns WHERE database='lab' AND table='sales_by_country' AND type LIKE 'AggregateFunction%'", "expect": 2},
            {"msg": "MV exists", "sql": "SELECT engine FROM system.tables WHERE database='lab' AND name='sales_by_country_mv'", "expect": "MaterializedView"},
            {"msg": "merged results equal the source after live inserts",
             "pre": ["INSERT INTO lab.sales SELECT now(), 900000 + number, 'US', 'pen', 1000 FROM numbers(5)"],
             "sql": "SELECT uniqMerge(users), round(avgMerge(avg_amount), 3) FROM lab.sales_by_country",
             "expect_sql": "SELECT uniq(user_id), round(avg(amount), 3) FROM lab.sales"},
        ],
        "solution": [
            "CREATE TABLE lab.sales_by_country (day Date, country LowCardinality(String), users AggregateFunction(uniq, UInt32), avg_amount AggregateFunction(avg, UInt32)) ENGINE = AggregatingMergeTree ORDER BY (day, country)",
            "CREATE MATERIALIZED VIEW lab.sales_by_country_mv TO lab.sales_by_country AS SELECT toDate(sale_time) AS day, country, uniqState(user_id) AS users, avgState(amount) AS avg_amount FROM lab.sales GROUP BY day, country",
            "INSERT INTO lab.sales_by_country SELECT toDate(sale_time) AS day, country, uniqState(user_id), avgState(amount) FROM lab.sales GROUP BY day, country",
        ],
        "hint": "Write with `*State`, read with `*Merge`. Column names in the MV SELECT must match the target.",
    },
    {
        "id": "o3-projection-order", "objective": "optimizing-3", "title": "Projection with a different sort order", "difficulty": 2, "minutes": 6,
        "prompt": (
            "`lab.hits` is sorted by `ts`, but dashboards filter by `user_id`. "
            "Add a projection named **`p_user`** that stores the full rows sorted by `user_id`, and make sure it is built for the **existing** data."
        ),
        "setup": HITS,
        "checks": [
            {"msg": "projection p_user exists", "sql": "SELECT count() FROM system.projections WHERE database='lab' AND table='hits' AND name='p_user'", "expect": 1},
            {"msg": "projection is materialized for existing parts", "sql": "SELECT count() > 0 FROM system.projection_parts WHERE database='lab' AND table='hits' AND name='p_user' AND active", "expect": 1},
        ],
        "solution": [
            "ALTER TABLE lab.hits ADD PROJECTION p_user (SELECT * ORDER BY user_id)",
            "ALTER TABLE lab.hits MATERIALIZE PROJECTION p_user SETTINGS mutations_sync = 2",
        ],
        "hint": "ADD PROJECTION only affects *new* parts; `MATERIALIZE PROJECTION` backfills.",
    },
    {
        "id": "o3-projection-agg", "objective": "optimizing-3", "title": "Aggregating projection", "difficulty": 2, "minutes": 6,
        "prompt": (
            "Add a projection named **`p_country_stats`** to `lab.hits` that pre-aggregates `country, device, count(), sum(duration_ms)` "
            "(`GROUP BY country, device`) and materialize it."
        ),
        "setup": HITS,
        "checks": [
            {"msg": "projection p_country_stats exists", "sql": "SELECT count() FROM system.projections WHERE database='lab' AND table='hits' AND name='p_country_stats'", "expect": 1},
            {"msg": "it is an aggregate projection", "sql": "SELECT type FROM system.projections WHERE database='lab' AND table='hits' AND name='p_country_stats'", "expect": "Aggregate"},
            {"msg": "materialized for existing parts", "sql": "SELECT count() > 0 FROM system.projection_parts WHERE database='lab' AND table='hits' AND name='p_country_stats' AND active", "expect": 1},
        ],
        "solution": [
            "ALTER TABLE lab.hits ADD PROJECTION p_country_stats (SELECT country, device, count(), sum(duration_ms) GROUP BY country, device)",
            "ALTER TABLE lab.hits MATERIALIZE PROJECTION p_country_stats SETTINGS mutations_sync = 2",
        ],
        "hint": "Verify use with `EXPLAIN SELECT country, count() FROM lab.hits GROUP BY country` – look for the projection name.",
    },
    {
        "id": "o4-skip-indexes", "objective": "optimizing-4", "title": "minmax and set skipping indexes", "difficulty": 2, "minutes": 7,
        "prompt": (
            "`lab.requests` (200 000 rows, `ORDER BY ts`) is slow when filtering by `duration_ms` ranges and `status_code`.\n\n"
            "Add:\n* a **minmax** index named `idx_dur` on `duration_ms`, granularity 4\n* a **set(100)** index named `idx_status` on `status_code`, granularity 2\n\n"
            "Make sure both are built for existing data."
        ),
        "setup": [
            "CREATE TABLE lab.requests (ts DateTime, status_code UInt16, duration_ms UInt32, path String, trace_id String) ENGINE = MergeTree ORDER BY ts",
            "INSERT INTO lab.requests SELECT toDateTime('2024-07-01 00:00:00') + number, [200,200,200,201,301,404,500,503][1 + number % 8], (number * 7919) % 3000, concat('/p/', toString(number % 50)), hex(cityHash64(number)) FROM numbers(200000)",
        ],
        "checks": [
            {"msg": "idx_dur is minmax on duration_ms (granularity 4)", "sql": "SELECT type = 'minmax' AND expr = 'duration_ms' AND granularity = 4 FROM system.data_skipping_indices WHERE database='lab' AND table='requests' AND name='idx_dur'", "expect": 1},
            {"msg": "idx_status is set(100) on status_code (granularity 2)", "sql": "SELECT type = 'set' AND expr = 'status_code' AND granularity = 2 FROM system.data_skipping_indices WHERE database='lab' AND table='requests' AND name='idx_status'", "expect": 1},
            {"msg": "indexes materialized (non-empty)", "sql": "SELECT min(data_compressed_bytes) > 0 FROM system.data_skipping_indices WHERE database='lab' AND table='requests'", "expect": 1},
        ],
        "solution": [
            "ALTER TABLE lab.requests ADD INDEX idx_dur duration_ms TYPE minmax GRANULARITY 4",
            "ALTER TABLE lab.requests ADD INDEX idx_status status_code TYPE set(100) GRANULARITY 2",
            "ALTER TABLE lab.requests MATERIALIZE INDEX idx_dur SETTINGS mutations_sync = 2",
            "ALTER TABLE lab.requests MATERIALIZE INDEX idx_status SETTINGS mutations_sync = 2",
        ],
        "hint": "`ALTER TABLE t ADD INDEX name expr TYPE minmax GRANULARITY n`, then `MATERIALIZE INDEX name`.",
    },
    # ───────────────────────── Deduplication and mutations ─────────────────────────
    {
        "id": "d1-lightweight-delete", "objective": "dedup-1", "title": "Lightweight delete", "difficulty": 1, "minutes": 3,
        "prompt": "`lab.users` has 10 000 rows; every 10th user has `is_test = 1`. Remove all test users with a **lightweight delete** (`DELETE FROM`).",
        "setup": [
            "CREATE TABLE lab.users (id UInt32, name String, signup DateTime, is_test UInt8) ENGINE = MergeTree ORDER BY id",
            "INSERT INTO lab.users SELECT number, concat('user', toString(number)), toDateTime('2024-01-01 00:00:00') + number * 100, number % 10 = 0 FROM numbers(10000)",
        ],
        "checks": [
            {"msg": "no test users left", "sql": "SELECT count() FROM lab.users WHERE is_test = 1", "expect": 0},
            {"msg": "9000 real users remain", "sql": "SELECT count() FROM lab.users", "expect": 9000},
        ],
        "solution": ["DELETE FROM lab.users WHERE is_test = 1"],
        "hint": "`DELETE FROM table WHERE …` (lightweight) vs `ALTER TABLE … DELETE WHERE …` (heavy mutation). Gotcha: tables with projections need `lightweight_mutation_projection_mode`.",
    },
    {
        "id": "d2-replacing", "objective": "dedup-2", "title": "Upserts with ReplacingMergeTree", "difficulty": 2, "minutes": 8,
        "prompt": (
            "`lab.user_updates (user_id, name, version)` holds 10 versions for each of 1000 users, in random order.\n\n"
            "1. Create **`lab.users_latest`** as `ReplacingMergeTree(version)` ordered by `user_id` (columns `user_id UInt32, name String, version UInt32`).\n"
            "2. Insert all updates.\n3. Run a query that returns exactly **one row per user – the highest version** – without relying on `OPTIMIZE`. "
            "For the comparison, return columns `user_id, name, version` for the **first 20 users ordered by `user_id`**."
        ),
        "setup": [
            "CREATE TABLE lab.user_updates (user_id UInt32, name String, version UInt32) ENGINE = MergeTree ORDER BY tuple()",
            "INSERT INTO lab.user_updates SELECT number % 1000, concat('user', toString(number % 1000), '_v', toString(intDiv(number, 1000) + 1)), intDiv(number, 1000) + 1 FROM numbers(10000) ORDER BY cityHash64(number)",
        ],
        "checks": [
            {"msg": "engine is ReplacingMergeTree(version)", "sql": "SELECT engine_full LIKE '%ReplacingMergeTree(version)%' FROM system.tables WHERE database='lab' AND name='users_latest'", "expect": 1},
            {"msg": "ORDER BY user_id", "sql": "SELECT sorting_key FROM system.tables WHERE database='lab' AND name='users_latest'", "expect": "user_id"},
            {"msg": "FINAL returns 1000 users", "sql": "SELECT count() FROM lab.users_latest FINAL", "expect": 1000},
            {"msg": "FINAL keeps the max version", "sql": "SELECT sum(version) FROM lab.users_latest FINAL", "expect": 10000},
        ],
        "answer": "SELECT user_id, argMax(name, version) AS latest_name, max(version) AS latest_version FROM lab.user_updates GROUP BY user_id ORDER BY user_id LIMIT 20",
        "ordered": True,
        "solution": [
            "CREATE TABLE lab.users_latest (user_id UInt32, name String, version UInt32) ENGINE = ReplacingMergeTree(version) ORDER BY user_id",
            "INSERT INTO lab.users_latest SELECT * FROM lab.user_updates",
            "SELECT * FROM lab.users_latest FINAL ORDER BY user_id LIMIT 20",
        ],
        "hint": "Dedup happens at merge time, so read with `FINAL` (or `argMax`/`GROUP BY`). The final SELECT should return the first 20 users ordered by user_id for the comparison.",
    },
    {
        "id": "d2-replacing-deleted", "objective": "dedup-2", "title": "ReplacingMergeTree with is_deleted", "difficulty": 3, "minutes": 8,
        "prompt": (
            "`lab.user_changes (user_id, name, version, deleted)` has 5 versions per user (1000 users); the last version of every 10th user has `deleted = 1`.\n\n"
            "Create **`lab.users_state`** as `ReplacingMergeTree(version, deleted)` ordered by `user_id`, load all changes, and verify "
            "`SELECT count() FROM lab.users_state FINAL` excludes deleted users (900)."
        ),
        "setup": [
            "CREATE TABLE lab.user_changes (user_id UInt32, name String, version UInt32, deleted UInt8) ENGINE = MergeTree ORDER BY tuple()",
            "INSERT INTO lab.user_changes SELECT number % 1000, concat('user', toString(number % 1000)), intDiv(number, 1000) + 1, (intDiv(number, 1000) = 4) AND (number % 10 = 0) FROM numbers(5000) ORDER BY cityHash64(number)",
        ],
        "checks": [
            {"msg": "engine is ReplacingMergeTree(version, deleted)", "sql": "SELECT engine_full LIKE '%ReplacingMergeTree(version, deleted)%' FROM system.tables WHERE database='lab' AND name='users_state'", "expect": 1},
            {"msg": "FINAL hides deleted users → 900 rows", "sql": "SELECT count() FROM lab.users_state FINAL", "expect": 900},
        ],
        "solution": [
            "CREATE TABLE lab.users_state (user_id UInt32, name String, version UInt32, deleted UInt8) ENGINE = ReplacingMergeTree(version, deleted) ORDER BY user_id",
            "INSERT INTO lab.users_state SELECT * FROM lab.user_changes",
        ],
        "hint": "`is_deleted` column must be UInt8 (0/1) and requires a version column.",
    },
    {
        "id": "d3-collapsing", "objective": "dedup-3", "title": "Frequent updates with CollapsingMergeTree", "difficulty": 3, "minutes": 10,
        "prompt": (
            "`lab.session_changes (user_id UInt64, pages UInt32, duration UInt32, sign Int8, batch UInt8)` is a feed of *state* (`sign=1`) and *cancel* (`sign=-1`) rows. "
            "Batch 1 = initial states, batch 2 = cancel rows for users whose session changed, batch 3 = their new states.\n\n"
            "1. Create **`lab.sessions`** as `CollapsingMergeTree(sign)` ordered by `user_id` with columns `user_id, pages, duration, sign`; "
            "load the batches **in order, as three separate INSERTs** (collapsing relies on a cancel row coming *after* the state it cancels).\n"
            "2. Write a query on `lab.sessions` that returns the **current** per-user totals: `user_id, pages, duration`, "
            "using sign-weighted sums (`sum(col*sign)`), only users with `sum(sign) > 0`, ordered by `pages` desc then `user_id`, **top 10**."
        ),
        "setup": [
            "CREATE TABLE lab.session_changes (user_id UInt64, pages UInt32, duration UInt32, sign Int8, batch UInt8) ENGINE = MergeTree ORDER BY (batch, user_id)",
            "INSERT INTO lab.session_changes SELECT number, 5, 100, 1, 1 FROM numbers(1000)",
            "INSERT INTO lab.session_changes SELECT number, 5, 100, -1, 2 FROM numbers(1000) WHERE number % 2 = 0",
            "INSERT INTO lab.session_changes SELECT number, 5 + number % 7, 100 + number % 50, 1, 3 FROM numbers(1000) WHERE number % 2 = 0",
        ],
        "checks": [
            {"msg": "engine is CollapsingMergeTree(sign)", "sql": "SELECT engine_full LIKE '%CollapsingMergeTree(sign)%' FROM system.tables WHERE database='lab' AND name='sessions'", "expect": 1},
            {"msg": "sign-weighted sum equals the feed", "sql": "SELECT sum(pages * sign), sum(sign) FROM lab.sessions", "expect_sql": "SELECT sum(pages * sign), sum(sign) FROM lab.session_changes"},
        ],
        "answer": "SELECT user_id, sum(pages * sign) AS pages, sum(duration * sign) AS duration FROM lab.session_changes GROUP BY user_id HAVING sum(sign) > 0 ORDER BY pages DESC, user_id LIMIT 10",
        "ordered": True,
        "solution": [
            "CREATE TABLE lab.sessions (user_id UInt64, pages UInt32, duration UInt32, sign Int8) ENGINE = CollapsingMergeTree(sign) ORDER BY user_id",
            "INSERT INTO lab.sessions SELECT user_id, pages, duration, sign FROM lab.session_changes WHERE batch = 1",
            "INSERT INTO lab.sessions SELECT user_id, pages, duration, sign FROM lab.session_changes WHERE batch = 2",
            "INSERT INTO lab.sessions SELECT user_id, pages, duration, sign FROM lab.session_changes WHERE batch = 3",
            "SELECT user_id, sum(pages * sign) AS pages, sum(duration * sign) AS duration FROM lab.sessions GROUP BY user_id HAVING sum(sign) > 0 ORDER BY pages DESC, user_id LIMIT 10",
        ],
        "hint": "Collapsing happens at merge time, so always multiply by `sign` and `HAVING sum(sign) > 0`. If rows can arrive out of order, VersionedCollapsingMergeTree is the safer engine.",
    },
]

BY_ID = {c["id"]: c for c in CHALLENGES}
