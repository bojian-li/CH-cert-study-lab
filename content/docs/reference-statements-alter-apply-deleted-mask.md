> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for Apply mask of deleted rows

# ALTER TABLE ... APPLY DELETED MASK

```sql theme={null}
ALTER TABLE [db].name [ON CLUSTER cluster] APPLY DELETED MASK [IN PARTITION partition_id]
```

The command applies mask created by [lightweight delete](/docs/reference/statements/delete.md) and forcefully removes rows marked as deleted from disk. This command is a heavyweight mutation, and it semantically equals to query `ALTER TABLE [db].name DELETE WHERE _row_exists = 0`.

> [!NOTE]
>
> It only works for tables in the [`MergeTree`](/docs/reference/engines/table-engines/mergetree-family/mergetree) family (including [replicated](/docs/reference/engines/table-engines/mergetree-family/replication.md) tables).

**See also**

* [Lightweight deletes](/docs/reference/statements/delete.md)
* [Heavyweight deletes](/docs/reference/statements/alter/delete.md)

**Part of:** `ALTER`
