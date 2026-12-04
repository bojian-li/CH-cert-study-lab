> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Dictionary layout types for storing dictionaries in memory

# Dictionary layouts

## Dictionary layout types

There are a variety of ways to store dictionaries in memory, each with CPU and RAM-usage trade-offs.

| Layout | Description |
| - | - |
| [flat](/docs/reference/statements/create/dictionary/layouts/flat.md) | Stores data in flat arrays indexed by key. Fastest layout, but keys must be `UInt64` and bounded by `max_array_size`. |
| [hashed](/docs/reference/statements/create/dictionary/layouts/hashed.md) | Stores data in a hash table. No key size limit, supports any number of elements. |
| [sparse\_hashed](/docs/reference/statements/create/dictionary/layouts/hashed.md#sparse_hashed) | Like `hashed`, but trades CPU for lower memory usage. |
| [complex\_key\_hashed](/docs/reference/statements/create/dictionary/layouts/hashed.md#complex_key_hashed) | Like `hashed`, for composite keys. |
| [complex\_key\_sparse\_hashed](/docs/reference/statements/create/dictionary/layouts/hashed.md#complex_key_sparse_hashed) | Like `sparse_hashed`, for composite keys. |
| [hashed\_array](/docs/reference/statements/create/dictionary/layouts/hashed-array.md) | Attributes stored in arrays with a hash table mapping keys to array indices. Memory-efficient for many attributes. |
| [complex\_key\_hashed\_array](/docs/reference/statements/create/dictionary/layouts/hashed-array.md#complex_key_hashed_array) | Like `hashed_array`, for composite keys. |
| [range\_hashed](/docs/reference/statements/create/dictionary/layouts/range-hashed.md) | Hash table with ordered ranges. Supports lookups by key + date/time range. |
| [complex\_key\_range\_hashed](/docs/reference/statements/create/dictionary/layouts/range-hashed.md#complex_key_range_hashed) | Like `range_hashed`, for composite keys. |
| [cache](/docs/reference/statements/create/dictionary/layouts/cache.md) | Fixed-size in-memory cache. Only frequently accessed keys are stored. |
| [complex\_key\_cache](/docs/reference/statements/create/dictionary/layouts/hashed.md#complex_key_hashed) | Like `cache`, for composite keys. |
| [ssd\_cache](/docs/reference/statements/create/dictionary/layouts/ssd-cache.md) | Like `cache`, but stores data on SSD with an in-memory index. |
| [complex\_key\_ssd\_cache](/docs/reference/statements/create/dictionary/layouts/ssd-cache.md#complex_key_ssd_cache) | Like `ssd_cache`, for composite keys. |
| [direct](/docs/reference/statements/create/dictionary/layouts/direct.md) | No in-memory storage — queries the source directly for each request. |
| [complex\_key\_direct](/docs/reference/statements/create/dictionary/layouts/direct.md#complex_key_direct) | Like `direct`, for composite keys. |
| [ip\_trie](/docs/reference/statements/create/dictionary/layouts/ip-trie.md) | Trie structure for fast IP prefix lookups (CIDR-based). |
| [hierarchical](/docs/reference/statements/create/dictionary/layouts/hierarchical.md) | Support for hierarchies with a numeric key describing parent-child relationships. |
| [polygon](/docs/reference/statements/create/dictionary/layouts/polygon.md) | Efficient point-in-polygon lookups (reverse geocoding). |
| [regexp\_tree](/docs/reference/statements/create/dictionary/layouts/regexp-tree.md) | Matches keys against a tree of regular expressions. |

> [!TIP]
>
> **Recommended layouts**
>
> [flat](/docs/reference/statements/create/dictionary/layouts/flat.md), [hashed](/docs/reference/statements/create/dictionary/layouts/hashed.md), and [complex\_key\_hashed](/docs/reference/statements/create/dictionary/layouts/hashed.md#complex_key_hashed) provide the best query performance.
> Caching layouts are not recommended due to potentially poor performance and difficulty tuning parameters — see [cache](/docs/reference/statements/create/dictionary/layouts/cache.md) for details.

> [!NOTE]
>
> Cache-based layouts are unsuitable for reliable insert-time enrichment because their warmed entries are local to each server and are lost when a server restarts or is replaced. ClickHouse Cloud autoscaling and managed node replacement make this condition more likely. Use a fully loaded layout instead; see [Cache dictionaries in ingestion paths](/docs/concepts/features/dictionaries/best-practices.md#cache-dictionaries-in-ingestion-path).

## Specify dictionary layout

> [!TIP]
>
> If you are using a dictionary with ClickHouse Cloud please use the DDL query option to create your dictionaries, and create your dictionary as user `default`.
> Also, verify the list of supported dictionary sources in the [Cloud Compatibility guide](/docs/products/cloud/guides/cloud-compatibility.md).

You can configure a dictionary layout with the `LAYOUT` clause (for DDL) or the `layout` setting for configuration file definitions.

**DDL**

```sql theme={null}
CREATE DICTIONARY (...)
...
LAYOUT(LAYOUT_TYPE(param value)) -- layout settings
...
```

**Configuration file**

```xml theme={null}
<clickhouse>
    <dictionary>
        ...
        <layout>
            <layout_type>
                <!-- layout settings -->
            </layout_type>
        </layout>
        ...
    </dictionary>
</clickhouse>
```

See also [CREATE DICTIONARY](/docs/reference/statements/create/dictionary.md) for the full DDL syntax.

Dictionaries without word `complex-key*` in a layout have a key with [UInt64](/docs/reference/data-types/int-uint.md) type, `complex-key*` dictionaries have a composite key (complex, with arbitrary types).

**Numeric key example** (column key\_column has [UInt64](/docs/reference/data-types/int-uint.md) type):

**DDL**

```sql theme={null}
CREATE DICTIONARY dict_name (
    key_column UInt64,
    ...
)
PRIMARY KEY key_column
```

**Configuration file**

```xml theme={null}
<structure>
    <id>
        <name>key_column</name>
    </id>
    ...
</structure>
```

**Composite key example** (key has one element with [String](/docs/reference/data-types/string.md) type):

**DDL**

```sql theme={null}
CREATE DICTIONARY dict_name (
    country_code String,
    ...
)
PRIMARY KEY country_code
```

**Configuration file**

```xml theme={null}
<structure>
    <key>
        <attribute>
            <name>country_code</name>
            <type>String</type>
        </attribute>
    </key>
    ...
</structure>
```

## Improve dictionary performance

There are several ways to improve dictionary performance:

* Call the function for working with the dictionary after `GROUP BY`.
* Mark attributes to extract as injective.
  An attribute is called injective if different keys correspond to different attribute values.
  So when `GROUP BY` uses a function that fetches an attribute value by the key, this function is automatically taken out of `GROUP BY`.

ClickHouse generates an exception for errors with dictionaries.
Examples of errors can be:

* The dictionary being accessed could not be loaded.
* Error querying a `cached` dictionary.

You can view the list of dictionaries and their statuses in the [system.dictionaries](/docs/reference/system-tables/dictionaries.md) table.
