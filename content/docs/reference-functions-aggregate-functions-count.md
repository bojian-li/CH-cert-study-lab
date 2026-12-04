> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Counts the number of rows or not-NULL values.

# count

## count

Introduced in: v1.1.0

Counts the number of rows or not-NULL values.

ClickHouse supports the following syntaxes for `count`:

* `count(expr)` or `COUNT(DISTINCT expr)`.
* `count()` or `COUNT(*)`. The `count()` syntax is ClickHouse-specific.

**Details**

ClickHouse supports the `COUNT(DISTINCT ...)` syntax.
The behavior of this construction depends on the [`count_distinct_implementation`](/docs/reference/settings/session-settings/count-distinct#count_distinct_implementation) setting.
It defines which of the [uniq\*](/docs/reference/functions/aggregate-functions/uniq.md) functions is used to perform the operation.
The default is the [uniqExact](/docs/reference/functions/aggregate-functions/uniqExact.md) function.

The `SELECT count() FROM table` query is optimized by default using metadata from MergeTree.
If you need to use row-level security, disable optimization using the [`optimize_trivial_count_query`](/docs/reference/settings/session-settings/optimize-trivial#optimize_trivial_count_query) setting.

However `SELECT count(nullable_column) FROM table` query can be optimized by enabling the [`optimize_functions_to_subcolumns`](/docs/reference/settings/session-settings/optimize#optimize_functions_to_subcolumns) setting.
With `optimize_functions_to_subcolumns = 1` the function reads only [`null`](/docs/reference/data-types/nullable#finding-null) subcolumn instead of reading and processing the whole column data.
The query `SELECT count(n) FROM table` transforms to `SELECT sum(NOT n.null) FROM table`.

> [!TIP]
>
> If your `COUNT(DISTINCT expr)` query is slow, consider adding a [`GROUP BY`](/docs/reference/statements/select/group-by) clause as this improves parallelization.
> You can also use a [projection](/docs/reference/statements/alter/projection.md) to create an index on the target column used with `COUNT(DISTINCT target_col)`.

**Syntax**

```sql theme={null}
count([expr])
```

**Arguments**

* `expr` — Optional. An expression. The function counts how many times this expression returned not null. [`Expression`](/docs/reference/data-types/special-data-types/expression)

**Returned value**

Returns the a row count if the function is called without parameters, otherwise returns a count of how many times the passed expression returned not null. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Basic row count**

```sql title=Query theme={null}
CREATE TABLE t (num UInt8) ENGINE = Memory;
INSERT INTO t VALUES (1), (1), (2), (2), (3);

SELECT count() FROM t
```

```response title=Response theme={null}
┌─count()─┐
│       5 │
└─────────┘
```

**COUNT(DISTINCT) example**

```sql title=Query theme={null}
-- This example shows that `count(DISTINCT num)` is performed by the `uniqExact` function according to the `count_distinct_implementation` setting value.
SELECT name, value FROM system.settings WHERE name = 'count_distinct_implementation';
SELECT count(DISTINCT num) FROM t
```

```response title=Response theme={null}
┌─name──────────────────────────┬─value─────┐
│ count_distinct_implementation │ uniqExact │
└───────────────────────────────┴───────────┘
┌─countDistinct(num)─┐
│                  3 │
└────────────────────┘
```
