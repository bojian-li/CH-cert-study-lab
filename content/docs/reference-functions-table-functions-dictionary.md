> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Displays the dictionary data as a ClickHouse table. Works the same way as the Dictionary engine.

# dictionary

Displays the [dictionary](/docs/reference/statements/create/dictionary.md) data as a ClickHouse table. Works the same way as [Dictionary](/docs/reference/engines/table-engines/special/dictionary.md) engine.

## Syntax

```sql theme={null}
dictionary('dict')
```

## Arguments

* `dict` — A dictionary name. [String](/docs/reference/data-types/string.md).

## Returned value

A ClickHouse table.

## Examples

Input table `dictionary_source_table`:

```text theme={null}
┌─id─┬─value─┐
│  0 │     0 │
│  1 │     1 │
└────┴───────┘
```

Create a dictionary:

```sql title="Query" theme={null}
CREATE DICTIONARY new_dictionary(id UInt64, value UInt64 DEFAULT 0) PRIMARY KEY id
SOURCE(CLICKHOUSE(HOST 'localhost' PORT tcpPort() USER 'default' TABLE 'dictionary_source_table')) LAYOUT(DIRECT());
```

```sql title="Query" theme={null}
SELECT * FROM dictionary('new_dictionary');
```

```text title="Response" theme={null}
┌─id─┬─value─┐
│  0 │     0 │
│  1 │     1 │
└────┴───────┘
```

## Related

* [Dictionary engine](/docs/reference/engines/table-engines/special/dictionary.md)
