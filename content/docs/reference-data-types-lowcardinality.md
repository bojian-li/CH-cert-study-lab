> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for the LowCardinality optimization for string columns

# LowCardinality(T)

Changes the internal representation of other data types to be dictionary-encoded.

## Syntax

```sql theme={null}
LowCardinality(data_type)
```

**Parameters**

* `data_type` — [String](/docs/reference/data-types/string.md), [FixedString](/docs/reference/data-types/fixedstring.md), [Date](/docs/reference/data-types/date.md), [DateTime](/docs/reference/data-types/datetime.md), and numbers excepting [Decimal](/docs/reference/data-types/decimal.md). `LowCardinality` is not efficient for some data types, see the [allow\_suspicious\_low\_cardinality\_types](/docs/reference/settings/session-settings/allow-suspicious.md#allow_suspicious_low_cardinality_types) setting description.

## Description

`LowCardinality` is a superstructure that changes a data storage method and rules of data processing. ClickHouse applies [dictionary coding](https://en.wikipedia.org/wiki/Dictionary_coder) to `LowCardinality`-columns. Operating with dictionary encoded data significantly increases performance of [SELECT](/docs/reference/statements/select/index.md) queries for many applications.

The efficiency of using `LowCardinality` data type depends on data diversity. If a dictionary contains less than 10,000 distinct values, then ClickHouse mostly shows higher efficiency of data reading and storing. If a dictionary contains more than 100,000 distinct values, then ClickHouse can perform worse in comparison with using ordinary data types.

Consider using `LowCardinality` instead of [Enum](/docs/reference/data-types/enum.md) when working with strings. `LowCardinality` provides more flexibility in use and often reveals the same or higher efficiency.

## Example

Create a table with a `LowCardinality`-column:

```sql theme={null}
CREATE TABLE lc_t
(
    `id` UInt16,
    `strings` LowCardinality(String)
)
ENGINE = MergeTree()
ORDER BY id
```

## Related Settings and Functions

Settings:

* [low\_cardinality\_max\_dictionary\_size](/docs/reference/settings/session-settings/low-cardinality.md#low_cardinality_max_dictionary_size)
* [low\_cardinality\_use\_single\_dictionary\_for\_part](/docs/reference/settings/session-settings/low-cardinality.md#low_cardinality_use_single_dictionary_for_part)
* [low\_cardinality\_allow\_in\_native\_format](/docs/reference/settings/session-settings/low-cardinality.md#low_cardinality_allow_in_native_format)
* [allow\_suspicious\_low\_cardinality\_types](/docs/reference/settings/session-settings/allow-suspicious.md#allow_suspicious_low_cardinality_types)
* [output\_format\_arrow\_low\_cardinality\_as\_dictionary](/docs/reference/settings/formats/output-format.md#output_format_arrow_low_cardinality_as_dictionary)

Functions:

* [toLowCardinality](/docs/reference/functions/regular-functions/type-conversion-functions.md#toLowCardinality)

## Related content

* Blog: [Optimizing ClickHouse with Schemas and Codecs](https://clickhouse.com/blog/optimize-clickhouse-codecs-compression-schema)
* Blog: [Working with time series data in ClickHouse](https://clickhouse.com/blog/working-with-time-series-data-and-functions-ClickHouse)
* [String Optimization (video presentation in Russian)](https://youtu.be/rqf-ILRgBdY?list=PL0Z2YDlm0b3iwXCpEFiOOYmwXzVmjJfEt). [Slides in English](https://github.com/ClickHouse/clickhouse-presentations/raw/master/2018-meetup19/string_optimization.pdf)
