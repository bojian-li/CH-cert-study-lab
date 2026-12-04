> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Calculates the `arg` value for a minimum `val` value. If there are multiple rows with equal `val` being the maximum, which of the associated `arg` is returned is not deterministic.

# argMin

Alias: `min_by`

## argMin

Introduced in: v1.1.0

Calculates the `arg` value for a minimum `val` value. If there are multiple rows with equal `val` being the maximum, which of the associated `arg` is returned is not deterministic.
Both parts the `arg` and the `min` behave as [aggregate functions](/docs/reference/functions/aggregate-functions/index.md), they both [skip `Null`](/docs/reference/functions/aggregate-functions/index#null-processing) during processing and return not `Null` values if not `Null` values are available.

**See also**

* [Tuple](/docs/reference/data-types/tuple.md)

**Syntax**

```sql theme={null}
argMin(arg, val)
```

**Aliases**: `min_by`

**Arguments**

* `arg` — Argument for which to find the maximum value. [`const String`](/docs/reference/data-types/string)
* `val` — The minimum value. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime) or [`Tuple`](/docs/reference/data-types/tuple)

**Returned value**

Returns the `arg` value that corresponds to minimum `val` value. Type matches `arg` type.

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

SELECT argMin(user, salary) FROM salary;
```

```response title=Response theme={null}
┌─argMin(user, salary)─┐
│ worker               │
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
FROM VALUES((NULL, 0), ('a', 1), ('b', 2), ('c', 2), (NULL, NULL), ('d', NULL));

SELECT argMin(a, b), min(b) FROM test;
```

```response title=Response theme={null}
┌─argMin(a, b)─┬─min(b)─┐
│ a            │      0 │
└──────────────┴────────┘
```

**Using Tuple in arguments**

```sql title=Query theme={null}
SELECT argMin(a, (b, a)), min(tuple(b, a)) FROM test;
```

```response title=Response theme={null}
┌─argMin(a, (b, a))─┬─min((b, a))─┐
│ a                 │ (0,NULL)    │
└───────────────────┴─────────────┘
```
