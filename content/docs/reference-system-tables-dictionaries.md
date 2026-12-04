> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> System table containing information about dictionaries

# system.dictionaries

> [!NOTE]
>
> **Querying in ClickHouse Cloud**
>
> The data in this system table is held locally on each node in ClickHouse Cloud. Obtaining a complete view of all data, therefore, requires the `clusterAllReplicas` function. See [here](/docs/reference/system-tables/overview.md#system-tables-in-clickhouse-cloud) for further details.

## Description

Contains information about [dictionaries](/docs/reference/statements/create/dictionary.md).

## Columns

* `database` ([String](/docs/reference/data-types/string.md)) — Name of the database containing the dictionary created by DDL query. Empty string for other dictionaries.
* `name` ([String](/docs/reference/data-types/string.md)) — Dictionary name.
* `uuid` ([UUID](/docs/reference/data-types/uuid.md)) — Dictionary UUID.
* `status` ([Enum8('NOT\_LOADED' = 0, 'LOADED' = 1, 'FAILED' = 2, 'LOADING' = 3, 'FAILED\_AND\_RELOADING' = 4, 'LOADED\_AND\_RELOADING' = 5, 'NOT\_EXIST' = 6)](/docs/reference/data-types/enum.md)) — Dictionary status. Possible values: NOT\_LOADED — Dictionary not currently loaded in memory, LOADED — Dictionary loaded successfully, FAILED — Unable to load the dictionary as a result of an error, LOADING — Dictionary is loading now, LOADED\_AND\_RELOADING — Dictionary is loaded successfully, and is being reloaded right now (frequent reasons: SYSTEM RELOAD DICTIONARY query, timeout, dictionary config has changed), FAILED\_AND\_RELOADING — Could not load the dictionary as a result of an error and is loading now.
* `is_lazy` ([Bool](/docs/reference/data-types/boolean.md)) — Whether the dictionary is loaded on first use rather than eagerly. Reflects the `dictionary_lazy_load` setting of the dictionary, or the `dictionaries_lazy_load` server setting if it is `auto`. A lazy dictionary stays in the NOT\_LOADED status until it is used for the first time.
* `origin` ([String](/docs/reference/data-types/string.md)) — Path to the configuration file that describes the dictionary.
* `type` ([String](/docs/reference/data-types/string.md)) — Type of a dictionary allocation. Storing Dictionaries in Memory.
* `key.names` ([Array(String)](/docs/reference/data-types/array.md)) — Array of key names provided by the dictionary.
* `key.types` ([Array(String)](/docs/reference/data-types/array.md)) — Corresponding array of key types provided by the dictionary.
* `attribute.names` ([Array(String)](/docs/reference/data-types/array.md)) — Array of attribute names provided by the dictionary.
* `attribute.types` ([Array(String)](/docs/reference/data-types/array.md)) — Corresponding array of attribute types provided by the dictionary.
* `bytes_allocated` ([UInt64](/docs/reference/data-types/int-uint.md)) — Amount of RAM allocated for the dictionary.
* `hierarchical_index_bytes_allocated` ([UInt64](/docs/reference/data-types/int-uint.md)) — Amount of RAM allocated for hierarchical index.
* `query_count` ([UInt64](/docs/reference/data-types/int-uint.md)) — Number of queries since the dictionary was loaded or since the last successful reboot.
* `hit_rate` ([Float64](/docs/reference/data-types/float.md)) — For cache dictionaries, the percentage of uses for which the value was in the cache.
* `found_rate` ([Float64](/docs/reference/data-types/float.md)) — The percentage of uses for which the value was found.
* `element_count` ([UInt64](/docs/reference/data-types/int-uint.md)) — Number of items stored in the dictionary.
* `load_factor` ([Float64](/docs/reference/data-types/float.md)) — Percentage filled in the dictionary (for a hashed dictionary, the percentage filled in the hash table).
* `source` ([String](/docs/reference/data-types/string.md)) — Text describing the data source for the dictionary.
* `lifetime_min` ([UInt64](/docs/reference/data-types/int-uint.md)) — Minimum lifetime of the dictionary in memory, after which ClickHouse tries to reload the dictionary (if invalidate\_query is set, then only if it has changed). Set in seconds.
* `lifetime_max` ([UInt64](/docs/reference/data-types/int-uint.md)) — Maximum lifetime of the dictionary in memory, after which ClickHouse tries to reload the dictionary (if invalidate\_query is set, then only if it has changed). Set in seconds.
* `loading_start_time` ([DateTime](/docs/reference/data-types/datetime.md)) — Start time for loading the dictionary.
* `last_successful_update_time` ([DateTime](/docs/reference/data-types/datetime.md)) — End time for loading or updating the dictionary. Helps to monitor some troubles with dictionary sources and investigate the causes.
* `error_count` ([UInt64](/docs/reference/data-types/int-uint.md)) — Number of errors since last successful loading. Helps to monitor some troubles with dictionary sources and investigate the causes.
* `loading_duration` ([Float32](/docs/reference/data-types/float.md)) — Duration of a dictionary loading.
* `last_exception` ([String](/docs/reference/data-types/string.md)) — Text of the error that occurs when creating or reloading the dictionary if the dictionary couldn't be created.
* `comment` ([String](/docs/reference/data-types/string.md)) — Text of the comment to dictionary.

## Example

Configure the dictionary:

```sql theme={null}
CREATE DICTIONARY dictionary_with_comment
(
    id UInt64,
    value String
)
PRIMARY KEY id
SOURCE(CLICKHOUSE(HOST 'localhost' PORT tcpPort() TABLE 'source_table'))
LAYOUT(FLAT())
LIFETIME(MIN 0 MAX 1000)
COMMENT 'The temporary dictionary';
```

Make sure that the dictionary is loaded.

```sql theme={null}
SELECT * FROM system.dictionaries LIMIT 1 FORMAT Vertical;
```

```text theme={null}
Row 1:
──────
database:                    default
name:                        dictionary_with_comment
uuid:                        4654d460-0d03-433a-8654-d4600d03d33a
status:                      NOT_LOADED
origin:                      4654d460-0d03-433a-8654-d4600d03d33a
type:
key.names:                   ['id']
key.types:                   ['UInt64']
attribute.names:             ['value']
attribute.types:             ['String']
bytes_allocated:             0
query_count:                 0
hit_rate:                    0
found_rate:                  0
element_count:               0
load_factor:                 0
source:
lifetime_min:                0
lifetime_max:                0
loading_start_time:          1970-01-01 00:00:00
last_successful_update_time: 1970-01-01 00:00:00
loading_duration:            0
last_exception:
comment:                     The temporary dictionary
```
