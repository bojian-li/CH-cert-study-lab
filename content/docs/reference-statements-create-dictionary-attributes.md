> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Dictionary key and attribute configuration

# Dictionary attributes

> [!TIP]
>
> If you are using a dictionary with ClickHouse Cloud please use the DDL query option to create your dictionaries, and create your dictionary as user `default`.
> Also, verify the list of supported dictionary sources in the [Cloud Compatibility guide](/docs/products/cloud/guides/cloud-compatibility.md).

The `structure` clause describes the dictionary key and fields available for queries.

XML description:

```xml theme={null}
<dictionary>
    <structure>
        <id>
            <name>Id</name>
        </id>

        <attribute>
            <!-- Attribute parameters -->
        </attribute>

        ...

    </structure>
</dictionary>
```

Attributes are described in the elements:

* `<id>` — Key column
* `<attribute>` — Data column: there can be a multiple number of attributes.

DDL query:

```sql theme={null}
CREATE DICTIONARY dict_name (
    Id UInt64,
    -- attributes
)
PRIMARY KEY Id
...
```

Attributes are described in the query body:

* `PRIMARY KEY` — Key column
* `AttrName AttrType` — Data column. There can be a multiple number of attributes.

## Key

ClickHouse supports the following types of keys:

* Numeric key. `UInt64`. Defined in the `<id>` tag or using `PRIMARY KEY` keyword.
* Composite key. Set of values of different types. Defined in the tag `<key>` or `PRIMARY KEY` keyword.

An xml structure can contain either `<id>` or `<key>`. DDL-query must contain single `PRIMARY KEY`.

> [!NOTE]
>
> You must not describe key as an attribute.

### Numeric Key

Type: `UInt64`.

Configuration example:

```xml theme={null}
<id>
    <name>Id</name>
</id>
```

Configuration fields:

* `name` – The name of the column with keys.

For DDL-query:

```sql theme={null}
CREATE DICTIONARY (
    Id UInt64,
    ...
)
PRIMARY KEY Id
...
```

* `PRIMARY KEY` – The name of the column with keys.

### Composite Key

The key can be a `tuple` from any types of fields. The [layout](/docs/reference/statements/create/dictionary/layouts/overview.md) in this case must be `complex_key_hashed` or `complex_key_cache`.

> [!TIP]
>
> A composite key can consist of a single element. This makes it possible to use a string as the key, for instance.

