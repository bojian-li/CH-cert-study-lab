> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for tuple map functions

# Map functions

## extractKeyValuePairs

Introduced in: v23.4.0

Extracts key-value pairs from any string. The string does not need to be 100% structured in a key value pair format;

It can contain noise (e.g. log files). The key-value pair format to be interpreted should be specified via function arguments.

A key-value pair consists of a key followed by a `key_value_delimiter` and a value. Quoted keys and values are also supported. Key value pairs must be separated by pair delimiters.

**Syntax**

```sql theme={null}
extractKeyValuePairs(data, [key_value_delimiter], [pair_delimiter], [quoting_character], [unexpected_quoting_character_strategy])
```

**Arguments**

* `data` - String to extract key-value pairs from. [String](/docs/reference/data-types/string.md) or [FixedString](/docs/reference/data-types/fixedstring.md).
* `key_value_delimiter` - Character to be used as delimiter between the key and the value. Defaults to `:`. [String](/docs/reference/data-types/string.md) or [FixedString](/docs/reference/data-types/fixedstring.md).
* `pair_delimiters` - Set of character to be used as delimiters between pairs. Defaults to `\space`, `,` and `;`. [String](/docs/reference/data-types/string.md) or [FixedString](/docs/reference/data-types/fixedstring.md).
* `quoting_character` - Character to be used as quoting character. Defaults to `"`. [String](/docs/reference/data-types/string.md) or [FixedString](/docs/reference/data-types/fixedstring.md).
* `unexpected_quoting_character_strategy` - Strategy to handle quoting characters in unexpected places during `read_key` and `read_value` phase. Possible values: `invalid`, `accept` and `promote`. Invalid will discard key/value and transition back to `WAITING_KEY` state. Accept will treat it as a normal character. Promote will transition to `READ_QUOTED_{KEY/VALUE}` state and start from next character. The default value is `PROMOTE`

**Returned values**

* The extracted key-value pairs in a Map(String, String).

**Examples**

Query:

**Simple case**

```sql theme={null}
SELECT extractKeyValuePairs('name:neymar, age:34 team:santos,nationality:brazil') AS kv;

┌─kv──────────────────────────────────────────────────────────────────────┐
│ {'name':'neymar','age':'34','team':'santos','nationality':'brazil'}        │
└─────────────────────────────────────────────────────────────────────────┘
```

**Single quote as quoting character**

```sql theme={null}
SELECT extractKeyValuePairs('name:\'neymar\';\'age\':34;team:santos;nationality:brazil,last_key:last_value', ':', ';,', '\'') AS kv;

┌─kv───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ {'name':'neymar','age':'34','team':'santos','nationality':'brazil','last_key':'last_value'}                                 │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

unexpected\_quoting\_character\_strategy examples:

unexpected\_quoting\_character\_strategy=invalid

```sql theme={null}
SELECT extractKeyValuePairs('name"abc:5', ':', ' ,;', '\"', 'INVALID') AS kv;
```

```text theme={null}
┌─kv────────────────┐
│ {'abc':'5'}       │
└───────────────────┘
```

```sql theme={null}
SELECT extractKeyValuePairs('name"abc":5', ':', ' ,;', '\"', 'INVALID') AS kv;
```

```text theme={null}
┌─kv──┐
│ {}  │
└─────┘
```

unexpected\_quoting\_character\_strategy=accept

```sql theme={null}
SELECT extractKeyValuePairs('name"abc:5', ':', ' ,;', '\"', 'ACCEPT') AS kv;
```

```text theme={null}
┌─kv────────────────┐
│ {'name"abc':'5'}  │
└───────────────────┘
```

```sql theme={null}
SELECT extractKeyValuePairs('name"abc":5', ':', ' ,;', '\"', 'ACCEPT') AS kv;
```

```text theme={null}
┌─kv─────────────────┐
│ {'name"abc"':'5'}  │
└────────────────────┘
```

unexpected\_quoting\_character\_strategy=promote

```sql theme={null}
SELECT extractKeyValuePairs('name"abc:5', ':', ' ,;', '\"', 'PROMOTE') AS kv;
```

```text theme={null}
┌─kv──┐
│ {}  │
└─────┘
```

```sql theme={null}
SELECT extractKeyValuePairs('name"abc":5', ':', ' ,;', '\"', 'PROMOTE') AS kv;
```

```text theme={null}
┌─kv───────────┐
│ {'abc':'5'}  │
└──────────────┘
```

**Escape sequences without escape sequences support**

```sql theme={null}
SELECT extractKeyValuePairs('age:a\\x0A\\n\\0') AS kv;

