> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> System table containing information about existing constraints in all tables.

# system.constraints

## Description

Contains information about existing constraints in all tables.

Constraints defined on [temporary tables](/docs/reference/statements/create/table/temporary-table.md) are visible in `system.constraints` only in the session where they were created. They are shown with an empty `database` field.

## Columns

* `database` ([String](/docs/reference/data-types/string.md)) — Database name.
* `table` ([String](/docs/reference/data-types/string.md)) — Table name.
* `name` ([String](/docs/reference/data-types/string.md)) — Constraint name.
* `type` ([Enum8('CHECK' = 0, 'ASSUME' = 1)](/docs/reference/data-types/enum.md)) — Constraint type.
* `expression` ([String](/docs/reference/data-types/string.md)) — Constraint expression.

## Example

```sql theme={null}
SELECT * FROM system.constraints LIMIT 2 FORMAT Vertical;
```

```text theme={null}
Row 1:
──────
database:    default
table:       hits
name:        check_hits
type:        CHECK
expression:  CounterID > 0

Row 2:
──────
database:    default
table:       hits
name:        assume_positive
type:        ASSUME
expression:  WatchID > 0
```
