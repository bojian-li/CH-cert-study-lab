> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Dictionary Sources

> Dictionary source types configuration

## Syntax

> [!TIP]
>
> If you are using a dictionary with ClickHouse Cloud please use the DDL query option to create your dictionaries, and create your dictionary as user `default`.
> Also, verify the list of supported dictionary sources in the [Cloud Compatibility guide](/docs/products/cloud/guides/cloud-compatibility.md).

A dictionary can be connected to ClickHouse from many different sources.
The source is configured in the `source` section for configuration file and using the `SOURCE` clause for DDL statement.

**DDL**

```sql theme={null}
CREATE DICTIONARY dict_name (...)
...
SOURCE(SOURCE_TYPE(param1 val1 ... paramN valN)) -- Source configuration
...
```

**Configuration file**

```xml theme={null}
<clickhouse>
  <dictionary>
    ...
    <source>
      <source_type>
        <!-- Source configuration -->
      </source_type>
    </source>
    ...
  </dictionary>
  ...
</clickhouse>
```

## Supported dictionary sources

The following source types (`SOURCE_TYPE`/`source_type`) are available:

* [Local file](/docs/reference/statements/create/dictionary/sources/local-file.md)
* [Executable File](/docs/reference/statements/create/dictionary/sources/executable-file.md)
* [Executable Pool](/docs/reference/statements/create/dictionary/sources/executable-pool.md)
* [HTTP(S)](/docs/reference/statements/create/dictionary/sources/http.md)
* DBMS
  * [ODBC](/docs/reference/statements/create/dictionary/sources/odbc.md)
  * [MySQL](/docs/reference/statements/create/dictionary/sources/mysql.md)
  * [ClickHouse](/docs/reference/statements/create/dictionary/sources/clickhouse.md)
  * [MongoDB](/docs/reference/statements/create/dictionary/sources/mongodb.md)
  * [Redis](/docs/reference/statements/create/dictionary/sources/redis.md)
  * [Cassandra](/docs/reference/statements/create/dictionary/sources/cassandra.md)
  * [PostgreSQL](/docs/reference/statements/create/dictionary/sources/postgresql.md)
  * [YTsaurus](/docs/reference/statements/create/dictionary/sources/ytsaurus.md)
* [YAMLRegExpTree](/docs/reference/statements/create/dictionary/sources/yamlregexptree.md)
* [Null](/docs/reference/statements/create/dictionary/sources/null.md)

For source types [Local file](/docs/reference/statements/create/dictionary/sources/local-file.md), [Executable file](/docs/reference/statements/create/dictionary/sources/executable-file.md), [HTTP(s)](/docs/reference/statements/create/dictionary/sources/http.md), [ClickHouse](/docs/reference/statements/create/dictionary/sources/clickhouse.md)
optional settings are available:

**DDL**

```sql highlight={2} theme={null}
SOURCE(FILE(path './user_files/os.tsv' format 'TabSeparated'))
SETTINGS(format_csv_allow_single_quotes = 0)
```

**Configuration file**

```xml highlight={7} theme={null}
<source>
  <file>
    <path>/opt/dictionaries/os.tsv</path>
    <format>TabSeparated</format>
  </file>
  <settings>
      <format_csv_allow_single_quotes>0</format_csv_allow_single_quotes>
  </settings>
</source>
```

## Column order of a custom query

The [ClickHouse](/docs/reference/statements/create/dictionary/sources/clickhouse.md),
[MySQL](/docs/reference/statements/create/dictionary/sources/mysql.md),
[PostgreSQL](/docs/reference/statements/create/dictionary/sources/postgresql.md) and
[ODBC](/docs/reference/statements/create/dictionary/sources/odbc.md) sources accept a `query` field that
replaces the query ClickHouse would otherwise build from `table` and `where`.

A dictionary expects the columns of that result in a fixed order, which is not the order the
attributes are written in the `CREATE DICTIONARY` statement:

1. the key column(s), in `PRIMARY KEY` order;
2. for a [`range_hashed`](/docs/reference/statements/create/dictionary/layouts/range-hashed) or
   `complex_key_range_hashed` dictionary, the `range_min` column, then the `range_max` column;
3. the remaining attributes, in the order they are declared.

The ClickHouse source matches the result to that order by column name, so with it the order of
the `query` does not matter as long as every column is named after the attribute it fills. The
MySQL, PostgreSQL and ODBC sources take the columns by position, so with those a `query` whose
columns are in any other order loads values into the wrong attributes. Depending on the types
involved, the dictionary either fails to load with a conversion error or stores wrong values, so
write the `query` in the order above:

```sql theme={null}
CREATE DICTIONARY contracts (
    meter_no String,
    id Int64,
    contract_time Date,
    end_date Date
)
PRIMARY KEY meter_no
-- The key comes first, then the range columns, then the remaining attributes.
SOURCE(POSTGRESQL(... query 'SELECT meter_no, contract_time, end_date, id FROM contracts'))
LAYOUT(RANGE_HASHED())
RANGE(MIN contract_time MAX end_date)
LIFETIME(300)
```
