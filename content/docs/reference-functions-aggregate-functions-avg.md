> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Calculates the arithmetic mean.

# avg

## avg

Introduced in: v1.1.0

Calculates the arithmetic mean.

**Syntax**

```sql theme={null}
avg(x)
```

**Arguments**

* `x` — Input values. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal`](/docs/reference/data-types/decimal) or [`Date`](/docs/reference/data-types/date) or [`Date32`](/docs/reference/data-types/date32) or [`DateTime`](/docs/reference/data-types/datetime) or [`DateTime64(P)`](/docs/reference/data-types/datetime64) or [`Time`](/docs/reference/data-types/time) or [`Time64(P)`](/docs/reference/data-types/time64) or [`Interval`](/docs/reference/data-types/special-data-types/interval)

**Returned value**

Returns the arithmetic mean. For a numeric `x` the result is a `Float64`, and `NaN` if `x` is empty. For a date, time or interval `x` the result keeps the type of `x`: the mean is rounded to the nearest representable value, and an empty `x` gives the zero value of that type. If `x` is [`Nullable`](/docs/reference/data-types/nullable), the result type is `Nullable(T)`, where `T` is the result type for the corresponding non-`Nullable` `x` (`Float64` for numeric inputs); an empty input returns `NULL`. [`Float64`](/docs/reference/data-types/float) or [`Date`](/docs/reference/data-types/date) or [`Date32`](/docs/reference/data-types/date32) or [`DateTime`](/docs/reference/data-types/datetime) or [`DateTime64(P)`](/docs/reference/data-types/datetime64) or [`Time`](/docs/reference/data-types/time) or [`Time64(P)`](/docs/reference/data-types/time64) or [`Interval`](/docs/reference/data-types/special-data-types/interval)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT avg(x) FROM VALUES('x Int8', 0, 1, 2, 3, 4, 5);
```

```response title=Response theme={null}
┌─avg(x)─┐
│    2.5 │
└────────┘
```

**Empty table returns NaN**

```sql title=Query theme={null}
CREATE TABLE test (t UInt8) ENGINE = Memory;

SELECT avg(t) FROM test;
```

```response title=Response theme={null}
┌─avg(t)─┐
│    nan │
└────────┘
```

**Average of an interval**

```sql title=Query theme={null}
CREATE TABLE requests (req_id Int64, duration IntervalMillisecond) ENGINE = Memory;

INSERT INTO requests VALUES (1, 100), (2, 200), (3, 300);

SELECT avg(duration) AS avg_duration, toTypeName(avg_duration) FROM requests;
```

```response title=Response theme={null}
┌─avg_duration─┬─toTypeName(avg_duration)─┐
│          200 │ IntervalMillisecond      │
└──────────────┴──────────────────────────┘
```
