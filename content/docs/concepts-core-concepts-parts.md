> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Table parts

> What are data parts in ClickHouse

## What are table parts in ClickHouse?

The data from each table in the ClickHouse [MergeTree engine family](/docs/reference/engines/table-engines/mergetree-family/index.md) is organized on disk as a collection of immutable `data parts`.

To illustrate this, we use [this](https://sql.clickhouse.com/?query=U0hPVyBDUkVBVEUgVEFCTEUgdWsudWtfcHJpY2VfcGFpZF9zaW1wbGU\&run_query=true\&tab=results) table (adapted from the [UK property prices dataset](/docs/get-started/sample-datasets/uk-price-paid.md)) tracking the date, town, street, and price for sold properties in the United Kingdom:

```sql theme={null}
CREATE TABLE uk.uk_price_paid_simple
(
    date Date,
    town LowCardinality(String),
    street LowCardinality(String),
    price UInt32
)
ENGINE = MergeTree
ORDER BY (town, street);
```

You can [query this table](https://sql.clickhouse.com/?query=U0VMRUNUICogRlJPTSB1ay51a19wcmljZV9wYWlkX3NpbXBsZTs\&run_query=true\&tab=results) in our ClickHouse SQL Playground.

A data part is created whenever a set of rows is inserted into the table. The following diagram sketches this:

![](https://mintcdn.com/private-7c7dfe99/1Nz1dAkMe4yV28t-/images/managing-data/core-concepts/part.webp?fit=max\&auto=format\&n=1Nz1dAkMe4yV28t-\&q=85\&s=2413703ca45d0d4e31fa34468c308824)

When a ClickHouse server processes the example insert with 4 rows (e.g., via an [INSERT INTO statement](/docs/reference/statements/insert-into.md)) sketched in the diagram above, it performs several steps:

**1. Sorting**

The rows are sorted by the table's sorting key `(town, street)`, and a [sparse primary index](/docs/guides/clickhouse/data-modelling/sparse-primary-indexes.md) is generated for the sorted rows.

**2. Splitting**

The sorted data is split into columns.

**3. Compression**

Each column is [compressed](https://clickhouse.com/blog/optimize-clickhouse-codecs-compression-schema).

**4. Writing to disk**

The compressed columns are saved as binary column files within a new directory representing the insert's data part. The sparse primary index is also compressed and stored in the same directory.

Depending on the table's specific engine, additional transformations [may](/docs/reference/settings/session-settings) take place alongside sorting.

Data parts are self-contained, including all metadata needed to interpret their contents without requiring a central catalog. Beyond the sparse primary index, parts contain additional metadata, such as secondary [data skipping indexes](/docs/concepts/features/performance/skip-indexes/skipping-indexes.md), [column statistics](https://clickhouse.com/blog/clickhouse-release-23-11#column-statistics-for-prewhere), checksums, min-max indexes (if [partitioning](/docs/concepts/core-concepts/partitions.md) is used), and [more](https://github.com/ClickHouse/ClickHouse/blob/a065b11d591f22b5dd50cb6224fab2ca557b4989/src/Storages/MergeTree/MergeTreeData.h#L104).

## Part merges

To manage the number of parts per table, a [background merge](/docs/concepts/core-concepts/merges.md) job periodically combines smaller parts into larger ones until they reach a [configurable](/docs/reference/settings/merge-tree-settings/max-bytes.md#max_bytes_to_merge_at_max_space_in_pool) compressed size (typically \~150 GB). Merged parts are marked as inactive and deleted after a [configurable](/docs/reference/settings/merge-tree-settings/other.md#old_parts_lifetime) time interval. Over time, this process creates a hierarchical structure of merged parts, which is why it's called a MergeTree table:

![](https://mintcdn.com/private-7c7dfe99/1Nz1dAkMe4yV28t-/images/managing-data/core-concepts/merges.webp?fit=max\&auto=format\&n=1Nz1dAkMe4yV28t-\&q=85\&s=0dca1cd81c43dbdb1c831fa559ff27cc)

To minimize the number of initial parts and the overhead of merges, database clients are [encouraged](https://clickhouse.com/blog/asynchronous-data-inserts-in-clickhouse#data-needs-to-be-batched-for-optimal-performance) to either insert tuples in bulk, e.g. 20,000 rows at once, or to use the [asynchronous insert mode](https://clickhouse.com/blog/asynchronous-data-inserts-in-clickhouse), in which ClickHouse buffers rows from multiple incoming INSERTs into the same table and creates a new part only after the buffer size exceeds a configurable threshold, or a timeout expires.

## Monitoring table parts

You can [query](https://sql.clickhouse.com/?query=U0VMRUNUIF9wYXJ0CkZST00gdWsudWtfcHJpY2VfcGFpZF9zaW1wbGUKR1JPVVAgQlkgX3BhcnQKT1JERVIgQlkgX3BhcnQgQVNDOw\&run_query=true\&tab=results) the list of all currently existing active parts of our example table by using the [virtual column](/docs/reference/engines/table-engines/index.md#table_engines-virtual_columns) `_part`:

```sql theme={null}
SELECT _part
FROM uk.uk_price_paid_simple
GROUP BY _part
ORDER BY _part ASC;
```

```response theme={null}
   ┌─_part───────┐
1. │ all_0_5_1   │
2. │ all_12_17_1 │
3. │ all_18_23_1 │
4. │ all_6_11_1  │
   └─────────────┘
```

The query above retrieves the names of directories on disk, with each directory representing an active data part of the table. The components of these directory names have specific meanings, which are documented [here](https://github.com/ClickHouse/ClickHouse/blob/f90551824bb90ade2d8a1d8edd7b0a3c0a459617/src/Storages/MergeTree/MergeTreeData.h#L130) for those interested in exploring further.

Alternatively, ClickHouse tracks info for all parts of all tables in the [system.parts](/docs/reference/system-tables/parts.md) system table, and the following query [returns](https://sql.clickhouse.com/?query=U0VMRUNUCiAgICBuYW1lLAogICAgbGV2ZWwsCiAgICByb3dzCkZST00gc3lzdGVtLnBhcnRzCldIRVJFIChkYXRhYmFzZSA9ICd1aycpIEFORCAoYHRhYmxlYCA9ICd1a19wcmljZV9wYWlkX3NpbXBsZScpIEFORCBhY3RpdmUKT1JERVIgQlkgbmFtZSBBU0M7\&run_query=true\&tab=results) for our example table above the list of all currently active parts, their merge level, and the number of rows stored in these parts:

```sql theme={null}
SELECT
    name,
    level,
    rows
FROM system.parts
WHERE (database = 'uk') AND (`table` = 'uk_price_paid_simple') AND active
ORDER BY name ASC;
```

```response theme={null}
   ┌─name────────┬─level─┬────rows─┐
1. │ all_0_5_1   │     1 │ 6368414 │
2. │ all_12_17_1 │     1 │ 6442494 │
3. │ all_18_23_1 │     1 │ 5977762 │
4. │ all_6_11_1  │     1 │ 6459763 │
   └─────────────┴───────┴─────────┘
```

The merge level is incremented by one with each additional merge on the part. A level of 0 indicates this is a new part that hasn't been merged yet.
