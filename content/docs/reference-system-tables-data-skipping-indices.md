> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> System table containing information about existing data skipping indices in all the tables.

# system.data_skipping_indices

## Description

Contains information about existing data skipping indices in all the tables.

## Columns

* `database` ([String](/docs/reference/data-types/string.md)) — Database name.
* `table` ([String](/docs/reference/data-types/string.md)) — Table name.
* `name` ([String](/docs/reference/data-types/string.md)) — Index name.
* `type` ([String](/docs/reference/data-types/string.md)) — Index type.
* `type_full` ([String](/docs/reference/data-types/string.md)) — Index type expression from create statement.
* `expr` ([String](/docs/reference/data-types/string.md)) — Expression for the index calculation.
* `creation` ([Enum8('Explicit' = 0, 'Implicit' = 1)](/docs/reference/data-types/enum.md)) — Whether the index was created implicitly (via add\_minmax\_index\_for\_numeric\_columns or similar)
* `granularity` ([UInt64](/docs/reference/data-types/int-uint.md)) — The number of granules in the block.
* `data_compressed_bytes` ([UInt64](/docs/reference/data-types/int-uint.md)) — The size of compressed data, in bytes.
* `data_uncompressed_bytes` ([UInt64](/docs/reference/data-types/int-uint.md)) — The size of decompressed data, in bytes.
* `marks_bytes` ([UInt64](/docs/reference/data-types/int-uint.md)) — The size of marks, in bytes.

## Example

```sql theme={null}
SELECT * FROM system.data_skipping_indices LIMIT 2 FORMAT Vertical;
```

```text theme={null}
Row 1:
──────
database:                default
table:                   user_actions
name:                    clicks_idx
type:                    minmax
type_full:               minmax
expr:                    clicks
creation:                Explicit
granularity:             1
data_compressed_bytes:   58
data_uncompressed_bytes: 6
marks_bytes:             48

Row 2:
──────
database:                default
table:                   users
name:                    contacts_null_idx
type:                    minmax
type_full:               minmax
expr:                    assumeNotNull(contacts_null)
creation:                Explicit
granularity:             1
data_compressed_bytes:   58
data_uncompressed_bytes: 6
marks_bytes:             48
```
