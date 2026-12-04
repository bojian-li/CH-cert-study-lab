> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for creating and configuring dictionaries

# CREATE DICTIONARY

A dictionary is a mapping (`key -> attributes`) that is convenient for various types of reference lists.
ClickHouse supports special functions for working with dictionaries that can be used in queries. It is easier and more efficient to use dictionaries with functions than a `JOIN` with reference tables.

Dictionaries can be created in two ways:

* [With a DDL query](#creating-a-dictionary-with-a-ddl-query) (recommended)
* [With a configuration file](#creating-a-dictionary-with-a-configuration-file)

## Creating a dictionary with a DDL query

Supported in ClickHouse Cloud

Dictionaries can be created with DDL queries.
This is the recommended method because with DDL created dictionaries:

* No additional records are added to server configuration files.
* Dictionaries can be used like first-class entities such as tables or views.
* Data can be read directly, using familiar `SELECT` syntax rather than dictionary table functions. Note that when accessing a dictionary directly via a `SELECT` statement, cached dictionary will return only cached data, while for a non-cached dictionary it will return all the data that it stores.
* Dictionaries can be easily renamed.

### Syntax

```sql theme={null}
CREATE [OR REPLACE] DICTIONARY [IF NOT EXISTS] [db.]dictionary_name [ON CLUSTER cluster]
(
    key1  type1  [DEFAULT | EXPRESSION expr1] [IS_OBJECT_ID],
    key2  type2  [DEFAULT | EXPRESSION expr2],
    attr1 type2  [DEFAULT | EXPRESSION expr3] [HIERARCHICAL|INJECTIVE],
    attr2 type2  [DEFAULT | EXPRESSION expr4] [HIERARCHICAL|INJECTIVE]
)
PRIMARY KEY key1, key2
SOURCE(SOURCE_NAME([param1 value1 ... paramN valueN]))
LAYOUT(LAYOUT_NAME([param_name param_value]))
LIFETIME({MIN min_val MAX max_val | max_val})
SETTINGS(setting_name = setting_value, setting_name = setting_value, ...)
COMMENT 'Comment'
```

| Clause | Description |
| - | - |
| [Attributes](/docs/reference/statements/create/dictionary/attributes.md) | Dictionary attributes are specified similarly to table columns. The only required property is the type, all others may have default values. |
| PRIMARY KEY | Defines the key column(s) for dictionary lookups. Depending on the layout, one or more attributes can be specified as keys. |
| [`SOURCE`](/docs/reference/statements/create/dictionary/sources/overview) | Defines the data source for the dictionary (e.g. ClickHouse table, HTTP, PostgreSQL). |
| [`LAYOUT`](/docs/reference/statements/create/dictionary/layouts/overview) | Controls how the dictionary is stored in memory (e.g. `FLAT`, `HASHED`, `CACHE`). |
| [`LIFETIME`](/docs/reference/statements/create/dictionary/lifetime) | Sets the refresh interval for the dictionary. |
| [`ON CLUSTER`](/docs/reference/statements/distributed-ddl) | Creates the dictionary on a cluster. Optional. |
| `SETTINGS` | Additional dictionary settings. Optional. |
| `COMMENT` | Adds a text comment to the dictionary. Optional. |

## Creating a dictionary with a configuration file

[Not supported in ClickHouse Cloud](https://clickhouse.com/docs/products/cloud/guides/cloud-compatibility.md#list-of-unsupported-features)

> [!NOTE]
>
> Creating a dictionary with a configuration file is not applicable to ClickHouse Cloud. Please use DDL (see above), and create your dictionary as the `default` user.

The dictionary configuration file has the following format:

```xml theme={null}
<clickhouse>
    <comment>An optional element with any content. Ignored by the ClickHouse server.</comment>

    <!--Optional element. File name with substitutions-->
    <include_from>/etc/clickhouse-server/substitutions.xml</include_from>

    <dictionary>
        <!-- Dictionary configuration. -->
        <!-- There can be any number of dictionary sections in a configuration file. -->
    </dictionary>

</clickhouse>
```

You can configure any number of dictionaries in the same file.

## Related content

* [Layouts](/docs/reference/statements/create/dictionary/layouts/overview.md) — How dictionaries are stored in memory
* [Sources](/docs/reference/statements/create/dictionary/sources/overview.md) — Connecting to data sources
* [Lifetime](/docs/reference/statements/create/dictionary/lifetime.md) — Automatic refresh configuration
* [Attributes](/docs/reference/statements/create/dictionary/attributes.md) — Key and attribute configuration
* [Embedded Dictionaries](/docs/reference/statements/create/dictionary/embedded.md) — Built-in geobase dictionaries
* [system.dictionaries](/docs/reference/system-tables/dictionaries.md) — System table with dictionary information