The key structure is set in the element `<key>`. Key fields are specified in the same format as the dictionary [attributes](#attributes). Example:

```xml theme={null}
<structure>
    <key>
        <attribute>
            <name>field1</name>
            <type>String</type>
        </attribute>
        <attribute>
            <name>field2</name>
            <type>UInt32</type>
        </attribute>
        ...
    </key>
...
</structure>
```

or

```sql theme={null}
CREATE DICTIONARY (
    field1 String,
    field2 UInt32
    ...
)
PRIMARY KEY field1, field2
...
```

For a query to the `dictGet*` function, a tuple is passed as the key. Example: `dictGetString('dict_name', 'attr_name', tuple('string for field1', num_for_field2))`.

When the composite key consists of a single attribute, the key value can be passed directly, without wrapping it in `tuple`. For example, both `dictGetString('dict_name', 'attr_name', 'key')` and `dictGetString('dict_name', 'attr_name', tuple('key'))` are valid.

## Attributes

Configuration example:

```xml theme={null}
<structure>
    ...
    <attribute>
        <name>Name</name>
        <type>ClickHouseDataType</type>
        <null_value></null_value>
        <expression>rand64()</expression>
        <hierarchical>true</hierarchical>
        <injective>true</injective>
        <is_object_id>true</is_object_id>
    </attribute>
</structure>
```

or

```sql theme={null}
CREATE DICTIONARY somename (
    Name ClickHouseDataType DEFAULT '' EXPRESSION rand64() HIERARCHICAL INJECTIVE IS_OBJECT_ID
)
```

Configuration fields:

| Tag | Description | Required |
| - | - | - |
| `name` | Column name. | Yes |
| `type` | ClickHouse data type: [UInt8](/docs/reference/data-types/int-uint.md), [UInt16](/docs/reference/data-types/int-uint.md), [UInt32](/docs/reference/data-types/int-uint.md), [UInt64](/docs/reference/data-types/int-uint.md), [Int8](/docs/reference/data-types/int-uint.md), [Int16](/docs/reference/data-types/int-uint.md), [Int32](/docs/reference/data-types/int-uint.md), [Int64](/docs/reference/data-types/int-uint.md), [Float32](/docs/reference/data-types/float.md), [Float64](/docs/reference/data-types/float.md), [UUID](/docs/reference/data-types/uuid.md), [Decimal32](/docs/reference/data-types/decimal.md), [Decimal64](/docs/reference/data-types/decimal.md), [Decimal128](/docs/reference/data-types/decimal.md), [Decimal256](/docs/reference/data-types/decimal.md),[Date](/docs/reference/data-types/date.md), [Date32](/docs/reference/data-types/date32.md), [DateTime](/docs/reference/data-types/datetime.md), [DateTime64](/docs/reference/data-types/datetime64.md), [String](/docs/reference/data-types/string.md), [Array](/docs/reference/data-types/array.md). ClickHouse tries to cast value from dictionary to the specified data type. For example, for MySQL, the field might be `TEXT`, `VARCHAR`, or `BLOB` in the MySQL source table, but it can be uploaded as `String` in ClickHouse. [Nullable](/docs/reference/data-types/nullable.md) is currently supported for [Flat](/docs/reference/statements/create/dictionary/layouts/flat.md), [Hashed](/docs/reference/statements/create/dictionary/layouts/hashed.md), [ComplexKeyHashed](/docs/reference/statements/create/dictionary/layouts/hashed.md#complex_key_hashed), [Direct](/docs/reference/statements/create/dictionary/layouts/direct.md), [ComplexKeyDirect](/docs/reference/statements/create/dictionary/layouts/direct.md#complex_key_direct), [RangeHashed](/docs/reference/statements/create/dictionary/layouts/range-hashed.md), Polygon, [Cache](/docs/reference/statements/create/dictionary/layouts/cache.md), [ComplexKeyCache](/docs/reference/statements/create/dictionary/layouts/cache.md), [SSDCache](/docs/reference/statements/create/dictionary/layouts/ssd-cache.md), [SSDComplexKeyCache](/docs/reference/statements/create/dictionary/layouts/ssd-cache.md#complex_key_ssd_cache) dictionaries. In [IPTrie](/docs/reference/statements/create/dictionary/layouts/ip-trie.md) dictionaries `Nullable` types are not supported. | Yes |
| `null_value` | Default value for a non-existing element. In the example, it is an empty string. [NULL](/docs/reference/syntax.md#null) value can be used only for the `Nullable` types (see the previous line with types description). | Yes |
| `expression` | [Expression](/docs/reference/syntax.md#expressions) that ClickHouse executes on the value. The expression can be a column name in the remote SQL database. Thus, you can use it to create an alias for the remote column. Default value: no expression. | No |
|  `hierarchical` | If `true`, the attribute contains the value of a parent key for the current key. See [Hierarchical Dictionaries](/docs/reference/statements/create/dictionary/layouts/hierarchical.md). Default value: `false`. | No |
| `injective` | Flag that shows whether the `id -> attribute` image is [injective](https://en.wikipedia.org/wiki/Injective_function). If `true`, ClickHouse can automatically place after the `GROUP BY` clause the requests to dictionaries with injection. Usually it significantly reduces the amount of such requests. Default value: `false`. | No |
| `is_object_id` | Flag that shows whether the query is executed for a MongoDB document by `ObjectID`. Default value: `false`. | |
