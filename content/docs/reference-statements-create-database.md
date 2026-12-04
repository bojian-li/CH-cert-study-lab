> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for CREATE DATABASE

# CREATE DATABASE

Creates a new database.

```sql theme={null}
CREATE DATABASE [IF NOT EXISTS] db_name [ON CLUSTER cluster] [ENGINE = engine(...)] [SETTINGS ...] [COMMENT 'Comment']
```

## Clauses

### IF NOT EXISTS

If the `db_name` database already exists, then ClickHouse does not create a new database and:

* Doesn't throw an exception if clause is specified.
* Throws an exception if clause isn't specified.

### ON CLUSTER

ClickHouse creates the `db_name` database on all the servers of a specified cluster. More details in a [Distributed DDL](/docs/reference/statements/distributed-ddl.md) article.

### ENGINE

By default, ClickHouse uses its own [Atomic](/docs/reference/engines/database-engines/atomic.md) database engine. There are also [MySQL](/docs/reference/engines/database-engines/mysql.md), [PostgresSQL](/docs/reference/engines/database-engines/postgresql.md), [MaterializedPostgreSQL](/docs/reference/engines/database-engines/materialized-postgresql.md), [Replicated](/docs/reference/engines/database-engines/replicated.md), [SQLite](/docs/reference/engines/database-engines/sqlite.md).

### COMMENT

You can add a comment to the database when you are creating it.

The comment is supported for all database engines.

**Syntax**

```sql theme={null}
CREATE DATABASE db_name ENGINE = engine(...) COMMENT 'Comment'
```

**Example**

```sql title="Query" theme={null}
CREATE DATABASE db_comment ENGINE = Memory COMMENT 'The temporary database';
SELECT name, comment FROM system.databases WHERE name = 'db_comment';
```

```text title="Response" theme={null}
┌─name───────┬─comment────────────────┐
│ db_comment │ The temporary database │
└────────────┴────────────────────────┘
```

### SETTINGS

The `SETTINGS` clause may be used without an `ENGINE` clause, in which case the default database engine
(`Atomic`) is used. It may hold both settings of the database engine and ordinary query settings; each
name is dispatched to whichever of the two it belongs to.

#### disk

The disk used to store the table metadata files of the database. It can name a disk from the server
configuration, or define one inline with the `disk` function, the same way a single table does:

```sql theme={null}
CREATE DATABASE db_name SETTINGS disk = 'db_disk';
CREATE DATABASE db_name SETTINGS disk = disk(type = 'local', path = '/var/lib/clickhouse-disks/db_disk');
```

Applies to database engines that store table metadata on disk (`Atomic`, `Ordinary`). If unspecified,
the disk defined in the `database_disk.disk` server setting is used.

#### lazy\_load\_tables

When enabled, tables are not fully loaded during database startup. Instead, a lightweight proxy is created for each table and the real table engine is materialized on first access. This reduces startup time and memory usage for databases with many tables where only a subset is actively queried.

```sql theme={null}
CREATE DATABASE db_name ENGINE = Atomic SETTINGS lazy_load_tables = 1;
```

Applies to database engines that store table metadata on disk (e.g. `Atomic`, `Ordinary`). Views, materialized views, dictionaries, `Alias` tables, `TimeSeries` tables, and tables backed by table functions are always loaded eagerly regardless of this setting.

**When to use:** This setting is useful for databases with a large number of tables (hundreds or thousands) where only a subset is actively queried. It reduces server startup time and memory usage by deferring the creation of table engine objects, scanning of data parts, and initialization of background threads until first access.

**Impact on `system.tables`:**

* Before a table is accessed, `system.tables` shows its engine as `TableProxy`. After first access, it shows the real engine name (e.g. `MergeTree`).
* Columns like `total_rows` and `total_bytes` return `NULL` for unloaded tables because the real storage has not been created yet.

**Interaction with DDL operations:**

* `SELECT`, `INSERT`, `ALTER`, `DROP` transparently trigger loading of the real table engine on first use.
* `RENAME TABLE` works without triggering a load.
* Once a table is loaded, it stays loaded for the lifetime of the server process.

**Limitations:**

* Monitoring tools that rely on `system.tables` metadata (e.g. `total_rows`, `engine`) may see incomplete information for unloaded tables.
* The first query to an unloaded table incurs a one-time loading cost (parsing the stored `CREATE TABLE` statement and initializing the engine).

Default value: `0` (disabled).
