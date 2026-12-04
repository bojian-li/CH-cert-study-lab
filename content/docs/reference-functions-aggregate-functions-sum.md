> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Calculates the sum. Only works for numbers.

# sum

## sum

Introduced in: v1.1.0

Calculates the sum of numeric values or of intervals.

**Syntax**

```sql theme={null}
sum(num)
```

**Arguments**

* `num` — Column of numeric values or of intervals. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal*`](/docs/reference/data-types/decimal) or [`Interval`](/docs/reference/data-types/special-data-types/interval)

**Returned value**

Returns the sum of the values. For an `Interval` argument the result is an interval of the same unit, and an empty input gives a zero-length interval. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal*`](/docs/reference/data-types/decimal) or [`Interval`](/docs/reference/data-types/special-data-types/interval)

**Examples**

**Computing sum of employee salaries**

```sql title=Query theme={null}
CREATE TABLE employees
(
    id UInt32,
    name String,
    salary UInt32
)
ENGINE = Memory;

INSERT INTO employees VALUES
    (87432, 'John Smith', 45680),
    (59018, 'Jane Smith', 72350),
    (20376, 'Ivan Ivanovich', 58900),
    (71245, 'Anastasia Ivanovna', 89210);

SELECT sum(salary) FROM employees;
```

```response title=Response theme={null}
┌─sum(salary)─┐
│      266140 │
└─────────────┘
```

**Total time spent on requests**

```sql title=Query theme={null}
CREATE TABLE requests
(
    req_id UInt32,
    duration IntervalMillisecond
)
ENGINE = Memory;

INSERT INTO requests VALUES (1, 100), (2, 200), (3, 300);

SELECT sum(duration) AS total_duration, toTypeName(total_duration) FROM requests;
```

```response title=Response theme={null}
┌─total_duration─┬─toTypeName(total_duration)─┐
│            600 │ IntervalMillisecond        │
└────────────────┴────────────────────────────┘
```