┌─kv─────────────────────┐
│ {'age':'a\\x0A\\n\\0'} │
└────────────────────────┘
```

**Syntax**

```sql theme={null}
extractKeyValuePairs(data, [key_value_delimiter], [pair_delimiter], [quoting_character], [unexpected_quoting_character_strategy])
```

**Aliases**: `str_to_map`, `mapFromString`

**Arguments**

* None.

**Returned value**

**Examples**

## extractKeyValuePairsWithEscaping

Introduced in: v23.4.0

Same as `extractKeyValuePairs` but with escaping support.

Escape sequences supported: `\x`, `\N`, `\a`, `\b`, `\e`, `\f`, `\n`, `\r`, `\t`, `\v` and `\0`.
Non standard escape sequences are returned as it is (including the backslash) unless they are one of the following:
`\\`, `'`, `"`, `backtick`, `/`, `=` or ASCII control characters (`c <= 31`).

This function will satisfy the use case where pre-escaping and post-escaping are not suitable. For instance, consider the following
input string: `a: "aaaa\"bbb"`. The expected output is: `a: aaaa\"bbbb`.

* Pre-escaping: Pre-escaping it will output: `a: "aaaa"bbb"` and `extractKeyValuePairs` will then output: `a: aaaa`
* Post-escaping: `extractKeyValuePairs` will output `a: aaaa\` and post-escaping will keep it as it is.

Leading escape sequences will be skipped in keys and will be considered invalid for values.

**Escape sequences with escape sequence support turned on**

```sql theme={null}
SELECT extractKeyValuePairsWithEscaping('age:a\\x0A\\n\\0') AS kv;

┌─kv────────────────┐
│ {'age':'a\n\n\0'} │
└───────────────────┘
```

**Syntax**

```sql theme={null}
extractKeyValuePairsWithEscaping(data, [key_value_delimiter], [pair_delimiter], [quoting_character], [unexpected_quoting_character_strategy])
```

**Arguments**

* None.

**Returned value**

**Examples**

## map

Introduced in: v21.1.0

Creates a value of type `Map(key, value)` from key-value pairs.

**Syntax**

```sql theme={null}
map(key1, value1[, key2, value2, ...])
```

**Arguments**

* `key_n` — The keys of the map entries. [`Any`](/docs/reference/data-types/index)
* `value_n` — The values of the map entries. [`Any`](/docs/reference/data-types/index)

**Returned value**

Returns a map containing key:value pairs. [`Map(Any, Any)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT map('key1', number, 'key2', number * 2) FROM numbers(3)
```

```response title=Response theme={null}
{'key1':0,'key2':0}
{'key1':1,'key2':2}
{'key1':2,'key2':4}
```

## mapAdd

Introduced in: v20.7.0

Collect all the keys and sum corresponding values.

**Syntax**

```sql theme={null}
mapAdd(arg1[, arg2, ...])
```

**Arguments**

* `arg1[, arg2, ...]` — Maps or tuples of two arrays in which items in the first array represent keys, and the second array contains values for each key. [`Map(K, V)`](/docs/reference/data-types/map) or [`Tuple(Array(T), Array(T))`](/docs/reference/data-types/tuple)

**Returned value**

Returns a map or returns a tuple, where the first array contains the sorted keys and the second array contains values. [`Map(K, V)`](/docs/reference/data-types/map) or [`Tuple(Array(T), Array(T))`](/docs/reference/data-types/tuple)

**Examples**

**With Map type**

```sql title=Query theme={null}
SELECT mapAdd(map(1, 1), map(1, 1))
```

```response title=Response theme={null}
{1:2}
```

**With tuple**

```sql title=Query theme={null}
SELECT mapAdd(([toUInt8(1), 2], [1, 1]), ([toUInt8(1), 2], [1, 1]))
```

```response title=Response theme={null}
([1,2],[2,2])
```

## mapAll

Introduced in: v23.4.0

Tests whether a condition holds for all key-value pairs in a map.
`mapAll` is a higher-order function.
You can pass a lambda function to it as the first argument.

**Syntax**

```sql theme={null}
mapAll([func,] map)
```

**Arguments**

* `func` — Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `map` — Map to check. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns `1` if all key-value pairs satisfy the condition, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapAll((k, v) -> v = 1, map('k1', 1, 'k2', 2))
```

