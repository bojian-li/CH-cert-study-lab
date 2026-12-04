> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Calculates the `arg` value for a maximum `val` value.

# argMax

Alias: `max_by`

## argMax

Introduced in: v1.1.0

Calculates the `arg` value for a maximum `val` value. If there are multiple rows with equal `val` being the maximum, which of the associated `arg` is returned is not deterministic.
Both parts the `arg` and the `max` behave as [aggregate functions](/docs/reference/functions/aggregate-functions/index.md), they both [skip `Null`](/docs/reference/functions/aggregate-functions/index#null-processing) during processing and return not `Null` values if not `Null` values are available.

**See also**

* [Tuple](/docs/reference/data-types/tuple.md)

**Syntax**

```sql theme={null}
argMax(arg, val)
```

**Aliases**: `max_by`

**Arguments**

* `arg` — Argument for which to find the maximum value. [`const String`](/docs/reference/data-types/string)
* `val` — The maximum value. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime) or [`Tuple`](/docs/reference/data-types/tuple)

**Returned value**

Returns the `arg` value that corresponds to maximum `val` value. Type matches `arg` type.

**Examples**

**Basic usage**

```sql title=Query theme={null}
CREATE TABLE salary
(
    user String,
    salary UInt32
)
ENGINE = Memory AS
SELECT *
FROM VALUES(('worker', 1000), ('manager', 3000), ('director', 5000));

SELECT argMax(user, salary) FROM salary;
```

```response title=Response theme={null}
┌─argMax(user, salary)─┐
│ director             │
└──────────────────────┘
```

**Extended example with NULL handling**

```sql title=Query theme={null}
CREATE TABLE test
(
    a Nullable(String),
    b Nullable(Int64)
)
ENGINE = Memory AS
SELECT *
FROM VALUES(('a', 1), ('b', 2), ('c', 2), (NULL, 3), (NULL, NULL), ('d', NULL));

SELECT argMax(a, b), max(b) FROM test;
```

```response title=Response theme={null}
┌─argMax(a, b)─┬─max(b)─┐
│ b            │      3 │
└──────────────┴────────┘
```

**Using Tuple in arguments**

```sql title=Query theme={null}
SELECT argMax(a, (b,a)) FROM test;
```

```response title=Response theme={null}
┌─argMax(a, (b, a))─┐
│ c                 │
└───────────────────┘
```
