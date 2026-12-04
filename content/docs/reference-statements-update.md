> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Lightweight updates simplify the process of updating data in the database using patch parts.

# UPDATE

The lightweight `UPDATE` statement updates rows in a table `[db.]table` that match the expression `filter_expr`.
It is called "lightweight update" to contrast it to the [`ALTER TABLE ... UPDATE`](/docs/reference/statements/alter/update) query, which is a heavyweight process that rewrites entire columns in data parts.
It is only available for the [`MergeTree`](/docs/reference/engines/table-engines/mergetree-family/mergetree) table engine family.

```sql theme={null}
UPDATE [db.]table [ON CLUSTER cluster] SET column1 = expr1 [, ...] [IN PARTITION partition_expr1 [, partition_expr2 ...]] WHERE filter_expr;
```

The `filter_expr` must be of type `UInt8`. This query updates values of the specified columns to the values of the corresponding expressions in rows for which the `filter_expr` takes a non-zero value.
Values are cast to the column type using the `CAST` operator. Updating columns used in the calculation of the primary or partition keys is not supported.

The `IN PARTITION` clause limits the update to the listed partitions. Without it, on tables of the `ReplicatedMergeTree` family, when the [optimize\_mutations\_with\_partition\_pruning](/docs/reference/settings/session-settings/optimize.md) setting is enabled (the default), ClickHouse automatically detects partition key conditions in `filter_expr` and only updates the affected partitions. On non-replicated `MergeTree` tables, use an explicit `IN PARTITION` clause to limit an update to specific partitions.

## Examples

```sql theme={null}
UPDATE hits SET Title = 'Updated Title' WHERE EventDate = today();

UPDATE wikistat SET hits = hits + 1, time = now() WHERE path = 'ClickHouse';
```

## Lightweight updates are immediately visible in queries

Lightweight `UPDATE` makes updated values immediately visible in `SELECT` queries by applying **patch parts**. Queries do not need to wait for a merge to read the updated values.
Patch parts are a special kind of data part that contains only the updated columns and rows. Creating them does not immediately modify the original data physically in storage.
The update process is similar to an `INSERT ... SELECT ...` query, and the `UPDATE` query waits until patch part creation is completed before returning.

Query visibility and physical materialization are separate:

* **Query visibility:** `SELECT` queries apply patches to read the updated values before those patches are materialized into the original data parts.
* **Physical materialization:** subsequent merges and mutations incorporate the updated values into the data parts.
* **Cleanup:** patch parts are automatically removed once all active parts have the patches materialized.

