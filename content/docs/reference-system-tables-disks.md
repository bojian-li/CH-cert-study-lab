> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> System table containing information about disks defined in the server configuration

# system.disks

> [!NOTE]
>
> **Querying in ClickHouse Cloud**
>
> The data in this system table is held locally on each node in ClickHouse Cloud. Obtaining a complete view of all data, therefore, requires the `clusterAllReplicas` function. See [here](/docs/reference/system-tables/overview.md#system-tables-in-clickhouse-cloud) for further details.

## Description

Contains information about disks defined in the [server configuration](/docs/reference/engines/table-engines/mergetree-family/mergetree.md#table_engine-mergetree-multiple-volumes_configure).

## Columns

* `name` ([String](/docs/reference/data-types/string.md)) — Name of a disk in the server configuration.
* `path` ([String](/docs/reference/data-types/string.md)) — Path to the mount point in the file system.
* `free_space` ([UInt64](/docs/reference/data-types/int-uint.md)) — Free space on disk in bytes.
* `total_space` ([UInt64](/docs/reference/data-types/int-uint.md)) — Disk volume in bytes.
* `unreserved_space` ([UInt64](/docs/reference/data-types/int-uint.md)) — Free space which is not taken by reservations (free\_space minus the size of reservations taken by merges, inserts, and other disk write operations currently running).
* `keep_free_space` ([UInt64](/docs/reference/data-types/int-uint.md)) — Amount of disk space that should stay free on disk in bytes. Defined in the keep\_free\_space\_bytes parameter of disk configuration.
* `type` ([String](/docs/reference/data-types/string.md)) — The disk type which tells where this disk stores the data - RAM, local drive or remote storage.
* `object_storage_type` ([String](/docs/reference/data-types/string.md)) — Type of object storage if disk type is object\_storage
* `metadata_type` ([String](/docs/reference/data-types/string.md)) — Type of metadata storage if disk type is object\_storage
* `is_encrypted` ([UInt8](/docs/reference/data-types/int-uint.md)) — Flag which shows whether this disk encrypts the underlying data.
* `is_read_only` ([UInt8](/docs/reference/data-types/int-uint.md)) — Flag which indicates that you can only perform read operations with this disk.
* `is_write_once` ([UInt8](/docs/reference/data-types/int-uint.md)) — Flag which indicates if disk is write-once. Which means that it does support BACKUP to this disk, but does not support INSERT into MergeTree table on this disk.
* `is_remote` ([UInt8](/docs/reference/data-types/int-uint.md)) — Flag which indicated what operations with this disk involve network interaction.
* `is_broken` ([UInt8](/docs/reference/data-types/int-uint.md)) — Flag which indicates if disk is broken. Broken disks will have 0 space and cannot be used.
* `cache_path` ([String](/docs/reference/data-types/string.md)) — The path to the cache directory on local drive in case when the disk supports caching.

## Example

```sql theme={null}
SELECT * FROM system.disks;
```

```response theme={null}
┌─name────┬─path─────────────────┬───free_space─┬──total_space─┬─keep_free_space─┐
│ default │ /var/lib/clickhouse/ │ 276392587264 │ 490652508160 │               0 │
└─────────┴──────────────────────┴──────────────┴──────────────┴─────────────────┘

1 rows in set. Elapsed: 0.001 sec.
```
