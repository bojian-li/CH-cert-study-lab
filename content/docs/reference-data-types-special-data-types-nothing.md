> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for the Nothing special data type

# Nothing

The only purpose of this data type is to represent cases where a value is not expected. So you can't create a `Nothing` type value.

For example, literal [NULL](/docs/reference/syntax.md#null) has type of `Nullable(Nothing)`. See more about [Nullable](/docs/reference/data-types/nullable.md).

The `Nothing` type can also used to denote empty arrays:

```sql theme={null}
SELECT toTypeName(array())
```

```text theme={null}
┌─toTypeName(array())─┐
│ Array(Nothing)      │
└─────────────────────┘
```