For the consistency of concurrent updates, see [Concurrent operations](#concurrent-operations).

## Lightweight updates requirements

Lightweight updates are supported for [`MergeTree`](/docs/reference/engines/table-engines/mergetree-family/mergetree), [`ReplacingMergeTree`](/docs/reference/engines/table-engines/mergetree-family/replacingmergetree), [`CollapsingMergeTree`](/docs/reference/engines/table-engines/mergetree-family/collapsingmergetree), [`VersionedCollapsingMergeTree`](/docs/reference/engines/table-engines/mergetree-family/versionedcollapsingmergetree) engines and their [`Replicated`](/docs/reference/engines/table-engines/mergetree-family/replication) and [`Shared`](/docs/products/cloud/features/infrastructure/shared-merge-tree) versions.

To use lightweight updates, materialization of `_block_number` and `_block_offset` columns must be enabled using table settings [`enable_block_number_column`](/docs/reference/settings/merge-tree-settings/enable-block#enable_block_number_column) and [`enable_block_offset_column`](/docs/reference/settings/merge-tree-settings/enable-block#enable_block_offset_column).

## Lightweight deletes

A [lightweight `DELETE`](/docs/reference/statements/delete) query can be run as a lightweight `UPDATE` instead of a `ALTER UPDATE` mutation. The implementation of lightweight `DELETE` is controlled by setting [`lightweight_delete_mode`](/docs/reference/settings/session-settings/lightweight#lightweight_delete_mode).

## Performance considerations

**Advantages of lightweight updates:**

* The latency of the update is comparable to the latency of the `INSERT ... SELECT ...` query
* Only updated columns and values are written, not entire columns in data parts
* No need to wait for currently running merges/mutations to complete, therefore the latency of an update is predictable
* Parallel execution of lightweight updates is possible

**Potential performance impacts:**

* Adds an overhead to `SELECT` queries that need to apply patches
* [Skipping indexes](/docs/reference/engines/table-engines/mergetree-family/mergetree.md#table_engine-mergetree-data_skipping-indexes) will not be used for columns in data parts that have patches to be applied. [Projections](/docs/reference/engines/table-engines/mergetree-family/mergetree.md#projections) will not be used if there are patch parts for table, including for data parts that don't have patches to be applied.
* Small updates which are too frequent may lead to a "too many parts" error. It is recommended to batch several updates into a single query, for example by putting ids for updates in a single `IN` clause in the `WHERE` clause
* Lightweight updates are designed to update small amounts of rows (up to about 10% of the table). If you need to update a larger amount, it is recommended to use the [`ALTER TABLE ... UPDATE`](/docs/reference/statements/alter/update) mutation

## Concurrent operations

Lightweight updates don't wait for currently running merges/mutations to complete unlike heavy mutations.
The consistency of concurrent lightweight updates is controlled by settings [`update_sequential_consistency`](/docs/reference/settings/session-settings/update#update_sequential_consistency) and [`update_parallel_mode`](/docs/reference/settings/session-settings/update#update_parallel_mode).

## Update permissions

`UPDATE` requires the `ALTER UPDATE` privilege. To enable `UPDATE` statements on a specific table for a given user, run:

```sql theme={null}
GRANT ALTER UPDATE ON db.table TO username;
```

## Details of the implementation

Patch parts are the same as the regular parts, but contain only updated columns and several system columns:

* `_part` - the name of the original part
* `_part_offset` - the row number in the original part
* `_block_number` - the block number of the row in the original part
* `_block_offset` - the block offset of the row in the original part
* `_data_version` - the data version of the updated data (block number allocated for the `UPDATE` query)

On average it gives about 40 bytes (uncompressed data) of overhead per updated row in the patch parts.
System columns help to find rows in the original part which should be updated.
System columns are related to the [virtual columns](/docs/reference/engines/table-engines/mergetree-family/mergetree.md#virtual-columns) in the original part, which are added for reading if patch parts should be applied.
Patch parts are sorted by `_part` and `_part_offset`.

Patch parts belong to different partitions than the original part.
The partition id of the patch part is `patch-<hash of column names in patch part>-<original_partition_id>`.
Therefore patch parts with different columns are stored in different partitions.
For example three updates `SET x = 1 WHERE <cond>`, `SET y = 1 WHERE <cond>` and `SET x = 1, y = 1 WHERE <cond>` will create three patch parts in three different partitions.

Patch parts can be merged among themselves to reduce the amount of applied patches on `SELECT` queries and reduce the overhead. Merging of patch parts uses the [replacing](/docs/reference/engines/table-engines/mergetree-family/replacingmergetree.md) merge algorithm with `_data_version` as a version column.
Therefore patch parts always store the latest version for each updated row in the part.

Lightweight updates don't wait for currently running merges and mutations to finish and always use a current snapshot of data parts to execute an update and produce a patch part.
Because of that there can be two cases of applying patch parts.

For example if we read part `A`, we need to apply patch part `X`:

* if `X` contains part `A` itself. It happens if `A` was not participating in merge when `UPDATE` was executed.
* if `X` contains part `B` and `C`, which are covered by part `A`. It happens if there was a merge (`B`, `C`) -> `A` running when `UPDATE` was executed.

For these two cases there are two ways to apply patch parts respectively:

* Using merge by sorted columns `_part`, `_part_offset`.
* Using join by `_block_number`, `_block_offset` columns.

The join mode is slower and requires more memory than the merge mode, but it is used less often.

## Related Content

* [`ALTER UPDATE`](/docs/reference/statements/alter/update) - Heavy `UPDATE` operations
* [Lightweight `DELETE`](/docs/reference/statements/delete) - Lightweight `DELETE` operations
* [`APPLY PATCHES`](/docs/reference/statements/alter/apply-patches) - Force physical materialization of patches to data parts (mutation operation)