```response title=Response theme={null}
0
```

## mapApply

Introduced in: v22.3.0

Applies a function to each element of a map.

**Syntax**

```sql theme={null}
mapApply(func, map)
```

**Arguments**

* `func` — Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `map` — Map to apply function to. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns a new map obtained from the original map by application of `func` for each element. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapApply((k, v) -> (k, v * 2), map('k1', 1, 'k2', 2))
```

```response title=Response theme={null}
{'k1':2,'k2':4}
```

## mapConcat

Introduced in: v23.4.0

Concatenates multiple maps based on the equality of their keys.
If elements with the same key exist in more than one input map, all elements are added to the result map, but only the first one is accessible via operator \[].

**Syntax**

```sql theme={null}
mapConcat(maps)
```

**Arguments**

* `maps` — Arbitrarily many maps. [`Map`](/docs/reference/data-types/map)

**Returned value**

Returns a map with concatenated maps passed as arguments. [`Map`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapConcat(map('k1', 'v1'), map('k2', 'v2'))
```

```response title=Response theme={null}
{'k1':'v1','k2':'v2'}
```

## mapContainsKey

Introduced in: v21.2.0

Determines if a key is contained in a map.

**Syntax**

```sql theme={null}
mapContainsKey(map, key)
```

**Aliases**: `mapContains`

**Arguments**

* `map` — Map to search in. [`Map(K, V)`](/docs/reference/data-types/map)
* `key` — Key to search for. Type must match the key type of the map. [`Any`](/docs/reference/data-types/index)

**Returned value**

Returns 1 if map contains key, 0 if not. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapContainsKey(map('k1', 'v1', 'k2', 'v2'), 'k1')
```

```response title=Response theme={null}
1
```

## mapContainsKeyLike

Introduced in: v23.4.0

Checks whether map contains key `LIKE` specified pattern.

**Syntax**

```sql theme={null}
mapContainsKeyLike(map, pattern)
```

**Arguments**

* `map` — Map to search in. [`Map(K, V)`](/docs/reference/data-types/map)
* `pattern` — Pattern to match keys against. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if `map` contains a key matching `pattern`, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
CREATE TABLE tab (a Map(String, String))
ENGINE = MergeTree
ORDER BY tuple();

INSERT INTO tab VALUES ({'abc':'abc','def':'def'}), ({'hij':'hij','klm':'klm'});

SELECT mapContainsKeyLike(a, 'a%') FROM tab;
```

```response title=Response theme={null}
┌─mapContainsKeyLike(a, 'a%')─┐
│                           1 │
│                           0 │
└─────────────────────────────┘
```

## mapContainsKeyValue

Introduced in: v26.9.0

Returns whether the map contains an entry with the given key and value.

For arguments that are not `NULL` this is
`arrayExists((k, v) -> k = key AND v = value, mapKeys(map), mapValues(map))`.
A `NULL` matches only another `NULL`, as in `mapContainsKey` and `mapContainsValue`, rather than
comparing as unknown the way `=` does.

All entries are considered, unlike `map[key] = value`, which compares only the value of the first
occurrence of `key`.

A [text index](/docs/reference/engines/table-engines/mergetree-family/textindexes.md) with the `keyValuePairs`
tokenizer answers this function from the index.

**Syntax**

