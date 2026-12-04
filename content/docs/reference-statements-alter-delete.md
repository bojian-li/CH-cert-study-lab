> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for ALTER TABLE ... DELETE Statement

# ALTER TABLE ... DELETE

```sql theme={null}
ALTER TABLE [db.]table [ON CLUSTER cluster] DELETE [IN PARTITION partition_expr1 [, partition_expr2 ...]] WHERE filter_expr
```

Deletes data matching the specified filtering expression. Implemented as a [mutation](/docs/reference/statements/alter/index.md#mutations).

> [!WARNING]
>
> The `ALTER TABLE` prefix signals that this is a heavyweight operation, unlike similar queries in OLTP databases. `ALTER TABLE ... DELETE` rewrites every data part containing rows that match the filtering expression, generating substantial write I/O. Use it sparingly, as it can affect `SELECT` performance.
>
> For `MergeTree` tables, consider using the [`DELETE FROM` query](/docs/reference/statements/delete), which performs a lightweight delete and can be considerably faster. For workloads that require frequent deletions or corrections, consider using [`ReplacingMergeTree`](/docs/concepts/features/operations/update/replacing-merge-tree) or [`CollapsingMergeTree`](/docs/reference/engines/table-engines/mergetree-family/collapsingmergetree).

The `filter_expr` must be of type `UInt8`. The query deletes rows in the table for which this expression takes a non-zero value.

One query can contain several commands separated by commas.

The `IN PARTITION` clause limits the mutation to the listed partitions. Without it, on tables of the `ReplicatedMergeTree` family, when the [optimize\_mutations\_with\_partition\_pruning](/docs/reference/settings/session-settings/optimize.md) setting is enabled (the default), ClickHouse automatically detects partition key conditions in `filter_expr` and only mutates the affected partitions. On non-replicated `MergeTree` tables, use an explicit `IN PARTITION` clause to limit the mutation to specific partitions.

The synchronicity of the query processing is defined by the [mutations\_sync](/docs/reference/settings/session-settings/mutations.md#mutations_sync) setting. By default, it is asynchronous.

**See also**

* [Mutations](/docs/reference/statements/alter/index.md#mutations)
* [Synchronicity of ALTER Queries](/docs/reference/statements/alter/index.md#synchronicity-of-alter-queries)
* [mutations\_sync](/docs/reference/settings/session-settings/mutations.md#mutations_sync) setting

## Related content

* Blog: [Handling Updates and Deletes in ClickHouse](https://clickhouse.com/blog/handling-updates-and-deletes-in-clickhouse)
