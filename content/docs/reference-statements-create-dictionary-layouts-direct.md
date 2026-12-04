> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# direct dictionary layout

> A dictionary layout that queries the source directly without caching.

## direct

The dictionary is not stored in memory and directly goes to the source during the processing of a request.

The dictionary key has the [UInt64](/docs/reference/data-types/int-uint.md) type.

Only a lookup is selective. `dictGet` and the other dictionary functions query the source for the requested keys, but reading the dictionary **as a table** is not a keyed fetch: `SELECT ... FROM <dictionary> WHERE key IN (...)` reads the whole source and filters the result afterwards, because the key filter is not pushed down into the dictionary. Use the dictionary functions when you want the source to be queried for particular keys.

All types of [sources](/docs/reference/statements/create/dictionary/sources/overview.md#dictionary-sources), except local files, are supported.

Configuration example:

**DDL**

```sql theme={null}
LAYOUT(DIRECT())
```

**Configuration file**

```xml theme={null}
<layout>
  <direct />
</layout>
```

## complex\_key\_direct

This type of storage is for use with composite [keys](/docs/reference/statements/create/dictionary/attributes.md#composite-key). Similar to `direct`.
