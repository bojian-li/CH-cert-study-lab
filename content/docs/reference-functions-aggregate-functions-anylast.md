> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Selects the last encountered value of a column.

# anyLast

## anyLast

Introduced in: v1.1.0

Selects the last encountered value of a column.

> [!WARNING]
>
> As a query can be executed in arbitrary order, the result of this function is non-deterministic.
> If you need an arbitrary but deterministic result, use functions [min](/docs/reference/functions/aggregate-functions/min.md) or [max](/docs/reference/functions/aggregate-functions/max.md).

By default, the function never returns NULL, i.e. ignores NULL values in the input column.
However, if the function is used with the `RESPECT NULLS` modifier, it returns the last value reads no matter if NULL or not.

**Syntax**

```sql theme={null}
anyLast(column) [RESPECT NULLS]
```

**Aliases**: `last_value`

**Arguments**

* `column` — The column name. [`Any`](/docs/reference/data-types/index)

**Returned value**

Returns the last value encountered. [`Any`](/docs/reference/data-types/index)

**Examples**

**Usage example**

```sql title=Query theme={null}
CREATE TABLE tab(city Nullable(String)) ENGINE=Memory;
INSERT INTO tab (city) VALUES ('Amsterdam'), (NULL), ('New York'), ('Tokyo'), ('Valencia'), (NULL);
SELECT anyLast(city), anyLastRespectNulls(city) FROM tab;
```

```response title=Response theme={null}
┌─anyLast(city)─┬─anyLastRespectNulls(city)─┐
│ Valencia      │ ᴺᵁᴸᴸ                      │
└───────────────┴───────────────────────────┘
```