```sql theme={null}
mapContainsKeyValue(map, key, value)
```

**Arguments**

* `map` — The map to search. [`Map(K, V)`](/docs/reference/data-types/map)
* `key` — The key to search for. Type must match the key type of the map. [`Any`](/docs/reference/data-types/index)
* `value` — The value to search for. Type must match the value type of the map. [`Any`](/docs/reference/data-types/index)

**Returned value**

Returns `1` if the map contains an entry with the key and the value, `0` if not. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT mapContainsKeyValue(map('k1', 'v1', 'k2', 'v2'), 'k1', 'v1')
```

```response title=Response theme={null}
1
```

**Key and value of different entries**

```sql title=Query theme={null}
SELECT mapContainsKeyValue(map('k1', 'v1', 'k2', 'v2'), 'k1', 'v2')
```

```response title=Response theme={null}
0
```

**Repeated key**

```sql title=Query theme={null}
SELECT mapContainsKeyValue(map('k', 'v1', 'k', 'v2'), 'k', 'v2'), map('k', 'v1', 'k', 'v2')['k'] = 'v2'
```

```response title=Response theme={null}
1	0
```

## mapContainsValue

Introduced in: v25.6.0

Determines if a value is contained in a map.

**Syntax**

```sql theme={null}
mapContainsValue(map, value)
```

**Arguments**

* `map` — Map to search in. [`Map(K, V)`](/docs/reference/data-types/map)
* `value` — Value to search for. Type must match the value type of map. [`Any`](/docs/reference/data-types/index)

**Returned value**

Returns `1` if the map contains the value, `0` if not. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapContainsValue(map('k1', 'v1', 'k2', 'v2'), 'v1')
```

```response title=Response theme={null}
1
```

## mapContainsValueLike

Introduced in: v25.5.0

Checks whether a map contains a value `LIKE` the specified pattern.

**Syntax**

```sql theme={null}
mapContainsValueLike(map, pattern)
```

**Arguments**

* `map` — Map to search in. [`Map(K, V)`](/docs/reference/data-types/map)
* `pattern` — Pattern to match values against. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if `map` contains a value matching `pattern`, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
CREATE TABLE tab (a Map(String, String))
ENGINE = MergeTree
ORDER BY tuple();

INSERT INTO tab VALUES ({'abc':'abc','def':'def'}), ({'hij':'hij','klm':'klm'});

SELECT mapContainsValueLike(a, 'a%') FROM tab;
```

```response title=Response theme={null}
┌─mapContainsValueLike(a, 'a%')─┐
│                             1 │
│                             0 │
└───────────────────────────────┘
```

## mapEntries

Introduced in: v26.10.0

Returns the key-value pairs of a map as an array of named tuples with fields `key` and `value`.
Duplicate keys are preserved.

**Syntax**

```sql theme={null}
mapEntries(map)
```

**Arguments**

* `map` — Map to extract entries from. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns an array containing the key-value pairs from the map. [`Array(Tuple(key K, value V))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapEntries(map('k1', 'v1', 'k2', 'v2'))
```

```response title=Response theme={null}
[('k1','v1'),('k2','v2')]
```

## mapExists

Introduced in: v23.4.0

Tests whether a condition holds for at least one key-value pair in a map.
`mapExists` is a higher-order function.
You can pass a lambda function to it as the first argument.

**Syntax**

```sql theme={null}
mapExists([func,] map)
```

**Arguments**

* `func` — Optional. Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `map` — Map to check. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns `1` if at least one key-value pair satisfies the condition, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapExists((k, v) -> v = 1, map('k1', 1, 'k2', 2))
```

```response title=Response theme={null}
1
```

## mapExtractKeyLike

Introduced in: v23.4.0

Give a map with string keys and a `LIKE` pattern, this function returns a map with elements where the key matches the pattern.

**Syntax**

```sql theme={null}
mapExtractKeyLike(map, pattern)
```

**Arguments**

