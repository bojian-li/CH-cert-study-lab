> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for Functions for Searching in Strings

# Functions for Searching in Strings

All functions in this section search case-sensitively by default. Case-insensitive search is usually provided by separate function variants.

> [!NOTE]
>
> Case-insensitive search follows the lowercase-uppercase rules of the English language. E.g. Uppercased `i` in the English language is
> `I` whereas in the Turkish language it is `İ` - results for languages other than English may be unexpected.

Functions in this section also assume that the searched string (referred to in this section as `haystack`) and the search string (referred to in this section as `needle`) are single-byte encoded text. If this assumption is
violated, no exception is thrown and results are undefined. Search with UTF-8 encoded strings is usually provided by separate function
variants. Likewise, if a UTF-8 function variant is used and the input strings are not UTF-8 encoded text, no exception is thrown and the
results are undefined. Note that no automatic Unicode normalization is performed, however you can use the
[normalizeUTF8\*()](/docs/reference/functions/regular-functions/string-functions.md#normalizeUTF8NFC) functions for that.

[General strings functions](/docs/reference/functions/regular-functions/string-functions.md) and [functions for replacing in strings](/docs/reference/functions/regular-functions/string-replace-functions.md) are described separately.

> [!NOTE]
>
> The documentation below is generated from the `system.functions` system table.

## countMatches

Introduced in: v21.1.0

Returns number of matches of a regular expression in a string.

> [!NOTE]
>
> The behavior of this function depends on the ClickHouse version:
>
> * in versions \< v25.6, the function stops counting at the first empty match even if a pattern accepts.
> * in versions >= 25.6, the function continues execution when an empty match occurs. The legacy behavior can be restored using setting `count_matches_stop_at_empty_match = true`;

**Syntax**

```sql theme={null}
countMatches(haystack, pattern)
```

**Arguments**

* `haystack` — The string to search in. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression pattern. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns the number of matches found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Count digit sequences**

```sql title=Query theme={null}
SELECT countMatches('hello 123 world 456 test', '[0-9]+')
```

```response title=Response theme={null}
┌─countMatches('hello 123 world 456 test', '[0-9]+')─┐
│                                                  2 │
└────────────────────────────────────────────────────┘
```

## countMatchesCaseInsensitive

Introduced in: v21.1.0

Like [`countMatches`](#countMatches) but performs case-insensitive matching.

**Syntax**

```sql theme={null}
countMatchesCaseInsensitive(haystack, pattern)
```

**Arguments**

* `haystack` — The string to search in. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression pattern. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns the number of matches found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Case insensitive count**

```sql title=Query theme={null}
SELECT countMatchesCaseInsensitive('Hello HELLO world', 'hello')
```

```response title=Response theme={null}
┌─countMatchesCaseInsensitive('Hello HELLO world', 'hello')─┐
│                                                         2 │
└───────────────────────────────────────────────────────────┘
```

## countSubstrings

Introduced in: v21.1.0

Returns how often a substring `needle` occurs in a string `haystack`.

**Syntax**

```sql theme={null}
countSubstrings(haystack, needle[, start_pos])
```

**Arguments**

* `haystack` — String in which the search is performed. [String](/docs/reference/data-types/string.md) or [Enum](/docs/reference/data-types/enum.md). - `needle` — Substring to be searched. [String](/docs/reference/data-types/string.md). - `start_pos` — Position (1-based) in `haystack` at which the search starts. [UInt](/docs/reference/data-types/int-uint.md). Optional.

**Returned value**

The number of occurrences. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT countSubstrings('aaaa', 'aa');
```

```response title=Response theme={null}
┌─countSubstrings('aaaa', 'aa')─┐
│                             2 │
└───────────────────────────────┘
```

**With start\_pos argument**

```sql title=Query theme={null}
SELECT countSubstrings('abc___abc', 'abc', 4);
```

```response title=Response theme={null}
┌─countSubstrings('abc___abc', 'abc', 4)─┐
│                                      1 │
└────────────────────────────────────────┘
```

## countSubstringsCaseInsensitive

Introduced in: v21.1.0

Like [`countSubstrings`](#countSubstrings) but counts case-insensitively.

**Syntax**

```sql theme={null}
countSubstringsCaseInsensitive(haystack, needle[, start_pos])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`Enum`](/docs/reference/data-types/enum)
* `needle` — Substring to be searched. [`String`](/docs/reference/data-types/string)
* `start_pos` — Optional. Position (1-based) in `haystack` at which the search starts. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns the number of occurrences of the neddle in the haystack. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT countSubstringsCaseInsensitive('AAAA', 'aa');
```

```response title=Response theme={null}
┌─countSubstringsCaseInsensitive('AAAA', 'aa')─┐
│                                            2 │
└──────────────────────────────────────────────┘
```

**With start\_pos argument**

```sql title=Query theme={null}
SELECT countSubstringsCaseInsensitive('abc___ABC___abc', 'abc', 4);
```

```response title=Response theme={null}
┌─countSubstringsCaseInsensitive('abc___ABC___abc', 'abc', 4)─┐
│                                                           2 │
└─────────────────────────────────────────────────────────────┘
```

## countSubstringsCaseInsensitiveUTF8

Introduced in: v21.1.0

Like [`countSubstrings`](#countSubstrings) but counts case-insensitively and assumes that haystack is a UTF-8 string.

**Syntax**

```sql theme={null}
countSubstringsCaseInsensitiveUTF8(haystack, needle[, start_pos])
```

**Arguments**

* `haystack` — UTF-8 string in which the search is performed. [`String`](/docs/reference/data-types/string) or [`Enum`](/docs/reference/data-types/enum)
* `needle` — Substring to be searched. [`String`](/docs/reference/data-types/string)
* `start_pos` — Optional. Position (1-based) in `haystack` at which the search starts. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns the number of occurrences of the needle in the haystack. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT countSubstringsCaseInsensitiveUTF8('ложка, кошка, картошка', 'КА');
```

```response title=Response theme={null}
┌─countSubstringsCaseInsensitiveUTF8('ложка, кошка, картошка', 'КА')─┐
│                                                                  4 │
└────────────────────────────────────────────────────────────────────┘
```

**With start\_pos argument**

```sql title=Query theme={null}
SELECT countSubstringsCaseInsensitiveUTF8('ложка, кошка, картошка', 'КА', 13);
```

```response title=Response theme={null}
┌─countSubstringsCaseInsensitiveUTF8('ложка, кошка, картошка', 'КА', 13)─┐
│                                                                      2 │
└────────────────────────────────────────────────────────────────────────┘
```

## extract

Introduced in: v1.1.0

Extracts the first match of a regular expression in a string.
If 'haystack' doesn't match 'pattern', an empty string is returned.

This function uses the RE2 regular expression library. Please refer to [re2](https://github.com/google/re2/wiki/Syntax) for supported syntax.

If the regular expression has capturing groups (sub-patterns), the function matches the input string against the first capturing group.

**Syntax**

```sql theme={null}
extract(haystack, pattern)
```

**Arguments**

* `haystack` — String from which to extract. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression, typically containing a capturing group. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns extracted fragment as a string. [`String`](/docs/reference/data-types/string)

**Examples**

**Extract domain from email**

```sql title=Query theme={null}
SELECT extract('test@clickhouse.com', '.*@(.*)$')
```

```response title=Response theme={null}
┌─extract('test@clickhouse.com', '.*@(.*)$')─┐
│ clickhouse.com                             │
└────────────────────────────────────────────┘
```

**No match returns empty string**

```sql title=Query theme={null}
SELECT extract('test@clickhouse.com', 'no_match')
```

```response title=Response theme={null}
┌─extract('test@clickhouse.com', 'no_match')─┐
│                                            │
└────────────────────────────────────────────┘
```

## extractAll

Introduced in: v1.1.0

Like [`extract`](#extract), but returns an array of all matches of a regular expression in a string.
If 'haystack' doesn't match the 'pattern' regex, an empty array is returned.

If the regular expression has capturing groups (sub-patterns), the function matches the input string against the first capturing group.

**Syntax**

```sql theme={null}
extractAll(haystack, pattern)
```

**Arguments**

* `haystack` — String from which to extract fragments. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression, optionally containing capturing groups. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns array of extracted fragments. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Extract all numbers**

```sql title=Query theme={null}
SELECT extractAll('hello 123 world 456', '[0-9]+')
```

```response title=Response theme={null}
┌─extractAll('hello 123 world 456', '[0-9]+')─┐
│ ['123','456']                               │
└─────────────────────────────────────────────┘
```

**Extract using capturing group**

```sql title=Query theme={null}
SELECT extractAll('test@example.com, user@domain.org', '([a-zA-Z0-9]+)@')
```

```response title=Response theme={null}
┌─extractAll('test@example.com, user@domain.org', '([a-zA-Z0-9]+)@')─┐
│ ['test','user']                                                    │
└────────────────────────────────────────────────────────────────────┘
```

## extractAllGroupsHorizontal

Introduced in: v20.5.0

Matches all groups of a string using the provided regular expression and returns an array of arrays, where each array contains all captures from the same capturing group, organized by group number.

**Syntax**

```sql theme={null}
extractAllGroupsHorizontal(s, regexp)
```

**Arguments**

* `s` — Input string to extract from. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `regexp` — Regular expression to match by. Must contain between 1 and 127 capturing groups. [`const String`](/docs/reference/data-types/string) or [`const FixedString`](/docs/reference/data-types/fixedstring)

**Returned value**

Returns an array of arrays, where each inner array contains all captures from one capturing group across all matches. The first inner array contains all captures from group 1, the second from group 2, etc. If no matches are found, returns an empty array. [`Array(Array(String))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
WITH '< Server: nginx
< Date: Tue, 22 Jan 2019 00:26:14 GMT
< Content-Type: text/html; charset=UTF-8
< Connection: keep-alive
' AS s
SELECT extractAllGroupsHorizontal(s, '< ([\\w\\-]+): ([^\\r\\n]+)');
```

```response title=Response theme={null}
[['Server','Date','Content-Type','Connection'],['nginx','Tue, 22 Jan 2019 00:26:14 GMT','text/html; charset=UTF-8','keep-alive']]
```

## extractGroups

Introduced in: v20.5.0

Extracts the capturing groups from the first substring matched by a regular expression. To extract groups from all matches, use [`extractAllGroupsHorizontal`](#extractAllGroupsHorizontal) or [`extractAllGroupsVertical`](/docs/reference/functions/regular-functions/splitting-merging-functions#extractAllGroupsVertical).

**Syntax**

```sql theme={null}
extractGroups(s, regexp)
```

**Arguments**

* `s` — Input string to extract from. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `regexp` — Regular expression. Must contain between 1 and 127 capturing groups. Constant. [`const String`](/docs/reference/data-types/string) or [`const FixedString`](/docs/reference/data-types/fixedstring)

**Returned value**

If the regular expression matches, returns an array containing the captured groups (`1` to `N`, where `N` is the number of capturing groups in `regexp`) of the first match. If there is no match, returns an empty array. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
WITH '< Server: nginx
< Date: Tue, 22 Jan 2019 00:26:14 GMT
< Content-Type: text/html; charset=UTF-8
< Connection: keep-alive
' AS s
SELECT extractGroups(s, '< ([\\w\\-]+): ([^\\r\\n]+)');
```

```response title=Response theme={null}
['Server','nginx']
```

## hasAllTokens

Introduced in: v25.10.0

Like [`hasAnyTokens`](#hasAnyTokens), but returns 1, if all tokens in the `needle` string or array match the `input` string, and 0 otherwise. If `input` is a column, returns all rows that satisfy this condition.

> [!NOTE]
>
> Column `input` should have a [text index](/docs/reference/engines/table-engines/mergetree-family/textindexes.md) defined for optimal performance.
> If no text index is defined, the function performs a brute-force column scan which is orders of magnitude slower than an index lookup.

Prior to searching, the function tokenizes

* the `input` argument (always), and
* the `needle` argument (if given as a [String](/docs/reference/data-types/string.md))
  using the tokenizer specified for the text index.
  If the column has no text index defined, the `splitByNonAlpha` tokenizer is used instead.
  If the `needle` argument is of type [Array(String)](/docs/reference/data-types/array.md), each array element is treated as a token — no additional tokenization takes place.
  If the text index has a [preprocessor](/docs/reference/engines/table-engines/mergetree-family/textindexes.md#preprocessor-argument-optional) expression configured, the preprocessor is applied to the needle (if given as a `String`) before tokenization.
  If the text index has a [postprocessor](/docs/reference/engines/table-engines/mergetree-family/textindexes.md#postprocessor-argument-optional) expression configured, the postprocessor is applied to needle tokens and the input tokens (i.e. both after tokenization).

Duplicate tokens are ignored.
For example, needles = \['ClickHouse', 'ClickHouse'] is treated the same as \['ClickHouse'].

> [!NOTE]
>
> When a text index defines a [preprocessor](/docs/reference/engines/table-engines/mergetree-family/textindexes.md#creating-a-text-index) (for example `lowerUTF8`), `hasAllTokens` applies it to `input` and, when `needles` is a [String](/docs/reference/data-types/string.md), to `needles` before tokenization. When `needles` is an [Array(String)](/docs/reference/data-types/array.md), its elements are passed through as-is and the preprocessor is not applied to them.
> The preprocessor is part of the index definition, so it is applied wherever the function is evaluated: in the `WHERE`/`PREWHERE` filter, in the `SELECT` list, and independently of whether the index is read (e.g. `SETTINGS use_skip_indexes = 0`).

**Syntax**

```sql theme={null}
hasAllTokens(input, needles[, tokenizer])
```

**Aliases**: `hasAllToken`

**Arguments**

* `input` — The input column. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring) or [`Nullable(String)`](/docs/reference/data-types/nullable) or [`Nullable(FixedString)`](/docs/reference/data-types/nullable) or [`Array(String)`](/docs/reference/data-types/array) or [`Array(FixedString)`](/docs/reference/data-types/array) or [`Array(Nullable(String))`](/docs/reference/data-types/array) or [`Array(Nullable(FixedString))`](/docs/reference/data-types/array)
* `needles` — Tokens to be searched. [`String`](/docs/reference/data-types/string) or [`Array(String)`](/docs/reference/data-types/array)
* `tokenizer` — The tokenizer to use. Valid arguments are `splitByNonAlpha`, `splitByString`, `splitByRegexp`, `asciiCJK`, `chinese`, `icu('<locale>')`, `japanese`, `ngrams`, `sparseGrams`, and `array`. Optional, if not set explicitly, defaults to `splitByNonAlpha`. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns 1, if all needles match. 0, otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Basic usage with a string needle**

```sql title=Query theme={null}
DROP TABLE IF EXISTS doc;

CREATE TABLE doc (
    id UInt32,
    msg String,
    INDEX idx(msg) TYPE text(tokenizer = splitByString(['()', '\\']))
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO doc VALUES (1, '()a,\\bc()d'), (2, '()\\a()bc\\d'), (3, ',()a\\,bc,(),d,');

SELECT count() FROM doc WHERE hasAllTokens(msg, 'a\\d()');
```

```response title=Response theme={null}
┌─count()─┐
│       1 │
└─────────┘
```

**Specify needles to be searched for AS-IS (no tokenization) in an array**

```sql title=Query theme={null}
DROP TABLE IF EXISTS doc;

CREATE TABLE doc (
    id UInt32,
    msg String,
    INDEX idx(msg) TYPE text(tokenizer = splitByString(['()', '\\']))
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO doc VALUES (1, '()a,\\bc()d'), (2, '()\\a()bc\\d'), (3, ',()a\\,bc,(),d,');

SELECT count() FROM doc WHERE hasAllTokens(msg, ['a', 'd']);
```

```response title=Response theme={null}
┌─count()─┐
│       1 │
└─────────┘
```

**Generate needles using the `tokens` function**

```sql title=Query theme={null}
DROP TABLE IF EXISTS doc;

CREATE TABLE doc (
    id UInt32,
    msg String,
    INDEX idx(msg) TYPE text(tokenizer = splitByString(['()', '\\']))
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO doc VALUES (1, '()a,\\bc()d'), (2, '()\\a()bc\\d'), (3, ',()a\\,bc,(),d,');

SELECT count() FROM doc WHERE hasAllTokens(msg, tokens('a()d', 'splitByString', ['()', '\\']));
```

```response title=Response theme={null}
┌─count()─┐
│       1 │
└─────────┘
```

**Use a custom tokenizer via the 3rd argument**

```sql title=Query theme={null}
SELECT hasAllTokens('abcdef', 'abc', 'ngrams(3)');
```

```response title=Response theme={null}
┌─hasAllTokens('abcdef', 'abc', 'ngrams(3)')─┐
│                                          1 │
└────────────────────────────────────────────┘
```

**Usage examples for array and map columns**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});
```

**Example with an array column**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});

SELECT count() FROM log WHERE hasAllTokens(tags, 'clickhouse');
```

```response title=Response theme={null}
┌─count()─┐
│       1 │
└─────────┘
```

**Example with mapKeys**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});

SELECT count() FROM log WHERE hasAllTokens(mapKeys(attributes), ['address', 'log_level']);
```

```response title=Response theme={null}
┌─count()─┐
│       1 │
└─────────┘
```

**Example with mapValues**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});

SELECT count() FROM log WHERE hasAllTokens(mapValues(attributes), ['192.0.0.1', 'DEBUG']);
```

```response title=Response theme={null}
┌─count()─┐
│       0 │
└─────────┘
```

## hasAnyTokens

Introduced in: v25.10.0

Returns 1, if at least one token in the `needle` string or array matches the `input` string, and 0 otherwise. If `input` is a column, returns all rows that satisfy this condition.

> [!NOTE]
>
> Column `input` should have a [text index](/docs/reference/engines/table-engines/mergetree-family/textindexes.md) defined for optimal performance.
> If no text index is defined, the function performs a brute-force column scan which is orders of magnitude slower than an index lookup.

Prior to searching, the function tokenizes

* the `input` argument (always), and
* the `needle` argument (if given as a [String](/docs/reference/data-types/string.md))
  using the tokenizer specified for the text index.
  If the column has no text index defined, the `splitByNonAlpha` tokenizer is used instead.
  If the `needle` argument is of type [Array(String)](/docs/reference/data-types/array.md), each array element is treated as a token — no additional tokenization takes place.
  If the text index has a [preprocessor](/docs/reference/engines/table-engines/mergetree-family/textindexes.md#preprocessor-argument-optional) expression configured, the preprocessor is applied to the needle (if given as a `String`) before tokenization.
  If the text index has a [postprocessor](/docs/reference/engines/table-engines/mergetree-family/textindexes.md#postprocessor-argument-optional) expression configured, the postprocessor is applied to needle tokens and the input tokens (i.e. both after tokenization).

Duplicate tokens are ignored.
For example, \['ClickHouse', 'ClickHouse'] is treated the same as \['ClickHouse'].

> [!NOTE]
>
> When a text index defines a [preprocessor](/docs/reference/engines/table-engines/mergetree-family/textindexes.md#creating-a-text-index) (for example `lowerUTF8`), `hasAnyTokens` applies it to `input` and, when `needles` is a [String](/docs/reference/data-types/string.md), to `needles` before tokenization. When `needles` is an [Array(String)](/docs/reference/data-types/array.md), its elements are passed through as-is and the preprocessor is not applied to them.
> The preprocessor is part of the index definition, so it is applied wherever the function is evaluated: in the `WHERE`/`PREWHERE` filter, in the `SELECT` list, and independently of whether the index is read (e.g. `SETTINGS use_skip_indexes = 0`).

**Syntax**

```sql theme={null}
hasAnyTokens(input, needles[, tokenizer])
```

**Aliases**: `hasAnyToken`

**Arguments**

* `input` — The input column. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring) or [`Nullable(String)`](/docs/reference/data-types/nullable) or [`Nullable(FixedString)`](/docs/reference/data-types/nullable) or [`Array(String)`](/docs/reference/data-types/array) or [`Array(FixedString)`](/docs/reference/data-types/array) or [`Array(Nullable(String))`](/docs/reference/data-types/array) or [`Array(Nullable(FixedString))`](/docs/reference/data-types/array)
* `needles` — Tokens to be searched. [`String`](/docs/reference/data-types/string) or [`Array(String)`](/docs/reference/data-types/array)
* `tokenizer` — The tokenizer to use. Valid arguments are `splitByNonAlpha`, `splitByString`, `splitByRegexp`, `asciiCJK`, `chinese`, `icu('<locale>')`, `japanese`, `ngrams`, `sparseGrams`, and `array`. Optional, if not set explicitly, defaults to `splitByNonAlpha`. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns `1`, if there was at least one match. `0`, otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Basic usage with a string needle**

```sql title=Query theme={null}
DROP TABLE IF EXISTS doc;

CREATE TABLE doc (
    id UInt32,
    msg String,
    INDEX idx(msg) TYPE text(tokenizer = splitByString(['()', '\\']))
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO doc VALUES (1, '()a,\\bc()d'), (2, '()\\a()bc\\d'), (3, ',()a\\,bc,(),d,');

SELECT count() FROM doc WHERE hasAnyTokens(msg, 'a\\d()');
```

```response title=Response theme={null}
┌─count()─┐
│       3 │
└─────────┘
```

**Specify needles to be searched for AS-IS (no tokenization) in an array**

```sql title=Query theme={null}
DROP TABLE IF EXISTS doc;

CREATE TABLE doc (
    id UInt32,
    msg String,
    INDEX idx(msg) TYPE text(tokenizer = splitByString(['()', '\\']))
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO doc VALUES (1, '()a,\\bc()d'), (2, '()\\a()bc\\d'), (3, ',()a\\,bc,(),d,');

SELECT count() FROM doc WHERE hasAnyTokens(msg, ['a', 'd']);
```

```response title=Response theme={null}
┌─count()─┐
│       3 │
└─────────┘
```

**Generate needles using the `tokens` function**

```sql title=Query theme={null}
DROP TABLE IF EXISTS doc;

CREATE TABLE doc (
    id UInt32,
    msg String,
    INDEX idx(msg) TYPE text(tokenizer = splitByString(['()', '\\']))
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO doc VALUES (1, '()a,\\bc()d'), (2, '()\\a()bc\\d'), (3, ',()a\\,bc,(),d,');

SELECT count() FROM doc WHERE hasAnyTokens(msg, tokens('a()d', 'splitByString', ['()', '\\']));
```

```response title=Response theme={null}
┌─count()─┐
│       3 │
└─────────┘
```

**Usage examples for array and map columns**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});
```

**Example with an array column**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});

SELECT count() FROM log WHERE hasAnyTokens(tags, 'clickhouse');
```

```response title=Response theme={null}
┌─count()─┐
│       1 │
└─────────┘
```

**Example with mapKeys**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});

SELECT count() FROM log WHERE hasAnyTokens(mapKeys(attributes), ['address', 'log_level']);
```

```response title=Response theme={null}
┌─count()─┐
│       2 │
└─────────┘
```

**Example with mapValues**

```sql title=Query theme={null}
DROP TABLE IF EXISTS log;

CREATE TABLE log (
    id UInt32,
    tags Array(String),
    attributes Map(String, String),
    INDEX idx_tags (tags) TYPE text(tokenizer = splitByNonAlpha),
    INDEX idx_attributes_keys mapKeys(attributes) TYPE text(tokenizer = array),
    INDEX idx_attributes_vals mapValues(attributes) TYPE text(tokenizer = array)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO log VALUES
    (1, ['clickhouse', 'clickhouse cloud'], {'address': '192.0.0.1', 'log_level': 'INFO'}),
    (2, ['chdb'], {'embedded': 'true', 'log_level': 'DEBUG'});

SELECT count() FROM log WHERE hasAnyTokens(mapValues(attributes), ['192.0.0.1', 'DEBUG']);
```

```response title=Response theme={null}
┌─count()─┐
│       2 │
└─────────┘
```

## hasPhrase

Introduced in: v26.4.0

Checks if the `input` contains all tokens from the `phrase` in consecutive order.

> [!NOTE]
>
> Column `input` should have a [text index](/docs/reference/engines/table-engines/mergetree-family/textindexes.md) defined for optimal performance.
> If no text index is defined, the function performs a brute-force column scan which is orders of magnitude slower than an index lookup.

Prior to searching, the function tokenizes the `input` and, when it is a `String`, the `phrase` using the tokenizer specified for the text index.
If the column has no text index defined, the `splitByNonAlpha` tokenizer is used instead — unless a tokenizer is provided as the optional third argument.
The tokenizer argument must be one of `splitByNonAlpha`, `splitByString`, `splitByRegexp`, `array`, `ngrams`, `asciiCJK`, or `icu`.

If `input` is an [Array(String)](/docs/reference/data-types/array.md), its elements are tokenized like any other input and their tokens form a single sequence per row, so a phrase may span two elements. With the `array` tokenizer each element is one token, which is how a column of already tokenized values is searched.
If `phrase` is an [Array(String)](/docs/reference/data-types/array.md), its elements are the tokens to search for, in order and
including duplicates. Empty phrase elements are ignored, because no tokenizer produces an empty token.

> [!NOTE]
>
> When a text index defines a [preprocessor](/docs/reference/engines/table-engines/mergetree-family/textindexes.md#creating-a-text-index) (for example `lowerUTF8`), `hasPhrase` applies it to both `input` and `phrase` before tokenization.
> The preprocessor is part of the index definition, so it is applied wherever the function is evaluated: in the `WHERE`/`PREWHERE` filter, in the `SELECT` list, and independently of whether the index is read (e.g. `SETTINGS use_skip_indexes = 0`).

Unlike [`hasToken`](#hasToken), [`hasAnyTokens`](#hasAnyTokens) and [`hasAllTokens`](#hasAllTokens), `hasPhrase` requires the tokens to appear in the same order
and without any intervening tokens. For example, `hasPhrase('the quick brown fox', 'quick fox')` returns 0
because "brown" appears between "quick" and "fox".

**Syntax**

```sql theme={null}
hasPhrase(input, phrase[, tokenizer])
```

**Aliases**: `matchPhrase`

**Arguments**

* `input` — The input column. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring) or [`Nullable(String)`](/docs/reference/data-types/nullable) or [`Nullable(FixedString)`](/docs/reference/data-types/nullable) or [`Array(String)`](/docs/reference/data-types/array) or [`Array(FixedString)`](/docs/reference/data-types/array) or [`Array(Nullable(String))`](/docs/reference/data-types/array) or [`Array(Nullable(FixedString))`](/docs/reference/data-types/array)
* `phrase` — Phrase to search for. [`const String`](/docs/reference/data-types/string) or [`const Array(String)`](/docs/reference/data-types/array)
* `tokenizer` — The tokenizer to use. Optional, defaults to `splitByNonAlpha`. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the phrase is found as a consecutive token sequence, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Phrase match**

```sql title=Query theme={null}
SELECT hasPhrase('the quick brown fox jumps', 'quick brown')
```

```response title=Response theme={null}
┌─hasPhrase('the quick brown fox jumps', 'quick brown')─┐
│                                                     1 │
└───────────────────────────────────────────────────────┘
```

**Non-consecutive tokens**

```sql title=Query theme={null}
SELECT hasPhrase('the quick brown fox jumps', 'quick fox')
```

```response title=Response theme={null}
┌─hasPhrase('the quick brown fox jumps', 'quick fox')─┐
│                                                   0 │
└─────────────────────────────────────────────────────┘
```

**Token sequence given as arrays**

```sql title=Query theme={null}
SELECT hasPhrase(['the', 'quick', 'brown', 'fox'], ['quick', 'brown'])
```

```response title=Response theme={null}
┌─hasPhrase(['the', 'quick', 'brown', 'fox'], ['quick', 'brown'])─┐
│                                                               1 │
└─────────────────────────────────────────────────────────────────┘
```

**Phrase spanning two elements**

```sql title=Query theme={null}
SELECT hasPhrase(['the quick', 'brown fox'], ['quick', 'brown'])
```

```response title=Response theme={null}
┌─hasPhrase(['the quick', 'brown fox'], ['quick', 'brown'])─┐
│                                                         1 │
└───────────────────────────────────────────────────────────┘
```

## hasSubsequence

Introduced in: v23.7.0

Checks if a needle is a subsequence of a haystack.
A subsequence of a string is a sequence that can be derived from another string by deleting some or no characters without changing the order of the remaining characters.

**Syntax**

```sql theme={null}
hasSubsequence(haystack, needle)
```

**Arguments**

* `haystack` — String in which to search for the subsequence. [`String`](/docs/reference/data-types/string)
* `needle` — Subsequence to be searched. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if needle is a subsequence of haystack, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Basic subsequence check**

```sql title=Query theme={null}
SELECT hasSubsequence('Hello World', 'HlWrd')
```

```response title=Response theme={null}
┌─hasSubsequence('Hello World', 'HlWrd')─┐
│                                      1 │
└────────────────────────────────────────┘
```

**No subsequence found**

```sql title=Query theme={null}
SELECT hasSubsequence('Hello World', 'xyz')
```

```response title=Response theme={null}
┌─hasSubsequence('Hello World', 'xyz')─┐
│                                    0 │
└──────────────────────────────────────┘
```

## hasSubsequenceCaseInsensitive

Introduced in: v23.7.0

Like [`hasSubsequence`](#hasSubsequence) but searches case-insensitively.

**Syntax**

```sql theme={null}
hasSubsequenceCaseInsensitive(haystack, needle)
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — Subsequence to be searched. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns 1, if needle is a subsequence of haystack, 0 otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT hasSubsequenceCaseInsensitive('garbage', 'ARG');
```

```response title=Response theme={null}
┌─hasSubsequenceCaseInsensitive('garbage', 'ARG')─┐
│                                               1 │
└─────────────────────────────────────────────────┘
```

## hasSubsequenceCaseInsensitiveUTF8

Introduced in: v23.7.0

Like [`hasSubsequenceUTF8`](#hasSubsequenceUTF8) but searches case-insensitively.

**Syntax**

```sql theme={null}
hasSubsequenceCaseInsensitiveUTF8(haystack, needle)
```

**Arguments**

* `haystack` — UTF8-encoded string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — UTF8-encoded subsequence string to be searched. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns 1, if needle is a subsequence of haystack, 0 otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT hasSubsequenceCaseInsensitiveUTF8('ClickHouse - столбцовая система управления базами данных', 'СИСТЕМА');
```

```response title=Response theme={null}
┌─hasSubsequenceCaseInsensitiveUTF8('ClickHouse - столбцовая система управления базами данных', 'СИСТЕМА')─┐
│                                                                                                        1 │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## hasSubsequenceUTF8

Introduced in: v23.7.0

Like [`hasSubsequence`](/docs/reference/functions/regular-functions/string-search-functions#hasSubsequence) but assumes haystack and needle are UTF-8 encoded strings.

**Syntax**

```sql theme={null}
hasSubsequenceUTF8(haystack, needle)
```

**Arguments**

* `haystack` — The string in which to search. [`String`](/docs/reference/data-types/string)
* `needle` — The subsequence to search for. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if `needle` is a subsequence of `haystack`, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT hasSubsequenceUTF8('картошка', 'кошка');
```

```response title=Response theme={null}
┌─hasSubsequenceUTF8('картошка', 'кошка')─┐
│                                       1 │
└─────────────────────────────────────────┘
```

**Non-matching subsequence**

```sql title=Query theme={null}
SELECT hasSubsequenceUTF8('картошка', 'апельсин');
```

```response title=Response theme={null}
┌─hasSubsequenceUTF8('картошка', 'апельсин')─┐
│                                          0 │
└────────────────────────────────────────────┘
```

## hasToken

Introduced in: v20.1.0

> [!NOTE]
>
> `hasToken` has certain pitfalls when used for lookups in text indexes with non-`splitByNonAlpha` tokenizers and/or preprocessor/postprocessor expressions.
> We recommend using `hasAnyTokens` and `hasAllTokens` instead.

Checks if the given token is present in the haystack.

Uses [splitByNonAlpha](/docs/reference/functions/regular-functions/splitting-merging-functions.md#splitByNonAlpha) as tokenizer, i.e. a token is defined as the longest possible sub-sequence of consecutive characters `[0-9A-Za-z_]` (numbers, ASCII characters and underscore).

**Syntax**

```sql theme={null}
hasToken(haystack, token)
```

**Arguments**

* `haystack` — String to be searched. [`String`](/docs/reference/data-types/string)
* `token` — Token to search for. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the token is found, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Token search**

```sql title=Query theme={null}
SELECT hasToken('clickhouse test', 'test')
```

```response title=Response theme={null}
┌─hasToken('clickhouse test', 'test')─┐
│                                   1 │
└─────────────────────────────────────┘
```

## hasTokenCaseInsensitive

Introduced in: v20.1.0

Performs case insensitive lookup of needle in haystack using tokenbf\_v1 index.

> [!NOTE]
>
> This function has certain pitfalls with non-default tokenizers and preprocessor or postprocessor expressions.
> We recommend using [`hasAnyTokens`](#hasAnyTokens) and [`hasAllTokens`](#hasAllTokens) instead.

**Syntax**

```sql theme={null}
hasTokenCaseInsensitive(haystack, needle)
```

**Arguments**

* None.

**Returned value**

**Examples**

## hasTokenCaseInsensitiveOrNull

Introduced in: v23.1.0

Performs case insensitive lookup of needle in haystack using tokenbf\_v1 index. Returns null if needle is ill-formed.

> [!NOTE]
>
> This function has certain pitfalls with non-default tokenizers and preprocessor or postprocessor expressions.
> We recommend using [`hasAnyTokens`](#hasAnyTokens) and [`hasAllTokens`](#hasAllTokens) instead.

**Syntax**

```sql theme={null}
hasTokenCaseInsensitiveOrNull(haystack, needle)
```

**Arguments**

* None.

**Returned value**

**Examples**

## hasTokenOrNull

Introduced in: v20.1.0

Like [`hasToken`](#hasToken) but returns null if token is ill-formed.

**Syntax**

```sql theme={null}
hasTokenOrNull(haystack, token)
```

**Arguments**

* `haystack` — String to be searched. Must be constant. [`String`](/docs/reference/data-types/string)
* `token` — Token to search for. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the token is found, `0` otherwise, null if token is ill-formed. [`Nullable(UInt8)`](/docs/reference/data-types/nullable)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT hasTokenOrNull('apple banana cherry', 'ban ana');
```

```response title=Response theme={null}
┌─hasTokenOrNull('apple banana cherry', 'ban ana')─┐
│                                             ᴺᵁᴸᴸ │
└──────────────────────────────────────────────────┘
```

## highlight

Introduced in: v26.4.0

Highlights occurrences of search terms in a text string by wrapping them with HTML tags.

The function performs ASCII case-insensitive matching. If multiple search terms overlap or are adjacent in the text, the matched regions are merged into a single highlighted span.

**Syntax**

```sql theme={null}
highlight(haystack, needles[, open_tag, close_tag])
```

**Arguments**

* `haystack` — The text to search in. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `needles` — An array of search terms to highlight. [`const Array(String)`](/docs/reference/data-types/array)
* `open_tag` — The opening tag to insert before each match. Default: `<em>`. [`const String`](/docs/reference/data-types/string)
* `close_tag` — The closing tag to insert after each match. Default: `</em>`. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns the input text with matched terms wrapped in the specified tags. [`String`](/docs/reference/data-types/string)

**Examples**

**Basic highlight**

```sql title=Query theme={null}
SELECT highlight('The quick brown fox', ['quick', 'fox'])
```

```response title=Response theme={null}
┌─highlight('The quick brown fox', ['quick', 'fox'])─┐
│ The <em>quick</em> brown <em>fox</em>              │
└────────────────────────────────────────────────────┘
```

**Custom tags**

```sql title=Query theme={null}
SELECT highlight('Hello World', ['hello'], '<b>', '</b>')
```

```response title=Response theme={null}
┌─highlight('Hello World', ['hello'], '<b>', '</b>')─┐
│ <b>Hello</b> World                                 │
└────────────────────────────────────────────────────┘
```

## ilike

Introduced in: v20.6.0

Like [`like`](#like) but searches case-insensitively. Supports the optional `ESCAPE` clause (see `like`).

**Syntax**

```sql theme={null}
ilike(haystack, pattern[, escape_character])
-- haystack ILIKE pattern [ESCAPE 'escape_character']
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `pattern` — LIKE pattern to match against. [`String`](/docs/reference/data-types/string)
* `escape_character` — Optional single-character string to use as the escape character instead of `\`. Default: `\`. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the string matches the LIKE pattern (case-insensitive), otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT ilike('ClickHouse', '%house%');
```

```response title=Response theme={null}
┌─ilike('ClickHouse', '%house%')─┐
│                              1 │
└────────────────────────────────┘
```

## like

Introduced in: v1.1.0

Returns whether string `haystack` matches the `LIKE` expression `pattern`.

A `LIKE` expression can contain normal characters and the following metasymbols:

* `%` indicates an arbitrary number of arbitrary characters (including zero characters).
* `_` indicates a single arbitrary character.
* `\` is for escaping literals `%`, `_` and `\`.

Matching is based on UTF-8, e.g. `_` matches the Unicode code point `¥` which is represented in UTF-8 using two bytes.

If the haystack or the `LIKE` expression are not valid UTF-8, the behavior is undefined.

No automatic Unicode normalization is performed, you can use the `normalizeUTF8*` functions for that.

To match against literal `%`, `_` and `\` (which are `LIKE` metacharacters), prepend them with a backslash: `\%`, `\_` and `\\`.
The backslash loses its special meaning (i.e. is interpreted literally) if it prepends a character different than `%`, `_` or `\`.

> [!NOTE]
>
> ClickHouse requires backslashes in strings [to be quoted as well](/docs/reference/syntax.md#string), so you would actually need to write `\\%`, `\\_` and `\\\\`.

For `LIKE` expressions of the form `%needle%`, the function is as fast as the `position` function.
All other LIKE expressions are internally converted to a regular expression and executed with a performance similar to function `match`.

The optional `ESCAPE` clause specifies a custom escape character (must be a single ASCII character).
When provided, the custom escape character replaces the default backslash for escaping `%` and `_` metacharacters.
The escape character can escape three things: `%` (literal percent), `_` (literal underscore), and itself (literal escape character).
When a custom escape character is used, the backslash has no special meaning and is treated as a literal character.

**Syntax**

```sql theme={null}
like(haystack, pattern[, escape_character])
-- haystack LIKE pattern [ESCAPE 'escape_character']
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `pattern` — `LIKE` pattern to match against. Can contain `%` (matches any number of characters), `_` (matches single character), and `\` for escaping. [`String`](/docs/reference/data-types/string)
* `escape_character` — Optional single-character string to use as the escape character instead of `\`. Default: `\`. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the string matches the `LIKE` pattern, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT like('ClickHouse', '%House');
```

```response title=Response theme={null}
┌─like('ClickHouse', '%House')─┐
│                            1 │
└──────────────────────────────┘
```

**Single character wildcard**

```sql title=Query theme={null}
SELECT like('ClickHouse', 'Click_ouse');
```

```response title=Response theme={null}
┌─like('ClickHouse', 'Click_ouse')─┐
│                                1 │
└──────────────────────────────────┘
```

**Non-matching pattern**

```sql title=Query theme={null}
SELECT like('ClickHouse', '%SQL%');
```

```response title=Response theme={null}
┌─like('ClickHouse', '%SQL%')─┐
│                           0 │
└─────────────────────────────┘
```

**ESCAPE clause**

```sql title=Query theme={null}
SELECT '50%off' LIKE '50#%off' ESCAPE '#';
```

```response title=Response theme={null}
┌─like('50%off', '50#%off', '#')─┐
│                              1 │
└────────────────────────────────┘
```

## locate

Introduced in: v18.16.0

Like [`position`](#position) but with arguments `haystack` and `locate` switched.

> [!NOTE]
>
> The behavior of this function depends on the ClickHouse version:
>
> * in versions \< v24.3, `locate` was an alias of function `position` and accepted arguments `(haystack, needle[, start_pos])`.
> * in versions >= 24.3, `locate` is an individual function (for better compatibility with MySQL) and accepts arguments `(needle, haystack[, start_pos])`.
>   The previous behavior can be restored using setting `function_locate_has_mysql_compatible_argument_order = false`.

**Syntax**

```sql theme={null}
locate(needle, haystack[, start_pos])
```

**Arguments**

* `needle` — Substring to be searched. [`String`](/docs/reference/data-types/string)
* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`Enum`](/docs/reference/data-types/enum)
* `start_pos` — Optional. Position (1-based) in `haystack` at which the search starts. [`UInt`](/docs/reference/data-types/int-uint)

**Returned value**

Returns starting position in bytes and counting from 1, if the substring was found, `0`, if the substring was not found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT locate('ca', 'abcabc')
```

```response title=Response theme={null}
┌─locate('ca', 'abcabc')─┐
│                      3 │
└────────────────────────┘
```

## match

Introduced in: v1.1.0

Checks if a provided string matches the provided regular expression pattern.

This function uses the RE2 regular expression library. Please refer to [re2](https://github.com/google/re2/wiki/Syntax) for supported syntax.

Matching works under UTF-8 assumptions, e.g. `¥` uses two bytes internally but matching treats it as a single codepoint.
The regular expression must not contain NULL bytes.
If the haystack or the pattern are not valid UTF-8, the behavior is undefined.

Unlike re2's default behavior, `.` matches line breaks. To disable this, prepend the pattern with `(?-s)`.

The pattern is not anchored. To match the entire string, anchor the pattern yourself using `^` and `$`.

If you just want to search for substrings, you can use functions [`like`](#like) or [`position`](#position) instead, which work much faster than this function.

Alternative operator syntax: `haystack REGEXP pattern` or `haystack ~ pattern` (PostgreSQL-style).

**Syntax**

```sql theme={null}
match(haystack, pattern)
```

**Aliases**: `REGEXP_MATCHES`, `REGEXP_LIKE`

**Arguments**

* `haystack` — String in which the pattern is searched. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression pattern. Can be a constant or come from a column. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the pattern matches, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Basic pattern matching**

```sql title=Query theme={null}
SELECT match('Hello World', 'Hello.*')
```

```response title=Response theme={null}
┌─match('Hello World', 'Hello.*')─┐
│                               1 │
└─────────────────────────────────┘
```

**Pattern not matching**

```sql title=Query theme={null}
SELECT match('Hello World', 'goodbye.*')
```

```response title=Response theme={null}
┌─match('Hello World', 'goodbye.*')─┐
│                                 0 │
└───────────────────────────────────┘
```

**Matching a substring**

```sql title=Query theme={null}
SELECT match('abcde', 'b.*d'), match('abcde', '^b.*d$')
```

```response title=Response theme={null}
┌─match('abcde', 'b.*d')─┬─match('abcde', '^b.*d$')─┐
│                      1 │                        0 │
└────────────────────────┴──────────────────────────┘
```

## matchCaseInsensitive

Introduced in: v26.8.0

Similar to [`match`](#match) but matches case-insensitively.

This function uses the RE2 regular expression library. Please refer to [re2](https://github.com/google/re2/wiki/Syntax) for supported syntax.

Alternative operator syntax: `haystack ~* pattern` (PostgreSQL-style).

**Syntax**

```sql theme={null}
matchCaseInsensitive(haystack, pattern)
-- haystack ~* pattern
```

**Arguments**

* `haystack` — String in which the pattern is searched. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression pattern. Can be a constant or come from a column. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the pattern matches case-insensitively, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT matchCaseInsensitive('Hello World', 'hello.*'), 'Hello World' ~* 'HELLO.*'
```

```response title=Response theme={null}
┌─matchCaseInsensitive('Hello World', 'hello.*')─┬─matchCaseInsensitive('Hello World', 'HELLO.*')─┐
│                                              1 │                                              1 │
└────────────────────────────────────────────────┴────────────────────────────────────────────────┘
```

## multiFuzzyMatchAllIndices

Introduced in: v20.1.0

Like [`multiFuzzyMatchAny`](#multiFuzzyMatchAny) but returns the array of all indices in any order that match the haystack within a constant [edit distance](https://en.wikipedia.org/wiki/Edit_distance).

**Syntax**

```sql theme={null}
multiFuzzyMatchAllIndices(haystack, distance, [pattern1, pattern2, ..., patternN])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `distance` — The maximum edit distance for fuzzy matching. [`UInt8`](/docs/reference/data-types/int-uint)
* `pattern` — Array of patterns to match against. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of all indices (starting from 1) that match the haystack within the specified edit distance in any order. Returns an empty array if no matches are found. [`Array(UInt64)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiFuzzyMatchAllIndices('ClickHouse', 2, ['ClickHouse', 'ClckHouse', 'ClickHose', 'House']);
```

```response title=Response theme={null}
┌─multiFuzzyMatchAllIndices('ClickHouse', 2, ['ClickHouse', 'ClckHouse', 'ClickHose', 'House'])─┐
│ [3,1,4,2]                                                                                     │
└───────────────────────────────────────────────────────────────────────────────────────────────┘
```

## multiFuzzyMatchAny

Introduced in: v20.1.0

Like [`multiMatchAny`](#multiMatchAny) but returns 1 if any pattern matches the haystack within a constant [edit distance](https://en.wikipedia.org/wiki/Edit_distance).
This function relies on the experimental feature of [hyperscan](https://intel.github.io/hyperscan/dev-reference/compilation.html#approximate-matching) library, and can be slow for some edge cases.
The performance depends on the edit distance value and patterns used, but it's always more expensive compared to non-fuzzy variants.

> [!NOTE]
>
> `multiFuzzyMatch*()` function family do not support UTF-8 regular expressions (it treats them as a sequence of bytes) due to restrictions of hyperscan.

**Syntax**

```sql theme={null}
multiFuzzyMatchAny(haystack, distance, [pattern1, pattern2, ..., patternN])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `distance` — The maximum edit distance for fuzzy matching. [`UInt8`](/docs/reference/data-types/int-uint)
* `pattern` — Optional. An array of patterns to match against. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns `1` if any pattern matches the haystack within the specified edit distance, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiFuzzyMatchAny('ClickHouse', 2, ['ClickHouse', 'ClckHouse', 'ClickHose']);
```

```response title=Response theme={null}
┌─multiFuzzyMatchAny('ClickHouse', 2, ['ClickHouse', 'ClckHouse', 'ClickHose'])─┐
│                                                                             1 │
└───────────────────────────────────────────────────────────────────────────────┘
```

## multiFuzzyMatchAnyIndex

Introduced in: v20.1.0

Like [`multiFuzzyMatchAny`](#multiFuzzyMatchAny) but returns any index that matches the haystack within a constant [edit distance](https://en.wikipedia.org/wiki/Edit_distance).

**Syntax**

```sql theme={null}
multiFuzzyMatchAnyIndex(haystack, distance, [pattern1, pattern2, ..., patternn])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `distance` — The maximum edit distance for fuzzy matching. [`UInt8`](/docs/reference/data-types/int-uint)
* `pattern` — Array of patterns to match against. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the index (starting from 1) of any pattern that matches the haystack within the specified edit distance, otherwise `0`. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiFuzzyMatchAnyIndex('ClickHouse', 2, ['ClckHouse', 'ClickHose', 'ClickHouse']);
```

```response title=Response theme={null}
┌─multiFuzzyMatchAnyIndex('ClickHouse', 2, ['ClckHouse', 'ClickHose', 'ClickHouse'])─┐
│                                                                                  2 │
└────────────────────────────────────────────────────────────────────────────────────┘
```

## multiMatchAllIndices

Introduced in: v20.1.0

Like [`multiMatchAny`](#multiMatchAny) but returns the array of all indices that match the haystack in any order.

**Syntax**

```sql theme={null}
multiMatchAllIndices(haystack, [pattern1, pattern2, ..., patternn])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expressions to match against. [`String`](/docs/reference/data-types/string)

**Returned value**

Array of all indices (starting from 1) that match the haystack in any order. Returns an empty array if no matches are found. [`Array(UInt64)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiMatchAllIndices('ClickHouse', ['[0-9]', 'House', 'Click', 'ouse']);
```

```response title=Response theme={null}
┌─multiMatchAllIndices('ClickHouse', ['[0-9]', 'House', 'Click', 'ouse'])─┐
│ [3,2,4]                                                                 │
└─────────────────────────────────────────────────────────────────────────┘
```

## multiMatchAny

Introduced in: v20.1.0

Check if at least one of multiple regular expression patterns matches a haystack.

If you only want to search multiple substrings in a string, you can use function [`multiSearchAny`](#multiSearchAny) instead - it works much faster than this function.

**Syntax**

```sql theme={null}
multiMatchAny(haystack, pattern1[, pattern2, ...])
```

**Arguments**

* `haystack` — String in which patterns are searched. [`String`](/docs/reference/data-types/string)
* `pattern1[, pattern2, ...]` — An array of one or more regular expression patterns. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns `1` if any pattern matches, `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Multiple pattern matching**

```sql title=Query theme={null}
SELECT multiMatchAny('Hello World', ['Hello.*', 'foo.*'])
```

```response title=Response theme={null}
┌─multiMatchAny('Hello World', ['Hello.*', 'foo.*'])─┐
│                                                  1 │
└────────────────────────────────────────────────────┘
```

**No patterns match**

```sql title=Query theme={null}
SELECT multiMatchAny('Hello World', ['goodbye.*', 'foo.*'])
```

```response title=Response theme={null}
┌─multiMatchAny('Hello World', ['goodbye.*', 'foo.*'])─┐
│                                                    0 │
└──────────────────────────────────────────────────────┘
```

## multiMatchAnyIndex

Introduced in: v20.1.0

Like [`multiMatchAny`](#multiMatchAny) but returns any index that matches the haystack.

**Syntax**

```sql theme={null}
multiMatchAnyIndex(haystack, [pattern1, pattern2, ..., patternn])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expressions to match against. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the index (starting from 1) of the first pattern that matches, or 0 if no match is found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiMatchAnyIndex('ClickHouse', ['[0-9]', 'House', 'Click']);
```

```response title=Response theme={null}
┌─multiMatchAnyIndex('ClickHouse', ['[0-9]', 'House', 'Click'])─┐
│                                                             3 │
└───────────────────────────────────────────────────────────────┘
```

## multiSearchAllPositions

Introduced in: v20.1.0

Like [`position`](#position) but returns an array of positions (in bytes, starting at 1) for multiple `needle` substrings in a `haystack` string.

All `multiSearch*()` functions only support up to 2^8 needles.

**Syntax**

```sql theme={null}
multiSearchAllPositions(haystack, needle1[, needle2, ...])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle1[, needle2, ...]` — An array of one or more substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns array of the starting position in bytes and counting from 1, if the substring was found, `0`, if the substring was not found. [`Array(UInt64)`](/docs/reference/data-types/array)

**Examples**

**Multiple needle search**

```sql title=Query theme={null}
SELECT multiSearchAllPositions('Hello, World!', ['hello', '!', 'world'])
```

```response title=Response theme={null}
┌─multiSearchAllPositions('Hello, World!', ['hello', '!', 'world'])─┐
│ [0,13,0]                                                          │
└───────────────────────────────────────────────────────────────────┘
```

## multiSearchAllPositionsCaseInsensitive

Introduced in: v20.1.0

Like [`multiSearchAllPositions`](#multiSearchAllPositions) but ignores case.

**Syntax**

```sql theme={null}
multiSearchAllPositionsCaseInsensitive(haystack, needle1[, needle2, ...])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle1[, needle2, ...]` — An array of one or more substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns array of the starting position in bytes and counting from 1 (if the substring was found), `0` if the substring was not found. [`Array(UInt64)`](/docs/reference/data-types/array)

**Examples**

**Case insensitive multi-search**

```sql title=Query theme={null}
SELECT multiSearchAllPositionsCaseInsensitive('ClickHouse',['c','h'])
```

```response title=Response theme={null}
┌─multiSearchAllPositionsCaseInsensitive('ClickHouse', ['c', 'h'])─┐
│ [1,6]                                                            │
└──────────────────────────────────────────────────────────────────┘
```

## multiSearchAllPositionsCaseInsensitiveUTF8

Introduced in: v20.1.0

Like [`multiSearchAllPositionsUTF8`](#multiSearchAllPositionsUTF8) but ignores case.

**Syntax**

```sql theme={null}
multiSearchAllPositionsCaseInsensitiveUTF8(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — UTF-8 encoded string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — UTF-8 encoded substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Array of the starting position in bytes and counting from 1 (if the substring was found). Returns 0 if the substring was not found. [`Array`](/docs/reference/data-types/array)

**Examples**

**Case-insensitive UTF-8 search**

```sql title=Query theme={null}
SELECT multiSearchAllPositionsCaseInsensitiveUTF8('Здравствуй, мир!', ['здравствуй', 'МИР']);
```

```response title=Response theme={null}
┌─multiSearchAllPositionsCaseInsensitiveUTF8('Здравствуй, мир!', ['здравствуй', 'МИР'])─┐
│ [1,13]                                                                                │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

## multiSearchAllPositionsUTF8

Introduced in: v20.1.0

Like [`multiSearchAllPositions`](#multiSearchAllPositions) but assumes `haystack` and the `needle` substrings are UTF-8 encoded strings.

**Syntax**

```sql theme={null}
multiSearchAllPositionsUTF8(haystack, needle1[, needle2, ...])
```

**Arguments**

* `haystack` — UTF-8 encoded string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle1[, needle2, ...]` — An array of UTF-8 encoded substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns array of the starting position in bytes and counting from 1 (if the substring was found), `0` if the substring was not found. [`Array`](/docs/reference/data-types/array)

**Examples**

**UTF-8 multi-search**

```sql title=Query theme={null}
SELECT multiSearchAllPositionsUTF8('ClickHouse',['C','H'])
```

```response title=Response theme={null}
┌─multiSearchAllPositionsUTF8('ClickHouse', ['C', 'H'])─┐
│ [1,6]                                                 │
└───────────────────────────────────────────────────────┘
```

## multiSearchAny

Introduced in: v20.1.0

Checks if at least one of a number of needle strings matches the haystack string.

Functions [`multiSearchAnyCaseInsensitive`](#multiSearchAnyCaseInsensitive), [`multiSearchAnyUTF8`](#multiSearchAnyUTF8) and [`multiSearchAnyCaseInsensitiveUTF8`](#multiSearchAnyCaseInsensitiveUTF8) provide case-insensitive and/or UTF-8 variants of this function.

**Syntax**

```sql theme={null}
multiSearchAny(haystack, needle1[, needle2, ...])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle1[, needle2, ...]` — An array of substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns `1`, if there was at least one match, otherwise `0`, if there was not at least one match. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Any match search**

```sql title=Query theme={null}
SELECT multiSearchAny('ClickHouse',['C','H'])
```

```response title=Response theme={null}
┌─multiSearchAny('ClickHouse', ['C', 'H'])─┐
│                                        1 │
└──────────────────────────────────────────┘
```

## multiSearchAnyCaseInsensitive

Introduced in: v20.1.0

Like [multiSearchAny](#multiSearchAny) but ignores case.

**Syntax**

```sql theme={null}
multiSearchAnyCaseInsensitive(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — Substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns `1`, if there was at least one case-insensitive match, otherwise `0`, if there was not at least one case-insensitive match. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Case insensitive search**

```sql title=Query theme={null}
SELECT multiSearchAnyCaseInsensitive('ClickHouse',['c','h'])
```

```response title=Response theme={null}
┌─multiSearchAnyCaseInsensitive('ClickHouse', ['c', 'h'])─┐
│                                                       1 │
└─────────────────────────────────────────────────────────┘
```

## multiSearchAnyCaseInsensitiveUTF8

Introduced in: v20.1.0

Like [multiSearchAnyUTF8](#multiSearchAnyUTF8) but ignores case.

**Syntax**

```sql theme={null}
multiSearchAnyCaseInsensitiveUTF8(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — UTF-8 string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — UTF-8 substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns `1`, if there was at least one case-insensitive match, otherwise `0`, if there was not at least one case-insensitive match. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Given a UTF-8 string 'Здравствуйте', check if character 'з' (lowercase) is present**

```sql title=Query theme={null}
SELECT multiSearchAnyCaseInsensitiveUTF8('Здравствуйте',['з'])
```

```response title=Response theme={null}
┌─multiSearchAnyCaseInsensitiveUTF8('Здравствуйте', ['з'])─┐
│                                                        1 │
└──────────────────────────────────────────────────────────┘
```

## multiSearchAnyUTF8

Introduced in: v20.1.0

Like [multiSearchAny](#multiSearchAny) but assumes `haystack` and the `needle` substrings are UTF-8 encoded strings.

**Syntax**

```sql theme={null}
multiSearchAnyUTF8(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — UTF-8 string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — UTF-8 substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns `1`, if there was at least one match, otherwise `0`, if there was not at least one match. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Given '你好，世界' ('Hello, world') as a UTF-8 string, check if there are any 你 or 界 characters in the string**

```sql title=Query theme={null}
SELECT multiSearchAnyUTF8('你好，世界', ['你', '界']) AS result
```

```response title=Response theme={null}
┌─result─┐
│      1 │
└────────┘
```

## multiSearchFirstIndex

Introduced in: v20.1.0

Searches for multiple needle strings in a haystack string (case-sensitive) and returns the 1-based index of the first needle found.

**Syntax**

```sql theme={null}
multiSearchFirstIndex(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — The string to search in. [`String`](/docs/reference/data-types/string)
* `needles` — Array of strings to search for. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the 1-based index (position in the needles array) of the first needle found in the haystack. Returns 0 if no needles are found. The search is case-sensitive. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiSearchFirstIndex('ClickHouse Database', ['Click', 'Database', 'Server']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndex('ClickHouse Database', ['Click', 'Database', 'Server'])─┐
│                                                                             1 │
└───────────────────────────────────────────────────────────────────────────────┘
```

**Case-sensitive behavior**

```sql title=Query theme={null}
SELECT multiSearchFirstIndex('ClickHouse Database', ['CLICK', 'Database', 'Server']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndex('ClickHouse Database', ['CLICK', 'Database', 'Server'])─┐
│                                                                             2 │
└───────────────────────────────────────────────────────────────────────────────┘
```

**No match found**

```sql title=Query theme={null}
SELECT multiSearchFirstIndex('Hello World', ['goodbye', 'test']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndex('Hello World', ['goodbye', 'test'])─┐
│                                                         0 │
└───────────────────────────────────────────────────────────┘
```

## multiSearchFirstIndexCaseInsensitive

Introduced in: v20.1.0

Returns the index `i` (starting from 1) of the leftmost found needle\_i in the string `haystack` and 0 otherwise.
Ignores case.

**Syntax**

```sql theme={null}
multiSearchFirstIndexCaseInsensitive(haystack, [needle1, needle2, ..., needleN]
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — Substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the index (starting from 1) of the leftmost found needle. Otherwise `0`, if there was no match. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiSearchFirstIndexCaseInsensitive('hElLo WoRlD', ['World', 'Hello']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndexCaseInsensitive('hElLo WoRlD', ['World', 'Hello'])─┐
│                                                                       1 │
└─────────────────────────────────────────────────────────────────────────┘
```

## multiSearchFirstIndexCaseInsensitiveUTF8

Introduced in: v20.1.0

Searches for multiple needle strings in a haystack string, case-insensitively with UTF-8 encoding support, and returns the 1-based index of the first needle found.

**Syntax**

```sql theme={null}
multiSearchFirstIndexCaseInsensitiveUTF8(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — The string to search in. [`String`](/docs/reference/data-types/string)
* `needles` — Array of strings to search for. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the 1-based index (position in the needles array) of the first needle found in the haystack. Returns 0 if no needles are found. The search is case-insensitive and respects UTF-8 character encoding. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiSearchFirstIndexCaseInsensitiveUTF8('ClickHouse Database', ['CLICK', 'data', 'server']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndexCaseInsensitiveUTF8('ClickHouse Database', ['CLICK', 'data', 'server'])─┐
│                                                                                            1 │
└──────────────────────────────────────────────────────────────────────────────────────────────┘
```

**UTF-8 case handling**

```sql title=Query theme={null}
SELECT multiSearchFirstIndexCaseInsensitiveUTF8('Привет Мир', ['мир', 'ПРИВЕТ']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndexCaseInsensitiveUTF8('Привет Мир', ['мир', 'ПРИВЕТ'])─┐
│                                                                         1 │
└───────────────────────────────────────────────────────────────────────────┘
```

**No match found**

```sql title=Query theme={null}
SELECT multiSearchFirstIndexCaseInsensitiveUTF8('Hello World', ['goodbye', 'test']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndexCaseInsensitiveUTF8('Hello World', ['goodbye', 'test'])─┐
│                                                                            0 │
└──────────────────────────────────────────────────────────────────────────────┘
```

## multiSearchFirstIndexUTF8

Introduced in: v20.1.0

Returns the index `i` (starting from 1) of the leftmost found needle\_i in the string `haystack` and 0 otherwise.
Assumes `haystack` and `needle` are UTF-8 encoded strings.

**Syntax**

```sql theme={null}
multiSearchFirstIndexUTF8(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — UTF-8 string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — Array of UTF-8 substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the index (starting from 1) of the leftmost found needle. Otherwise 0, if there was no match. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT multiSearchFirstIndexUTF8('Здравствуйте мир', ['мир', 'здравствуйте']);
```

```response title=Response theme={null}
┌─multiSearchFirstIndexUTF8('Здравствуйте мир', ['мир', 'здравствуйте'])─┐
│                                                                      1 │
└────────────────────────────────────────────────────────────────────────┘
```

## multiSearchFirstPosition

Introduced in: v20.1.0

Like [`position`](#position) but returns the leftmost offset in a `haystack` string which matches any of multiple `needle` strings.

Functions [`multiSearchFirstPositionCaseInsensitive`](#multiSearchFirstPositionCaseInsensitive), [`multiSearchFirstPositionUTF8`](#multiSearchFirstPositionUTF8) and [`multiSearchFirstPositionCaseInsensitiveUTF8`](#multiSearchFirstPositionCaseInsensitiveUTF8) provide case-insensitive and/or UTF-8 variants of this function.

**Syntax**

```sql theme={null}
multiSearchFirstPosition(haystack, needle1[, needle2, ...])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle1[, needle2, ...]` — An array of one or more substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the leftmost offset in a `haystack` string which matches any of multiple `needle` strings, otherwise `0`, if there was no match. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**First position search**

```sql title=Query theme={null}
SELECT multiSearchFirstPosition('Hello World',['llo', 'Wor', 'ld'])
```

```response title=Response theme={null}
┌─multiSearchFirstPosition('Hello World', ['llo', 'Wor', 'ld'])─┐
│                                                             3 │
└───────────────────────────────────────────────────────────────┘
```

## multiSearchFirstPositionCaseInsensitive

Introduced in: v20.1.0

Like [multiSearchFirstPosition](#multiSearchFirstPosition) but ignores case.

**Syntax**

```sql theme={null}
multiSearchFirstPositionCaseInsensitive(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — Array of substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the leftmost offset in a `haystack` string which matches any of multiple `needle` strings. Returns `0`, if there was no match. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Case insensitive first position**

```sql title=Query theme={null}
SELECT multiSearchFirstPositionCaseInsensitive('HELLO WORLD',['wor', 'ld', 'ello'])
```

```response title=Response theme={null}
┌─multiSearchFirstPositionCaseInsensitive('HELLO WORLD', ['wor', 'ld', 'ello'])─┐
│                                                                             2 │
└───────────────────────────────────────────────────────────────────────────────┘
```

## multiSearchFirstPositionCaseInsensitiveUTF8

Introduced in: v20.1.0

Like [multiSearchFirstPosition](#multiSearchFirstPosition) but assumes `haystack` and `needle` to be UTF-8 strings and ignores case.

**Syntax**

```sql theme={null}
multiSearchFirstPositionCaseInsensitiveUTF8(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — UTF-8 string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — Array of UTF-8 substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Returns the leftmost offset in a `haystack` string which matches any of multiple `needle` strings, ignoring case. Returns `0`, if there was no match. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Find the leftmost offset in UTF-8 string 'Здравствуй, мир' ('Hello, world') which matches any of the given needles**

```sql title=Query theme={null}
SELECT multiSearchFirstPositionCaseInsensitiveUTF8('Здравствуй, мир', ['МИР', 'вст', 'Здра'])
```

```response title=Response theme={null}
┌─multiSearchFirstPositionCaseInsensitiveUTF8('Здравствуй, мир', ['МИР', 'вст', 'Здра'])─┐
│                                                                                      1 │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

## multiSearchFirstPositionUTF8

Introduced in: v20.1.0

Like [multiSearchFirstPosition](#multiSearchFirstPosition) but assumes `haystack` and `needle` to be UTF-8 strings.

**Syntax**

```sql theme={null}
multiSearchFirstPositionUTF8(haystack, [needle1, needle2, ..., needleN])
```

**Arguments**

* `haystack` — UTF-8 string in which the search is performed. [`String`](/docs/reference/data-types/string)
* `needle` — Array of UTF-8 substrings to be searched. [`Array(String)`](/docs/reference/data-types/array)

**Returned value**

Leftmost offset in a `haystack` string which matches any of multiple `needle` strings. Returns `0`, if there was no match. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Find the leftmost offset in UTF-8 string 'Здравствуй, мир' ('Hello, world') which matches any of the given needles**

```sql title=Query theme={null}
SELECT multiSearchFirstPositionUTF8('Здравствуй, мир',['мир', 'вст', 'авст'])
```

```response title=Response theme={null}
┌─multiSearchFirstPositionUTF8('Здравствуй, мир', ['мир', 'вст', 'авст'])─┐
│                                                                       4 │
└─────────────────────────────────────────────────────────────────────────┘
```

## ngramDistance

Introduced in: v20.1.0

Calculates the 4-gram distance between two strings.
For this, it counts the symmetric difference between two multisets of 4-grams and normalizes it by the sum of their cardinalities.
The smaller the returned value, the more similar the strings are.

For case-insensitive search or/and in UTF8 format use functions [`ngramDistanceCaseInsensitive`](#ngramDistanceCaseInsensitive), [`ngramDistanceUTF8`](#ngramDistanceUTF8), [`ngramDistanceCaseInsensitiveUTF8`](#ngramDistanceCaseInsensitiveUTF8).

**Syntax**

```sql theme={null}
ngramDistance(haystack, needle)
```

**Arguments**

* `haystack` — String for comparison. [`String`](/docs/reference/data-types/string)
* `needle` — String for comparison. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns a Float32 number between `0` and `1`. The smaller the returned value, the more similar the strings are. [`Float32`](/docs/reference/data-types/float)

**Examples**

**Calculate 4-gram distance**

```sql title=Query theme={null}
SELECT ngramDistance('ClickHouse', 'ClickHouses')
```

```response title=Response theme={null}
┌─ngramDistance('ClickHouse', 'ClickHouses')─┐
│                                 0.06666667 │
└────────────────────────────────────────────┘
```

## ngramDistanceCaseInsensitive

Introduced in: v20.1.0

Provides a case-insensitive variant of [`ngramDistance`](#ngramDistance).
Calculates the 4-gram distance between two strings, ignoring case.
The smaller the returned value, the more similar the strings are.

**Syntax**

```sql theme={null}
ngramDistanceCaseInsensitive(haystack, needle)
```

**Arguments**

* `haystack` — First comparison string. [`String`](/docs/reference/data-types/string)
* `needle` — Second comparison string. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns a Float32 number between `0` and `1`. [`Float32`](/docs/reference/data-types/float)

**Examples**

**Case-insensitive 4-gram distance**

```sql title=Query theme={null}
SELECT ngramDistanceCaseInsensitive('ClickHouse','clickhouse')
```

```response title=Response theme={null}
┌─ngramDistanceCaseInsensitive('ClickHouse', 'clickhouse')─┐
│                                                        0 │
└──────────────────────────────────────────────────────────┘
```

## ngramDistanceCaseInsensitiveUTF8

Introduced in: v20.1.0

Provides a case-insensitive UTF-8 variant of [`ngramDistance`](#ngramDistance).
Assumes that `needle` and `haystack` strings are UTF-8 encoded strings and ignores case.
Calculates the 3-gram distance between two UTF-8 strings, ignoring case.
The smaller the returned value, the more similar the strings are.

**Syntax**

```sql theme={null}
ngramDistanceCaseInsensitiveUTF8(haystack, needle)
```

**Arguments**

* `haystack` — First UTF-8 encoded comparison string. [`String`](/docs/reference/data-types/string)
* `needle` — Second UTF-8 encoded comparison string. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns a Float32 number between `0` and `1`. [`Float32`](/docs/reference/data-types/float)

**Examples**

**Case-insensitive UTF-8 3-gram distance**

```sql title=Query theme={null}
SELECT ngramDistanceCaseInsensitiveUTF8('abcde','CDE')
```

```response title=Response theme={null}
┌─ngramDistanceCaseInsensitiveUTF8('abcde', 'CDE')─┐
│                                              0.5 │
└──────────────────────────────────────────────────┘
```

## ngramDistanceUTF8

Introduced in: v20.1.0

Provides a UTF-8 variant of [`ngramDistance`](#ngramDistance).
Assumes that `needle` and `haystack` strings are UTF-8 encoded strings.
Calculates the 3-gram distance between two UTF-8 strings.
The smaller the returned value, the more similar the strings are.

**Syntax**

```sql theme={null}
ngramDistanceUTF8(haystack, needle)
```

**Arguments**

* `haystack` — First UTF-8 encoded comparison string. [`String`](/docs/reference/data-types/string)
* `needle` — Second UTF-8 encoded comparison string. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns a Float32 number between `0` and `1`. [`Float32`](/docs/reference/data-types/float)

**Examples**

**UTF-8 3-gram distance**

```sql title=Query theme={null}
SELECT ngramDistanceUTF8('abcde','cde')
```

```response title=Response theme={null}
┌─ngramDistanceUTF8('abcde', 'cde')─┐
│                               0.5 │
└───────────────────────────────────┘
```

## ngramSearch

Introduced in: v20.1.0

Checks if the 4-gram distance between two strings is less than or equal to a given threshold.

For case-insensitive search or/and in UTF8 format use functions `ngramSearchCaseInsensitive`, `ngramSearchUTF8`, `ngramSearchCaseInsensitiveUTF8`.

**Syntax**

```sql theme={null}
ngramSearch(haystack, needle)
```

**Arguments**

* `haystack` — String for comparison. [`String`](/docs/reference/data-types/string)
* `needle` — String for comparison. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the 4-gram distance between the strings is less than or equal to a threshold (`1.0` by default), `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Search using 4-grams**

```sql title=Query theme={null}
SELECT ngramSearch('ClickHouse', 'Click')
```

```response title=Response theme={null}
┌─ngramSearch('ClickHouse', 'Click')─┐
│                                  1 │
└────────────────────────────────────┘
```

## ngramSearchCaseInsensitive

Introduced in: v20.1.0

Provides a case-insensitive variant of [`ngramSearch`](#ngramSearch).
Calculates the non-symmetric difference between a needle string and a haystack string, i.e. the number of n-grams from the needle minus the common number of n-grams normalized by the number of needle n-grams.
Checks if the 4-gram distance between two strings is less than or equal to a given threshold, ignoring case.

**Syntax**

```sql theme={null}
ngramSearchCaseInsensitive(haystack, needle)
```

**Arguments**

* `haystack` — String for comparison. [`String`](/docs/reference/data-types/string)
* `needle` — String for comparison. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the 4-gram distance between the strings is less than or equal to a threshold (`1.0` by default), `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Case-insensitive search using 4-grams**

```sql title=Query theme={null}
SELECT ngramSearchCaseInsensitive('Hello World','hello')
```

```response title=Response theme={null}
┌─ngramSearchCaseInsensitive('Hello World', 'hello')─┐
│                                                  1 │
└────────────────────────────────────────────────────┘
```

## ngramSearchCaseInsensitiveUTF8

Introduced in: v20.1.0

Provides a case-insensitive UTF-8 variant of [`ngramSearch`](#ngramSearch).
Assumes `haystack` and `needle` to be UTF-8 strings and ignores case.
Checks if the 3-gram distance between two UTF-8 strings is less than or equal to a given threshold, ignoring case.

**Syntax**

```sql theme={null}
ngramSearchCaseInsensitiveUTF8(haystack, needle)
```

**Arguments**

* `haystack` — UTF-8 string for comparison. [`String`](/docs/reference/data-types/string)
* `needle` — UTF-8 string for comparison. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the 3-gram distance between the strings is less than or equal to a threshold (`1.0` by default), `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Case-insensitive UTF-8 search using 3-grams**

```sql title=Query theme={null}
SELECT ngramSearchCaseInsensitiveUTF8('абвГДЕёжз', 'АбвгдЕЁжз')
```

```response title=Response theme={null}
┌─ngramSearchCaseInsensitiveUTF8('абвГДЕёжз', 'АбвгдЕЁжз')─┐
│                                               0.57142854 │
└──────────────────────────────────────────────────────────┘
```

## ngramSearchUTF8

Introduced in: v20.1.0

Provides a UTF-8 variant of `ngramSearch`.
Assumes `haystack` and `needle` to be UTF-8 strings.
Checks if the 3-gram distance between two UTF-8 strings is less than or equal to a given threshold.

**Syntax**

```sql theme={null}
ngramSearchUTF8(haystack, needle)
```

**Arguments**

* `haystack` — UTF-8 string for comparison. [`String`](/docs/reference/data-types/string)
* `needle` — UTF-8 string for comparison. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the 3-gram distance between the strings is less than or equal to a threshold (`1.0` by default), `0` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**UTF-8 search using 3-grams**

```sql title=Query theme={null}
SELECT ngramSearchUTF8('абвгдеёжз', 'гдеёзд')
```

```response title=Response theme={null}
┌─ngramSearchUTF8('абвгдеёжз', 'гдеёзд')─┐
│                                    0.5 │
└────────────────────────────────────────┘
```

## notILike

Introduced in: v20.6.0

Checks whether a string does not match a pattern, case-insensitive. The pattern can contain special characters `%` and `_` for SQL LIKE matching. Supports the optional `ESCAPE` clause (see `like`).

**Syntax**

```sql theme={null}
notILike(haystack, pattern[, escape_character])
-- haystack NOT ILIKE pattern [ESCAPE 'escape_character']
```

**Arguments**

* `haystack` — The input string to search in. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `pattern` — The SQL LIKE pattern to match against. `%` matches any number of characters (including zero), `_` matches exactly one character. [`String`](/docs/reference/data-types/string)
* `escape_character` — Optional single-character string to use as the escape character instead of `\`. Default: `\`. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the string does not match the pattern (case-insensitive), otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT notILike('ClickHouse', '%house%');
```

```response title=Response theme={null}
┌─notILike('ClickHouse', '%house%')─┐
│                                 0 │
└───────────────────────────────────┘
```

## notLike

Introduced in: v1.1.0

Similar to [`like`](#like) but negates the result. Supports the optional `ESCAPE` clause (see `like`).

**Syntax**

```sql theme={null}
notLike(haystack, pattern[, escape_character])
-- haystack NOT LIKE pattern [ESCAPE 'escape_character']
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `pattern` — LIKE pattern to match against. [`String`](/docs/reference/data-types/string)
* `escape_character` — Optional single-character string to use as the escape character instead of `\`. Default: `\`. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the string does not match the `LIKE` pattern, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT notLike('ClickHouse', '%House%');
```

```response title=Response theme={null}
┌─notLike('ClickHouse', '%House%')─┐
│                                0 │
└──────────────────────────────────┘
```

**Non-matching pattern**

```sql title=Query theme={null}
SELECT notLike('ClickHouse', '%SQL%');
```

```response title=Response theme={null}
┌─notLike('ClickHouse', '%SQL%')─┐
│                              1 │
└────────────────────────────────┘
```

## notMatch

Introduced in: v26.8.0

Similar to [`match`](#match) but negates the result: checks that the string does not match the regular expression pattern.

This function uses the RE2 regular expression library. Please refer to [re2](https://github.com/google/re2/wiki/Syntax) for supported syntax.

Alternative operator syntax: `haystack !~ pattern` (PostgreSQL-style).

**Syntax**

```sql theme={null}
notMatch(haystack, pattern)
-- haystack !~ pattern
```

**Arguments**

* `haystack` — String in which the pattern is searched. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression pattern. Can be a constant or come from a column. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `0` if the pattern matches, `1` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT notMatch('Hello World', 'Hello.*'), 'Hello World' !~ 'goodbye.*'
```

```response title=Response theme={null}
┌─notMatch('Hello World', 'Hello.*')─┬─notMatch('Hello World', 'goodbye.*')─┐
│                                  0 │                                    1 │
└────────────────────────────────────┴──────────────────────────────────────┘
```

## notMatchCaseInsensitive

Introduced in: v26.8.0

Similar to [`matchCaseInsensitive`](#matchCaseInsensitive) but negates the result: checks that the string does not match the regular expression pattern case-insensitively.

This function uses the RE2 regular expression library. Please refer to [re2](https://github.com/google/re2/wiki/Syntax) for supported syntax.

Alternative operator syntax: `haystack !~* pattern` (PostgreSQL-style).

**Syntax**

```sql theme={null}
notMatchCaseInsensitive(haystack, pattern)
-- haystack !~* pattern
```

**Arguments**

* `haystack` — String in which the pattern is searched. [`String`](/docs/reference/data-types/string)
* `pattern` — Regular expression pattern. Can be a constant or come from a column. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `0` if the pattern matches case-insensitively, `1` otherwise. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT notMatchCaseInsensitive('Hello World', 'hello.*'), 'Hello World' !~* 'GOODBYE.*'
```

```response title=Response theme={null}
┌─notMatchCaseInsensitive('Hello World', 'hello.*')─┬─notMatchCaseInsensitive('Hello World', 'GOODBYE.*')─┐
│                                                 0 │                                                   1 │
└───────────────────────────────────────────────────┴─────────────────────────────────────────────────────┘
```

## notSimilarTo

Introduced in: v26.10.0

Similar to [`similarTo`](#similarTo) but negates the result.

Like `similarTo`, it accepts an optional `ESCAPE` clause specifying a custom escape character (a
single ASCII character) that replaces the default backslash. See [`similarTo`](#similarTo) for the
pattern grammar and the escaping rules.

**Syntax**

```sql theme={null}
notSimilarTo(haystack, pattern[, escape_character])
-- haystack NOT SIMILAR TO pattern [ESCAPE 'escape_character']
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `pattern` — `SIMILAR TO` pattern to match against. Can contain `%` (matches any number of characters), `_` (matches single character), `\` for escaping, and regular expression metacharacters except `^`, `$` and `.`, which are literal outside bracket expressions (a leading `^` inside `[...]` still negates the class). [`String`](/docs/reference/data-types/string)
* `escape_character` — Optional single-character string to use as the escape character instead of `\`. Default: `\`. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the string does not match the `SIMILAR TO` pattern, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT notSimilarTo('ClickHouse', 'Cl_ck[0-9]ouse');
```

```response title=Response theme={null}
┌─notSimilarTo('ClickHouse', 'Cl_ck[0-9]ouse')─┐
│                                            1 │
└──────────────────────────────────────────────┘
```

## position

Introduced in: v1.1.0

Returns the position (in bytes, starting at 1) of a substring `needle` in a string `haystack`.

If substring `needle` is empty, these rules apply:

* if no `start_pos` was specified: return `1`
* if `start_pos = 0`: return `1`
* if `start_pos >= 1` and `start_pos <= length(haystack) + 1`: return `start_pos`
* otherwise: return `0`

The same rules also apply to functions [`locate`](#locate), [`positionCaseInsensitive`](#positionCaseInsensitive), [`positionUTF8`](#positionUTF8) and [`positionCaseInsensitiveUTF8`](#positionCaseInsensitiveUTF8).

**Syntax**

```sql theme={null}
position(haystack, needle[, start_pos])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`Enum`](/docs/reference/data-types/enum)
* `needle` — Substring to be searched. [`String`](/docs/reference/data-types/string)
* `start_pos` — Position (1-based) in `haystack` at which the search starts. Optional. [`UInt`](/docs/reference/data-types/int-uint)

**Returned value**

Returns starting position in bytes and counting from 1, if the substring was found, otherwise `0`, if the substring was not found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT position('Hello, world!', '!')
```

```response title=Response theme={null}
┌─position('Hello, world!', '!')─┐
│                             13 │
└────────────────────────────────┘
```

**With start\_pos argument**

```sql title=Query theme={null}
SELECT position('Hello, world!', 'o', 1), position('Hello, world!', 'o', 7)
```

```response title=Response theme={null}
┌─position('Hello, world!', 'o', 1)─┬─position('Hello, world!', 'o', 7)─┐
│                                 5 │                                 9 │
└───────────────────────────────────┴───────────────────────────────────┘
```

**Needle IN haystack syntax**

```sql title=Query theme={null}
SELECT 6 = position('/' IN s) FROM (SELECT 'Hello/World' AS s)
```

```response title=Response theme={null}
┌─equals(6, position(s, '/'))─┐
│                           1 │
└─────────────────────────────┘
```

**Empty needle substring**

```sql title=Query theme={null}
SELECT position('abc', ''), position('abc', '', 0), position('abc', '', 1), position('abc', '', 2), position('abc', '', 3), position('abc', '', 4), position('abc', '', 5)
```

```response title=Response theme={null}
┌─position('abc', '')─┬─position('abc', '', 0)─┬─position('abc', '', 1)─┬─position('abc', '', 2)─┬─position('abc', '', 3)─┬─position('abc', '', 4)─┬─position('abc', '', 5)─┐
│                   1 │                      1 │                      1 │                      2 │                      3 │                      4 │                      0 │
└─────────────────────┴────────────────────────┴────────────────────────┴────────────────────────┴────────────────────────┴────────────────────────┴────────────────────────┘
```

## positionCaseInsensitive

Introduced in: v1.1.0

Like [`position`](#position) but case-insensitive.

**Syntax**

```sql theme={null}
positionCaseInsensitive(haystack, needle[, start_pos])
```

**Aliases**: `instr`

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`Enum`](/docs/reference/data-types/enum)
* `needle` — Substring to be searched. [`String`](/docs/reference/data-types/string)
* `start_pos` — Optional. Position (1-based) in `haystack` at which the search starts. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns starting position in bytes and counting from 1, if the substring was found, otherwise `0`, if the substring was not found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Case insensitive search**

```sql title=Query theme={null}
SELECT positionCaseInsensitive('Hello, world!', 'hello')
```

```response title=Response theme={null}
┌─positionCaseInsensitive('Hello, world!', 'hello')─┐
│                                                 1 │
└───────────────────────────────────────────────────┘
```

## positionCaseInsensitiveUTF8

Introduced in: v1.1.0

Like [`positionUTF8`](#positionUTF8) but searches case-insensitively.

**Syntax**

```sql theme={null}
positionCaseInsensitiveUTF8(haystack, needle[, start_pos])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`Enum`](/docs/reference/data-types/enum)
* `needle` — Substring to be searched. [`String`](/docs/reference/data-types/string)
* `start_pos` — Optional. Position (1-based) in `haystack` at which the search starts. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns starting position in bytes and counting from 1, if the substring was found, otherwise `0`, if the substring was not found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Case insensitive UTF-8 search**

```sql title=Query theme={null}
SELECT positionCaseInsensitiveUTF8('Привет мир', 'МИР')
```

```response title=Response theme={null}
┌─positionCaseInsensitiveUTF8('Привет мир', 'МИР')─┐
│                                                8 │
└──────────────────────────────────────────────────┘
```

## positionUTF8

Introduced in: v1.1.0

Like [`position`](#position) but assumes `haystack` and `needle` are UTF-8 encoded strings.

**Syntax**

```sql theme={null}
positionUTF8(haystack, needle[, start_pos])
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`Enum`](/docs/reference/data-types/enum)
* `needle` — Substring to be searched. [`String`](/docs/reference/data-types/string)
* `start_pos` — Optional. Position (1-based) in `haystack` at which the search starts. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns starting position in bytes and counting from 1, if the substring was found, otherwise `0`, if the substring was not found. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**UTF-8 character counting**

```sql title=Query theme={null}
SELECT positionUTF8('Motörhead', 'r')
```

```response title=Response theme={null}
┌─positionUTF8('Motörhead', 'r')─┐
│                              5 │
└────────────────────────────────┘
```

## similarTo

Introduced in: v26.10.0

Returns whether string `haystack` matches the `SIMILAR TO` expression `pattern`.

A `SIMILAR TO` expression can contain normal characters and the following metasymbols:

* `%` indicates an arbitrary number of arbitrary characters (including zero characters).
* `_` indicates a single arbitrary character.
* `|`, `*`, `+`, `?`, `{`, `}`, `(`, `)`, `[` and `]` have their usual regular expression meaning.
* `\` is for escaping any of the above and itself.

The regular expression metacharacters `^`, `$` and `.` are not part of the `SIMILAR TO` grammar and
denote the corresponding literal characters outside bracket expressions. Inside a bracket expression,
a leading `^` keeps its usual meaning and negates the class, e.g. `[^aeiou]` matches a single
character which is not a vowel. The pattern must match the whole `haystack`, not a substring of it.

## ESCAPE clause

The optional `ESCAPE` clause specifies a custom escape character (must be a single ASCII character).
When provided, the custom escape character replaces the default backslash for escaping the
metasymbols listed above, and the backslash loses its special meaning (i.e. it is treated as a
literal character).

A custom escape character must be followed by a `SIMILAR TO` special character (`%`, `_`, `|`, `*`, `+`,
`?`, `{`, `}`, `(`, `)`, `[`, `]`) or by itself; anything else - including `^`, `$`, `.` and the backslash,
which are ordinary characters outside bracket expressions - is an error, since an escape before an
ordinary character would have no effect. This strictness
applies only to a custom escape character - the default backslash keeps the legacy `LIKE` behaviour
and denotes a literal backslash when it precedes an ordinary character, so `'\\mabc' SIMILAR TO
'%\\mabc%'` returns `1` while `'mabc' SIMILAR TO '%#mabc%' ESCAPE '#'` is rejected. Inside a bracket
expression such as `[...]` the escape character is not special and denotes itself, following the
POSIX and PostgreSQL behavior.

**Syntax**

```sql theme={null}
similarTo(haystack, pattern[, escape_character])
-- haystack SIMILAR TO pattern [ESCAPE 'escape_character']
```

**Arguments**

* `haystack` — String in which the search is performed. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `pattern` — `SIMILAR TO` pattern to match against. Can contain `%` (matches any number of characters), `_` (matches single character), `\` for escaping, and regular expression metacharacters except `^`, `$` and `.`, which are literal outside bracket expressions (a leading `^` inside `[...]` still negates the class). [`String`](/docs/reference/data-types/string)
* `escape_character` — Optional single-character string to use as the escape character instead of `\`. Default: `\`. [`String`](/docs/reference/data-types/string)

**Returned value**

Returns `1` if the string matches the `SIMILAR TO` pattern, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT similarTo('ClickHouse', 'Cl_ck[hH]ouse');
```

```response title=Response theme={null}
┌─similarTo('ClickHouse', 'Cl_ck[hH]ouse')─┐
│                                        1 │
└──────────────────────────────────────────┘
```
