> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for functions for splitting strings

# Functions for splitting strings

> [!NOTE]
>
> The documentation below is generated from the `system.functions` system table.

## alphaTokens

Introduced in: v1.1.0

Selects substrings of consecutive bytes from the ranges `a-z` and `A-Z` and returns an array of the selected substrings.

**Syntax**

```sql theme={null}
alphaTokens(s[, max_substrings])
```

**Aliases**: `splitByAlpha`

**Arguments**

* `s` — The string to split. [`String`](/docs/reference/data-types/string)
* `max_substrings` — Optional. When `max_substrings > 0`, the number of returned substrings will be no more than `max_substrings`, otherwise the function will return as many substrings as possible. [`Int64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array of selected substrings of `s`. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT alphaTokens('abca1abc');
```

```response title=Response theme={null}
┌─alphaTokens('abca1abc')─┐
│ ['abca','abc']          │
└─────────────────────────┘
```

## arrayStringConcat

Introduced in: v1.1.0

Concatenates string representations of values listed in the array with the provided separator, which is an optional parameter set to an empty string by default.

**Syntax**

```sql theme={null}
arrayStringConcat(arr[, separator])
```

**Aliases**: `array_to_string`

**Arguments**

* `arr` — The array to concatenate. [`Array(T)`](/docs/reference/data-types/array)
* `separator` — Optional. Separator string. By default an empty string. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns the concatenated string. [`String`](/docs/reference/data-types/string)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayStringConcat(['12/05/2021', '12:50:00'], ' ') AS DateString;
```

```response title=Response theme={null}
┌─DateString──────────┐
│ 12/05/2021 12:50:00 │
└─────────────────────┘
```

## extractAllGroupsVertical

Introduced in: v20.5.0

Matches all groups of a string using a regular expression and returns an array of arrays, where each array includes matching fragments from every group, grouped in order of appearance in the input string.

**Syntax**

```sql theme={null}
extractAllGroupsVertical(s, regexp)
```

**Aliases**: `extractAllGroups`

**Arguments**

* `s` — Input string to extract from. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `regexp` — Regular expression to match by. Must contain between 1 and 127 capturing groups. [`const String`](/docs/reference/data-types/string) or [`const FixedString`](/docs/reference/data-types/fixedstring)

**Returned value**

Returns an array of arrays, where each inner array contains the captured groups from one match. Each match produces an array with elements corresponding to the capturing groups in the regular expression (group 1, group 2, etc.). If no matches are found, returns an empty array. [`Array(Array(String))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
WITH '< Server: nginx
< Date: Tue, 22 Jan 2019 00:26:14 GMT
< Content-Type: text/html; charset=UTF-8
< Connection: keep-alive
' AS s
SELECT extractAllGroupsVertical(s, '< ([\\w\\-]+): ([^\\r\\n]+)');
```

```response title=Response theme={null}
[['Server','nginx'],['Date','Tue, 22 Jan 2019 00:26:14 GMT'],['Content-Type','text/html; charset=UTF-8'],['Connection','keep-alive']]
```

## naiveBayesNgrams

Introduced in: v26.7.0

Splits text into n-grams using the same tokenization as a Naive Bayes dictionary (the [`NAIVE_BAYES`](/docs/reference/statements/create/dictionary/layouts/naive-bayes) layout): `byte`, `codepoint`, or `token` mode, with optional boundary padding. Use it to build the pre-aggregated `(ngram, class_id, count)` training data such a dictionary consumes, so the training n-grams match exactly what [`naiveBayesClassifier`](/docs/reference/functions/regular-functions/machine-learning-functions#naivebayesclassifier) produces at query time.

**Syntax**

```sql theme={null}
naiveBayesNgrams(text, n, mode[, start_token, end_token])
```

**Arguments**

* `text` — Text to split into n-grams. [`String`](/docs/reference/data-types/string)
* `n` — N-gram size, from 1 to 1024. [`const UInt`](/docs/reference/data-types/int-uint)
* `mode` — Tokenization mode: 'byte', 'codepoint', or 'token'. [`const String`](/docs/reference/data-types/string)
* `start_token` — Optional. Boundary token prepended (n-1) times to the input; a number for 'byte'/'codepoint', a literal for 'token'. Empty means no padding. [`const String`](/docs/reference/data-types/string)
* `end_token` — Optional. Boundary token appended (n-1) times to the input. [`const String`](/docs/reference/data-types/string)

**Returned value**

The n-grams of the input text. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Token bigrams**

```sql title=Query theme={null}
SELECT naiveBayesNgrams('the cat sat', 2, 'token');
```

```response title=Response theme={null}
['the cat','cat sat']
```

**Token bigrams with boundary padding**

```sql title=Query theme={null}
SELECT naiveBayesNgrams('cat', 2, 'token', '<s>', '</s>');
```

```response title=Response theme={null}
['<s> cat','cat </s>']
```

**Byte bigrams with boundary padding (result shown as hex)**

```sql title=Query theme={null}
SELECT arrayMap(x -> hex(x), naiveBayesNgrams('xy', 2, 'byte', '0x01', '0xFF'));
```

```response title=Response theme={null}
['0178','7879','79FF']
```

**Code-point bigrams with boundary padding (result shown as hex)**

```sql title=Query theme={null}
SELECT arrayMap(x -> hex(x), naiveBayesNgrams('ab', 2, 'codepoint', '0x10FFFE', '0x10FFFF'));
```

```response title=Response theme={null}
['F48FBFBE61','6162','62F48FBFBF']
```

## ngrams

Introduced in: v21.11.0

Splits a UTF-8 string into n-grams of length `N`.

**Syntax**

```sql theme={null}
ngrams(s, N)
```

**Arguments**

* `s` — Input string. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `N` — The n-gram length. [`const UInt8/16/32/64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array with n-grams. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT ngrams('ClickHouse', 3);
```

```response title=Response theme={null}
['Cli','lic','ick','ckH','kHo','Hou','ous','use']
```

## reverseBySeparator

Introduced in: v26.2.0

Reverses the order of substrings in a string separated by a specified separator.
This function splits the string by the separator, reverses the order of the resulting parts,
and joins them back using the same separator. It is useful for parsing domain names,
file paths, or other hierarchical data where you need to reverse the order of components.

Examples:

* reverseBySeparator('[www.google.com](http://www.google.com)') returns 'com.google.www'
* reverseBySeparator('a/b/c', '/') returns 'c/b/a'
* reverseBySeparator('x::y::z', '::') returns 'z::y::x'

**Syntax**

```sql theme={null}
reverseBySeparator(string[, separator])
```

**Arguments**

* `string` — The input string to reverse the order of its parts. [`String`](/docs/reference/data-types/string)
* `separator` — The separator string used to identify parts. If not provided, uses '.' (dot). Default: '.' [`String`](/docs/reference/data-types/string)

**Returned value**

Returns a string with substrings ordered from right to left of the original string, joined by the same separator. [`String`](/docs/reference/data-types/string)

**Examples**

**Basic domain reversal**

```sql title=Query theme={null}
SELECT reverseBySeparator('www.google.com')
```

```response title=Response theme={null}
com.google.www
```

**Path reversal**

```sql title=Query theme={null}
SELECT reverseBySeparator('a/b/c', '/')
```

```response title=Response theme={null}
c/b/a
```

**Custom separator**

```sql title=Query theme={null}
SELECT reverseBySeparator('x::y::z', '::')
```

```response title=Response theme={null}
z::y::x
```

**Edge case with dots**

```sql title=Query theme={null}
SELECT reverseBySeparator('.a.b.', '.')
```

```response title=Response theme={null}
.b.a.
```

**Single element**

```sql title=Query theme={null}
SELECT reverseBySeparator('single')
```

```response title=Response theme={null}
single
```

**Empty separator**

```sql title=Query theme={null}
SELECT reverseBySeparator('abcde', '')
```

```response title=Response theme={null}
edcba
```

## splitByChar

Introduced in: v1.1.0

Splits a string separated by a specified constant string `separator` of exactly one character into an array of substrings.
Empty substrings may be selected if the separator occurs at the beginning or end of the string, or if there are multiple consecutive separators.

> [!NOTE]
>
> Setting [`splitby_max_substrings_includes_remaining_string`](/docs/reference/settings/session-settings/other#splitby_max_substrings_includes_remaining_string) (default: `0`) controls if the remaining string is included in the last element of the result array when argument `max_substrings > 0`.

Empty substrings may be selected when:

* A separator occurs at the beginning or end of the string
* There are multiple consecutive separators
* The original string `s` is empty

**Syntax**

```sql theme={null}
splitByChar(separator, s[, max_substrings])
```

**Arguments**

* `separator` — The separator must be a single-byte character. [`String`](/docs/reference/data-types/string)
* `s` — The string to split. [`String`](/docs/reference/data-types/string)
* `max_substrings` — Optional. If `max_substrings > 0`, the returned array will contain at most `max_substrings` substrings, otherwise the function will return as many substrings as possible. The default value is `0`.  [`Int64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array of selected substrings. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT splitByChar(',', '1,2,3,abcde');
```

```response title=Response theme={null}
┌─splitByChar(',', '1,2,3,abcde')─┐
│ ['1','2','3','abcde']           │
└─────────────────────────────────┘
```

## splitByNonAlpha

Introduced in: v21.9.0

Splits a string separated by whitespace and punctuation characters into an array of substrings.

> [!NOTE]
>
> Setting [`splitby_max_substrings_includes_remaining_string`](/docs/reference/settings/session-settings/other#splitby_max_substrings_includes_remaining_string) (default: `0`) controls if the remaining string is included in the last element of the result array when argument `max_substrings > 0`.

**Syntax**

```sql theme={null}
splitByNonAlpha(s[, max_substrings])
```

**Arguments**

* `s` — The string to split. [`String`](/docs/reference/data-types/string)
* `max_substrings` — Optional. When `max_substrings > 0`, the returned substrings will be no more than `max_substrings`, otherwise the function will return as many substrings as possible. Default value: `0`. [`Int64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array of selected substrings of `s`. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT splitByNonAlpha('user@domain.com');
```

```response title=Response theme={null}
['user','domain','com']
```

## splitByRegexp

Introduced in: v21.6.0

Splits a string which is separated by the provided regular expression into an array of substrings.
If the provided regular expression is empty, it will split the string into an array of single characters.
If no match is found for the regular expression, the string won't be split.

Empty substrings may be selected when:

* a non-empty regular expression match occurs at the beginning or end of the string
* there are multiple consecutive non-empty regular expression matches
* the original string string is empty while the regular expression is not empty.

> [!NOTE]
>
> Setting [`splitby_max_substrings_includes_remaining_string`](/docs/reference/settings/session-settings/other#splitby_max_substrings_includes_remaining_string) (default: `0`) controls if the remaining string is included in the last element of the result array when argument `max_substrings > 0`.

**Syntax**

```sql theme={null}
splitByRegexp(regexp, s[, max_substrings])
```

**Arguments**

* `regexp` — Regular expression. Constant. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `s` — The string to split. [`String`](/docs/reference/data-types/string)
* `max_substrings` — Optional. When `max_substrings > 0`, the returned substrings will be no more than `max_substrings`, otherwise the function will return as many substrings as possible. Default value: `0`. [`Int64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array of the selected substrings of `s`. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT splitByRegexp('\\d+', 'a12bc23de345f');
```

```response title=Response theme={null}
┌─splitByRegexp('\\d+', 'a12bc23de345f')─┐
│ ['a','bc','de','f']                    │
└────────────────────────────────────────┘
```

**Empty regexp**

```sql title=Query theme={null}
SELECT splitByRegexp('', 'abcde');
```

```response title=Response theme={null}
┌─splitByRegexp('', 'abcde')─┐
│ ['a','b','c','d','e']      │
└────────────────────────────┘
```

## splitByString

Introduced in: v1.1.0

Splits a string with a constant `separator` consisting of multiple characters into an array of substrings.
If the string `separator` is empty, it will split the string `s` into an array of single characters.

Empty substrings may be selected when:

* A non-empty separator occurs at the beginning or end of the string
* There are multiple consecutive non-empty separators
* The original string `s` is empty while the separator is not empty

> [!NOTE]
>
> Setting [`splitby_max_substrings_includes_remaining_string`](/docs/reference/settings/session-settings/other#splitby_max_substrings_includes_remaining_string) (default: `0`) controls if the remaining string is included in the last element of the result array when argument `max_substrings > 0`.

**Syntax**

```sql theme={null}
splitByString(separator, s[, max_substrings])
```

**Arguments**

* `separator` — The separator. [`String`](/docs/reference/data-types/string)
* `s` — The string to split. [`String`](/docs/reference/data-types/string)
* `max_substrings` — Optional. When `max_substrings > 0`, the returned substrings will be no more than `max_substrings`, otherwise the function will return as many substrings as possible. Default value: `0`. [`Int64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array of selected substrings of `s` [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT splitByString(', ', '1, 2 3, 4,5, abcde');
```

```response title=Response theme={null}
┌─splitByString(', ', '1, 2 3, 4,5, abcde')─┐
│ ['1','2 3','4,5','abcde']                 │
└───────────────────────────────────────────┘
```

**Empty separator**

```sql title=Query theme={null}
SELECT splitByString('', 'abcde');
```

```response title=Response theme={null}
┌─splitByString('', 'abcde')─┐
│ ['a','b','c','d','e']      │
└────────────────────────────┘
```

## splitByWhitespace

Introduced in: v21.9.0

Splits a string which is separated by whitespace characters into an array of substrings.

> [!NOTE]
>
> Setting [`splitby_max_substrings_includes_remaining_string`](/docs/reference/settings/session-settings/other#splitby_max_substrings_includes_remaining_string) (default: `0`) controls if the remaining string is included in the last element of the result array when argument `max_substrings > 0`.

**Syntax**

```sql theme={null}
splitByWhitespace(s[, max_substrings])
```

**Arguments**

* `s` — The string to split. [`String`](/docs/reference/data-types/string)
* `max_substrings` — Optional. When `max_substrings > 0`, the returned substrings will be no more than `max_substrings`, otherwise the function will return as many substrings as possible. Default value: `0`. [`Int64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array of the selected substrings of `s`. [`Array(String)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT splitByWhitespace('  1!  a,  b.  ');
```

```response title=Response theme={null}
['1!','a,','b.']
```

## tokens

Introduced in: v21.11.0

Splits a string into tokens using the given tokenizer.

Available tokenizers:

* `splitByNonAlpha` splits strings along non-alphanumeric ASCII characters (also see function [splitByNonAlpha](/docs/reference/functions/regular-functions/splitting-merging-functions.md#splitByNonAlpha)).
* `splitByString(S)` splits strings along certain user-defined separator strings `S` (also see function [splitByString](/docs/reference/functions/regular-functions/splitting-merging-functions.md#splitByString)). The separators can be specified using an optional parameter, for example, `tokens(value, 'splitByString', [', ', '; ', '\n', '\\'])`. Note that each string can consist of multiple characters (`', '` in the example). The default separator list, if not specified explicitly, is a single whitespace `[' ']`.
* `splitByRegexp(regexp[, match_tokens])` splits strings according to a user-defined regular expression `regexp`. The regular expression is mandatory, for example, `tokens(value, 'splitByRegexp', '[^\p{L}\p{N}#+]+')`. With the optional `match_tokens` argument left at its default (`false`; `0`/`1` are also accepted), `regexp` is a separator (also see function [splitByRegexp](/docs/reference/functions/regular-functions/splitting-merging-functions.md#splitByRegexp)). With `match_tokens = true`, `regexp` is matched directly instead: each match contributes at most one token - its first capture group, or the whole match if `regexp` has no capture group - and everything outside the matches is discarded, for example `tokens('tag:hello tag:world', 'splitByRegexp', 'tag:(\w+)', true)` returns `['hello', 'world']`.
* `asciiCJK` splits strings into tokens using Unicode word boundary rules (similar to UAX #29). ASCII alphanumeric characters and underscores form tokens with connectors (`:` for letters, `.` and `'` for same-type characters). Non-ASCII Unicode characters become single-character tokens.
* `chinese` segments Chinese text into words using a dictionary and a hidden Markov model (the algorithm follows [jieba](https://github.com/fxsjy/jieba); the embedded dictionary and model data are derived from [cppjieba](https://github.com/yanyiwu/cppjieba)). Unlike `asciiCJK`, which treats every non-ASCII character as a single-character token, `chinese` groups consecutive Chinese characters into words, which yields more meaningful tokens and higher search quality for Chinese text. An optional `granularity` argument is either `coarse_grained` (the default) or `fine_grained`; the latter additionally enumerates overlapping sub-words, improving recall at the cost of a larger index.
* `icu(locale)` splits strings into word tokens using the ICU library's Unicode word segmentation (UAX #29). For scripts without whitespace between words (for example Chinese, Japanese, and Thai) ICU applies dictionary-based segmentation, so such text is split into meaningful words. `locale` is the ICU locale passed to the segmenter (segmentation is mainly script- and dictionary-driven; the locale selects ICU's locale-specific tailoring); it is mandatory and passed as a separate argument, for example `tokens(value, 'icu', 'ja')`.
* `japanese` splits Japanese text into words using the MeCab morphological analyzer. Requires a dictionary configured in the server configuration (see the [text index](/docs/reference/engines/table-engines/mergetree-family/textindexes.md) documentation).
* `ngrams(N)` splits strings into equally large `N`-grams (also see function [ngrams](/docs/reference/functions/regular-functions/splitting-merging-functions.md#ngrams)). The ngram length can be specified using an optional integer parameter between 1 and 8, for example, `tokens(value, 'ngrams', 3)`. The default ngram size, if not specified explicitly, is 3.
* `sparseGrams(min_length, max_length, min_cutoff_length)` splits strings into variable-length n-grams of at least `min_length` and at most `max_length` (inclusive) characters (also see function [sparseGrams](/docs/reference/functions/regular-functions/string-functions.md#sparseGrams)). Unless specified explicitly, `min_length` and `max_length` default to 3 and 100. If parameter `min_cutoff_length` is provided, only n-grams with length greater or equal than `min_cutoff_length` are returned. Compared to `ngrams(N)`, the `sparseGrams` tokenizer produces variable-length N-grams, allowing for a more flexible representation of the original text. For example, `tokens(value, 'sparseGrams', 3, 5, 4)` internally generates 3-, 4-, 5-grams from the input string but only the 4- and 5-grams are returned.
* `array` performs no tokenization, i.e. every row value is a token (also see function [array](/docs/reference/functions/regular-functions/array-functions.md#array)). For compatibility with other systems, `keyword` is available as an alias of `array`.

In case of the `splitByString` tokenizer, if the tokens do not form a [prefix code](https://en.wikipedia.org/wiki/Prefix_code), you likely want that the matching prefers longer separators first.
To do so, pass the separators in order of descending length.
For example, with separators = `['%21', '%']` string `%21abc` would be tokenized as `['abc']`, whereas separators = `['%', '%21']` would tokenize to `['21ac']` (which is likely not what you wanted).

**Syntax**

```sql theme={null}
tokens(value) -- 'splitByNonAlpha' tokenizer
tokens(value, 'splitByNonAlpha')
tokens(value, 'splitByString'[, separators])
tokens(value, 'splitByRegexp', regexp[, match_tokens])
tokens(value, 'asciiCJK')
tokens(value, 'chinese'[, granularity])
tokens(value, 'icu', locale)
tokens(value, 'japanese')
tokens(value, 'ngrams'[, n])
tokens(value, 'sparseGrams'[, min_length, max_length[, min_cutoff_length]])
tokens(value, 'array')
```

**Arguments**

* `value` — The input string. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `tokenizer` — The tokenizer to use. Valid arguments are `splitByNonAlpha`, `splitByString`, `splitByRegexp`, `asciiCJK`, `chinese`, `icu`, `japanese`, `ngrams`, `sparseGrams`, and `array`. Optional, if not set explicitly, defaults to `splitByNonAlpha`. [`const String`](/docs/reference/data-types/string)
* `locale` — Only relevant if argument `tokenizer` is `icu`: The mandatory locale, for example `'ja'`. [`const String`](/docs/reference/data-types/string)
* `n` — Only relevant if argument `tokenizer` is `ngrams`: An optional parameter which defines the length of the ngrams. If not set explicitly, defaults to `3`. [`const UInt8`](/docs/reference/data-types/int-uint)
* `separators` — Only relevant if argument `tokenizer` is `split`: An optional parameter which defines the separator strings. If not set explicitly, defaults to `[' ']`. [`const Array(String)`](/docs/reference/data-types/array)
* `regexp` — Only relevant if argument `tokenizer` is `splitByRegexp`: A mandatory parameter which defines the regular expression. [`const String`](/docs/reference/data-types/string)
* `match_tokens` — Only relevant if argument `tokenizer` is `splitByRegexp`: An optional parameter. If `false` (default), `regexp` is a separator (splits like function `splitByRegexp`). If `true`, `regexp` is matched directly and each match contributes its first capture group (or the whole match, if `regexp` has none) as a token. [`const Bool`](/docs/reference/data-types/boolean)
* `min_length` — Only relevant if argument `tokenizer` is `sparseGrams`: An optional parameter which defines the minimum gram length, defaults to 3. [`const UInt8`](/docs/reference/data-types/int-uint)
* `max_length` — Only relevant if argument `tokenizer` is `sparseGrams`: An optional parameter which defines the maximum gram length, defaults to 100. [`const UInt8`](/docs/reference/data-types/int-uint)
* `min_cutoff_length` — Only relevant if argument `tokenizer` is `sparseGrams`: An optional parameter which defines the minimum cutoff length. [`const UInt8`](/docs/reference/data-types/int-uint)
* `granularity` — Only relevant if argument `tokenizer` is `chinese`: An optional parameter, either `coarse_grained` (default) or `fine_grained`, controlling the segmentation granularity. [`const String`](/docs/reference/data-types/string)

**Returned value**

Returns the resulting array of tokens from input string. [`Array`](/docs/reference/data-types/array)

**Examples**

**Default tokenizer**

```sql title=Query theme={null}
SELECT tokens('test1,;\\\\ test2,;\\\\ test3,;\\\\   test4') AS tokens;
```

```response title=Response theme={null}
['test1','test2','test3','test4']
```

**Ngram tokenizer**

```sql title=Query theme={null}
SELECT tokens('abc def', 'ngrams', 3) AS tokens;
```

```response title=Response theme={null}
['abc','bc ','c d',' de','def']
```

**splitByRegexp tokenizer with match\_tokens**

```sql title=Query theme={null}
SELECT tokens('tag:hello tag:world', 'splitByRegexp', 'tag:(\w+)', true) AS tokens;
```

```response title=Response theme={null}
['hello','world']
```

## tokensForLikePattern

Introduced in: v26.3.0

Splits a LIKE pattern string into tokens using the specified tokenizer.

Unlike the `tokens` function, this function is aware of LIKE pattern semantics
(such as leading and trailing wildcard characters) and applies tokenizer-specific
rules to extract meaningful tokens for pattern matching.

It supports the same argument sets as the `tokens` function, with some
exceptions: the `chinese` and `icu` tokenizers are not supported here.
Tokenization of LIKE patterns is only meaningful for tokenizers that
explicitly opt into LIKE semantics (`supportsStringLike()`). Calling
`tokensForLikePattern` with an unsupported tokenizer throws `BAD_ARGUMENTS`;
use plain `tokens` instead.

Additional arguments after `tokenizer` are interpreted according to the
selected tokenizer (for example, `n` for `ngrams`, `separators` for
`splitByString`, and `min_length` / `max_length` \[/ `min_cutoff_length`]
for `sparseGrams`).

This function is primarily intended for debugging and testing purposes,
and is used internally to analyze tokenization behavior for LIKE patterns.

**Syntax**

```sql theme={null}
tokensForLikePattern(value[, tokenizer[, tokenizer_specific_arguments...]])
```

**Arguments**

* `value` — The input string. [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring)
* `tokenizer` — The tokenizer to use. Valid arguments are `splitByNonAlpha`, `splitByString`, `asciiCJK`, `ngrams`, `sparseGrams`, and `array`. Optional, if not set explicitly, defaults to `splitByNonAlpha`. [`const String`](/docs/reference/data-types/string)
* `n` — Only relevant if argument `tokenizer` is `ngrams`: An optional parameter which defines the length of the ngrams. If not set explicitly, defaults to `3`. [`const UInt8`](/docs/reference/data-types/int-uint)
* `separators` — Only relevant if argument `tokenizer` is `split`: An optional parameter which defines the separator strings. If not set explicitly, defaults to `[' ']`. [`const Array(String)`](/docs/reference/data-types/array)
* `min_length` — Only relevant if argument `tokenizer` is `sparseGrams`: An optional parameter which defines the minimum gram length, defaults to 3. [`const UInt8`](/docs/reference/data-types/int-uint)
* `max_length` — Only relevant if argument `tokenizer` is `sparseGrams`: An optional parameter which defines the maximum gram length, defaults to 100. [`const UInt8`](/docs/reference/data-types/int-uint)
* `min_cutoff_length` — Only relevant if argument `tokenizer` is `sparseGrams`: An optional parameter which defines the minimum cutoff length. [`const UInt8`](/docs/reference/data-types/int-uint)

**Returned value**

Returns the resulting array of tokens from input string. [`Array`](/docs/reference/data-types/array)

**Examples**

**Default tokenizer**

```sql title=Query theme={null}
SELECT tokensForLikePattern('%test1,test2,test3%') AS tokens;
```

```response title=Response theme={null}
['test2']
```