* `map` — Map to extract from. [`Map(K, V)`](/docs/reference/data-types/map)
* `pattern` — Pattern to match keys against. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns a map containing elements the key matching the specified pattern. If no elements match the pattern, an empty map is returned. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
CREATE TABLE tab (a Map(String, String))
ENGINE = MergeTree
ORDER BY tuple();

INSERT INTO tab VALUES ({'abc':'abc','def':'def'}), ({'hij':'hij','klm':'klm'});

SELECT mapExtractKeyLike(a, 'a%') FROM tab;
```

```response title=Response theme={null}
┌─mapExtractKeyLike(a, 'a%')─┐
│ {'abc':'abc'}              │
│ {}                         │
└────────────────────────────┘
```

## mapExtractValueLike

Introduced in: v25.5.0

Given a map with string values and a `LIKE` pattern, this function returns a map with elements where the value matches the pattern.

**Syntax**

```sql theme={null}
mapExtractValueLike(map, pattern)
```

**Arguments**

* `map` — Map to extract from. [`Map(K, V)`](/docs/reference/data-types/map)
* `pattern` — Pattern to match values against. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns a map containing elements the value matching the specified pattern. If no elements match the pattern, an empty map is returned. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
CREATE TABLE tab (a Map(String, String))
ENGINE = MergeTree
ORDER BY tuple();

INSERT INTO tab VALUES ({'abc':'abc','def':'def'}), ({'hij':'hij','klm':'klm'});

SELECT mapExtractValueLike(a, 'a%') FROM tab;
```

```response title=Response theme={null}
┌─mapExtractValueLike(a, 'a%')─┐
│ {'abc':'abc'}                │
│ {}                           │
└──────────────────────────────┘
```

## mapFilter

Introduced in: v22.3.0

Filters a map by applying a function to each map element.

**Syntax**

```sql theme={null}
mapFilter(func, map)
```

**Arguments**

* `func` — Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `map` — Map to filter. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns a map containing only the elements in the map for which `func` returns something other than `0`. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapFilter((k, v) -> v > 1, map('k1', 1, 'k2', 2))
```

```response title=Response theme={null}
{'k2':2}
```

## mapFromArrays

Introduced in: v23.3.0

Creates a map from an array or map of keys and an array or map of values.
The function is a convenient alternative to syntax `CAST([...], 'Map(key_type, value_type)')`.

**Syntax**

```sql theme={null}
mapFromArrays(keys, values)
```

**Aliases**: `MAP_FROM_ARRAYS`

**Arguments**

* `keys` — Array or map of keys to create the map from. [`Array`](/docs/reference/data-types/array) or [`Map`](/docs/reference/data-types/map)
* `values` — Array or map of values to create the map from. [`Array`](/docs/reference/data-types/array) or [`Map`](/docs/reference/data-types/map)

**Returned value**

Returns a map with keys and values constructed from the key array and value array/map. [`Map`](/docs/reference/data-types/map)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT mapFromArrays(['a', 'b', 'c'], [1, 2, 3])
```

```response title=Response theme={null}
{'a':1,'b':2,'c':3}
```

**With map inputs**

```sql title=Query theme={null}
SELECT mapFromArrays([1, 2, 3], map('a', 1, 'b', 2, 'c', 3))
```

```response title=Response theme={null}
{1:('a',1),2:('b',2),3:('c',3)}
```

## mapKeys

Introduced in: v21.2.0

