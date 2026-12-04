> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# hashed_array dictionary layout types

> Store a dictionary in memory using a hash table with attribute arrays.

## hashed\_array

The dictionary is completely stored in memory. Each attribute is stored in an array. The key attribute is stored in the form of a hashed table where value is an index in the attributes array. The dictionary can contain any number of elements with any identifiers. In practice, the number of keys can reach tens of millions of items.

The dictionary key has the [UInt64](/docs/reference/data-types/int-uint.md) type.

All types of sources are supported. When updating, data (from a file or from a table) is read in its entirety.

Configuration example:

**DDL**

```sql theme={null}
LAYOUT(HASHED_ARRAY([SHARDS 1]))
```

**Configuration file**

```xml theme={null}
<layout>
  <hashed_array>
  </hashed_array>
</layout>
```

## complex\_key\_hashed\_array

This type of storage is for use with composite [keys](/docs/reference/statements/create/dictionary/attributes.md#composite-key). Similar to [hashed\_array](#hashed_array).

Configuration example:

**DDL**

```sql theme={null}
LAYOUT(COMPLEX_KEY_HASHED_ARRAY([SHARDS 1]))
```

**Configuration file**

```xml theme={null}
<layout>
  <complex_key_hashed_array />
</layout>
```