Returns the keys of a given map.
This function can be optimized by enabling setting [`optimize_functions_to_subcolumns`](/docs/reference/settings/session-settings/optimize#optimize_functions_to_subcolumns).
With the setting enabled, the function only reads the `keys` subcolumn instead of the entire map.
The query `SELECT mapKeys(m) FROM table` is transformed to `SELECT m.keys FROM table`.

**Syntax**

```sql theme={null}
mapKeys(map)
```

**Aliases**: `map_keys`

**Arguments**

* `map` — Map to extract keys from. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns array containing all keys from the map. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapKeys(map('k1', 'v1', 'k2', 'v2'))
```

```response title=Response theme={null}
['k1','k2']
```

## mapPartialReverseSort

Introduced in: v23.4.0

Sorts the elements of a map in descending order with additional limit argument allowing partial sorting.
If the func function is specified, the sorting order is determined by the result of the func function applied to the keys and values of the map.

**Syntax**

```sql theme={null}
mapPartialReverseSort([func,] limit, map)
```

**Arguments**

* `func` — Optional. Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `limit` — Elements in the range `[1..limit]` are sorted. [`(U)Int*`](/docs/reference/data-types/int-uint)
* `map` — Map to sort. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns a partially sorted map in descending order. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapPartialReverseSort((k, v) -> v, 2, map('k1', 3, 'k2', 1, 'k3', 2))
```

```response title=Response theme={null}
{'k1':3,'k3':2,'k2':1}
```

## mapPartialSort

Introduced in: v23.4.0

Sorts the elements of a map in ascending order with additional limit argument allowing partial sorting.
If the func function is specified, the sorting order is determined by the result of the func function applied to the keys and values of the map.

**Syntax**

```sql theme={null}
mapPartialSort([func,] limit, map)
```

**Arguments**

* `func` — Optional. Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `limit` — Elements in the range `[1..limit]` are sorted. [`(U)Int*`](/docs/reference/data-types/int-uint)
* `map` — Map to sort. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns a partially sorted map. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapPartialSort((k, v) -> v, 2, map('k1', 3, 'k2', 1, 'k3', 2))
```

```response title=Response theme={null}
{'k2':1,'k3':2,'k1':3}
```

## mapPopulateSeries

Introduced in: v20.10.0

Fills missing key-value pairs in a map with integer keys.
To support extending the keys beyond the largest value, a maximum key can be specified.
More specifically, the function returns a map in which the keys form a series from the smallest to the largest key (or max argument if specified) with step size of 1, and corresponding values.
If no value is specified for a key, a default value is used as value.
In case keys repeat, only the first value (in order of appearance) is associated with the key.

**Syntax**

```sql theme={null}
mapPopulateSeries(map[, max]) | mapPopulateSeries(keys, values[, max])
```

**Arguments**

* `map` — Map with integer keys. [`Map((U)Int*, V)`](/docs/reference/data-types/map)
* `keys` — Array of keys. [`Array(T)`](/docs/reference/data-types/array)
* `values` — Array of values. [`Array(T)`](/docs/reference/data-types/array)
* `max` — Optional. Maximum key value. [`Int8`](/docs/reference/data-types/int-uint) or [`Int16`](/docs/reference/data-types/int-uint) or [`Int32`](/docs/reference/data-types/int-uint) or [`Int64`](/docs/reference/data-types/int-uint) or [`Int128`](/docs/reference/data-types/int-uint) or [`Int256`](/docs/reference/data-types/int-uint)

**Returned value**

Returns a map or a tuple of two arrays where the first has keys in sorted order, and the second values for the corresponding keys. [`Map(K, V)`](/docs/reference/data-types/map) or [`Tuple(Array(UInt*), Array)`](/docs/reference/data-types/tuple)

**Examples**

**With Map type**

```sql title=Query theme={null}
SELECT mapPopulateSeries(map(1, 10, 5, 20), 6)
```

```response title=Response theme={null}
{1:10,2:0,3:0,4:0,5:20,6:0}
```

**With mapped arrays**

```sql title=Query theme={null}
SELECT mapPopulateSeries([1, 2, 4], [11, 22, 44], 5)
```

```response title=Response theme={null}
([1,2,3,4,5],[11,22,0,44,0])
```

## mapRemove

Introduced in: v26.10.0

Removes all entries from a map whose key equals the specified key. If several entries have the same key, all matching entries are removed.
NULLs are compared as values: a NULL removal key does not match a non-NULL key, and NULL components in composite keys match other NULL components.
For key types with a common supertype, NaN keys follow map lookup semantics, so a NaN removal key matches a NaN map key.

**Syntax**

```sql theme={null}
mapRemove(map, key)
```

**Arguments**

* `map` — Map to remove matching entries from. [`Map(K, V)`](/docs/reference/data-types/map)
* `key` — Key whose matching entries are removed. Type must be comparable with the key type of the map. [`Any`](/docs/reference/data-types/index)

**Returned value**

Returns the map with all entries whose key does not match the specified key. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapRemove(map('k1', 1, 'k2', 2), 'k1')
```

```response title=Response theme={null}
{'k2':2}
```

## mapReverseSort

Introduced in: v23.4.0

Sorts the elements of a map in descending order.
If the func function is specified, the sorting order is determined by the result of the func function applied to the keys and values of the map.

**Syntax**

```sql theme={null}
mapReverseSort([func,] map)
```

**Arguments**

* `func` — Optional. Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `map` — Map to sort. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns a map sorted in descending order. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapReverseSort((k, v) -> v, map('k1', 3, 'k2', 1, 'k3', 2))
```

```response title=Response theme={null}
{'k1':3,'k3':2,'k2':1}
```

## mapSort

Introduced in: v23.4.0

Sorts the elements of a map in ascending order.
If the func function is specified, the sorting order is determined by the result of the func function applied to the keys and values of the map.

**Syntax**

```sql theme={null}
mapSort([func,] map)
```

**Arguments**

* `func` — Optional. Lambda function. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `map` — Map to sort. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns a map sorted in ascending order. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapSort((k, v) -> v, map('k1', 3, 'k2', 1, 'k3', 2))
```

```response title=Response theme={null}
{'k2':1,'k3':2,'k1':3}
```

## mapSubtract

Introduced in: v20.7.0

Collect all the keys and subtract corresponding values.

**Syntax**

```sql theme={null}
mapSubtract(arg1[, arg2, ...])
```

**Arguments**

* `arg1[, arg2, ...]` — Maps or tuples of two arrays in which items in the first array represent keys, and the second array contains values for each key. [`Map(K, V)`](/docs/reference/data-types/map) or [`Tuple(Array(T), Array(T))`](/docs/reference/data-types/tuple)

**Returned value**

Returns one map or tuple, where the first array contains the sorted keys and the second array contains values. [`Map(K, V)`](/docs/reference/data-types/map) or [`Tuple(Array(T), Array(T))`](/docs/reference/data-types/tuple)

**Examples**

**With Map type**

```sql title=Query theme={null}
SELECT mapSubtract(map(1, 1), map(1, 1))
```

```response title=Response theme={null}
{1:0}
```

**With tuple map**

```sql title=Query theme={null}
SELECT mapSubtract(([toUInt8(1), 2], [toInt32(1), 1]), ([toUInt8(1), 2], [toInt32(2), 1]))
```

```response title=Response theme={null}
([1,2],[-1,0])
```

## mapUpdate

Introduced in: v22.3.0

For two maps, returns the first map with values updated on the values for the corresponding keys in the second map.

**Syntax**

```sql theme={null}
mapUpdate(map1, map2)
```

**Arguments**

* `map1` — The map to update. [`Map(K, V)`](/docs/reference/data-types/map)
* `map2` — The map to use for updating. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns `map1` with values updated from values for the corresponding keys in `map2`. [`Map(K, V)`](/docs/reference/data-types/map)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT mapUpdate(map('key1', 0, 'key3', 0), map('key1', 10, 'key2', 10))
```

```response title=Response theme={null}
{'key3':0,'key1':10,'key2':10}
```

## mapValues

Introduced in: v21.2.0

Returns the values of a given map.
This function can be optimized by enabling setting [`optimize_functions_to_subcolumns`](/docs/reference/settings/session-settings/optimize#optimize_functions_to_subcolumns).
With the setting enabled, the function only reads the `values` subcolumn instead of the entire map.
The query `SELECT mapValues(m) FROM table` is transformed to `SELECT m.values FROM table`.

**Syntax**

```sql theme={null}
mapValues(map)
```

**Aliases**: `map_values`

**Arguments**

* `map` — Map to extract values from. [`Map(K, V)`](/docs/reference/data-types/map)

**Returned value**

Returns an array containing all the values from the map. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT mapValues(map('k1', 'v1', 'k2', 'v2'))
```

```response title=Response theme={null}
['v1','v2']
```
