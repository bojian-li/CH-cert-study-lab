> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for Array Functions

# Array Functions

## array

Introduced in: v1.1.0

Creates an array from the function arguments.

The arguments should be constants and have types that share a common supertype.
At least one argument must be passed, because otherwise it isn't clear which type of array to create.
This means that you can't use this function to create an empty array. To do so, use the `emptyArray*` function.

Use the `[ ]` operator for the same functionality.

**Syntax**

```sql theme={null}
array(x1 [, x2, ..., xN])
```

**Arguments**

* `x1` — Constant value of any type T. If only this argument is provided, the array will be of type T. - `[, x2, ..., xN]` — Additional N constant values sharing a common supertype with `x1`

**Returned value**

Returns an array, where 'T' is the smallest common type out of the passed arguments. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Valid usage**

```sql title=Query theme={null}
SELECT array(toInt32(1), toUInt16(2), toInt8(3)) AS a, toTypeName(a)
```

```response title=Response theme={null}
┌─a───────┬─toTypeName(a)─┐
│ [1,2,3] │ Array(Int32)  │
└─────────┴───────────────┘
```

**Invalid usage**

```sql title=Query theme={null}
SELECT array(toInt32(5), toDateTime('1998-06-16'), toInt8(5)) AS a, toTypeName(a)
```

```response title=Response theme={null}
┌─a───────────────────────────┬─toTypeName(a)─────────────────────────┐
│ [5,'1998-06-16 00:00:00',5] │ Array(Variant(DateTime, Int32, Int8)) │
└─────────────────────────────┴───────────────────────────────────────┘
```

## arrayAUCPR

Introduced in: v20.4.0

Calculates the area under the precision-recall (PR) curve.
A precision-recall curve is created by plotting precision on the y-axis and recall on the x-axis across all thresholds.
The resulting value ranges from 0 to 1, with a higher value indicating better model performance, unless a score is `NaN`, in which case the result is `NaN`.
The PR AUC is particularly useful for imbalanced datasets, providing a clearer comparison of performance compared to ROC AUC on those cases.
For more details, please see [here](https://developers.google.com/machine-learning/glossary#pr-auc-area-under-the-pr-curve), [here](https://developers.google.com/machine-learning/crash-course/classification/roc-and-auc#expandable-1) and [here](https://en.wikipedia.org/wiki/Receiver_operating_characteristic#Area_under_the_curve).

**Syntax**

```sql theme={null}
arrayAUCPR(scores, labels[, partial_offsets])
```

**Aliases**: `arrayPRAUC`

**Arguments**

* `cores` — Scores prediction model gives. [`Array((U)Int*)`](/docs/reference/data-types/array) or [`Array(Float*)`](/docs/reference/data-types/array)
* `labels` — Labels of samples, usually 1 for positive sample and 0 for negative sample. [`Array((U)Int*)`](/docs/reference/data-types/array) or [`Array(Enum)`](/docs/reference/data-types/array)
* `partial_offsets` —
* Optional. An [`Array(T)`](/docs/reference/data-types/array) of three non-negative integers for calculating a partial area under the PR curve (equivalent to a vertical band of the PR space) instead of the whole AUC. This option is useful for distributed computation of the PR AUC. The array must contain the following elements \[`higher_partitions_tp`, `higher_partitions_fp`, `total_positives`].
  * `higher_partitions_tp`: The number of positive labels in the higher-scored partitions.
  * `higher_partitions_fp`: The number of negative labels in the higher-scored partitions.
  * `total_positives`: The total number of positive samples in the entire dataset.

> [!NOTE]
>
> When `arr_partial_offsets` is used, the `arr_scores` and `arr_labels` should be only a partition of the entire dataset, containing an interval of scores.
> The dataset should be divided into contiguous partitions, where each partition contains the subset of the data whose scores fall within a specific range.
> For example:
>
> * One partition could contain all scores in the range \[0, 0.5).
> * Another partition could contain scores in the range \[0.5, 1.0].

**Returned value**

Returns area under the precision-recall (PR) curve, or `NaN` if any score is `NaN`. [`Float64`](/docs/reference/data-types/float)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayAUCPR([0.1, 0.4, 0.35, 0.8], [0, 0, 1, 1]);
```

```response title=Response theme={null}
┌─arrayAUCPR([0.1, 0.4, 0.35, 0.8], [0, 0, 1, 1])─┐
│                              0.8333333333333333 │
└─────────────────────────────────────────────────┘
```

## arrayAll

Introduced in: v1.1.0

Returns `1` if lambda `func(x [, y1, y2, ... yN])` returns true for all elements. Otherwise, it returns `0`.

**Syntax**

```sql theme={null}
arrayAll(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `cond1_arr, ...` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns `1` if the lambda function returns true for all elements, `0` otherwise [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**All elements match**

```sql title=Query theme={null}
SELECT arrayAll(x, y -> x=y, [1, 2, 3], [1, 2, 3])
```

```response title=Response theme={null}
1
```

**Not all elements match**

```sql title=Query theme={null}
SELECT arrayAll(x, y -> x=y, [1, 2, 3], [1, 1, 1])
```

```response title=Response theme={null}
0
```

## arrayAutocorrelation

Introduced in: v26.4.0

Calculates the autocorrelation of an array.
If `max_lag` is provided, calculates correlation only for lags in range `[0, max_lag)`.
If `max_lag` is not provided, calculates for all possible lags.

**Syntax**

```sql theme={null}
arrayAutocorrelation(arr, [max_lag])
```

**Arguments**

* `arr` — Array of numbers. [`Array(T)`](/docs/reference/data-types/array)
* `max_lag` — Optional. Maximum number of lags to compute. Must be a non-negative integer. [`Integer`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array of Float64. Returns NaN if variance is 0. [`Array(Float64)`](/docs/reference/data-types/array)

**Examples**

**Linear**

```sql title=Query theme={null}
SELECT arrayAutocorrelation([1, 2, 3, 4, 5]);
```

```response title=Response theme={null}
[1,0.4,-0.1,-0.4,-0.4]
```

**Symmetric**

```sql title=Query theme={null}
SELECT arrayAutocorrelation([10, 20, 10]);
```

```response title=Response theme={null}
[1,-0.6666666666666669,0.16666666666666674]
```

**Constant**

```sql title=Query theme={null}
SELECT arrayAutocorrelation([5, 5, 5]);
```

```response title=Response theme={null}
[nan,nan,nan]
```

**Limited**

```sql title=Query theme={null}
SELECT arrayAutocorrelation([1, 2, 3, 4, 5], 2);
```

```response title=Response theme={null}
[1,0.4]
```

## arrayAvg

Introduced in: v21.1.0

Returns the average of elements in the source array.

If a lambda function `func` is specified, returns the average of elements of the lambda results.

**Syntax**

```sql theme={null}
arrayAvg([func(x[, y1, ..., yN])], source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — Optional. A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the average of elements in the source array, or the average of elements of the lambda results if provided. [`Float64`](/docs/reference/data-types/float)

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT arrayAvg([1, 2, 3, 4]);
```

```response title=Response theme={null}
2.5
```

**Usage with lambda function**

```sql title=Query theme={null}
SELECT arrayAvg(x, y -> x*y, [2, 3], [2, 3]) AS res;
```

```response title=Response theme={null}
6.5
```

## arrayBottomK

Introduced in: v26.6.0

Returns an array of the K smallest elements of the input array, sorted in ascending order.
If a lambda function `f` is specified, elements are compared by the result of `f` applied to each element.
If `f` accepts multiple arguments, additional arrays are passed to `arrayBottomK`, their elements
correspond to the arguments of `f`.

`NULL` values are skipped and do not appear in the result. The result size is at most `K`
and may be smaller when the input array contains fewer non-null elements than `K`.
The element type of the result is the non-nullable counterpart of the input element type.

`arrayBottomK` is a [higher-order function](/docs/reference/functions/regular-functions/overview.md#higher-order-functions).

See also:

* `arrayTopK`, which returns the K largest elements instead.
* `arrayPartialSort`, which produces the same K elements at positions `[1..K]` but
  also keeps the remaining elements in unspecified order, and does not skip nulls.

**Syntax**

```sql theme={null}
arrayBottomK([f,] K, arr [, arr1, ... ,arrN])
```

**Arguments**

* `f(arr[, arr1, ... ,arrN])` — Optional. A lambda function to compute the sort key for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `K` — The number of smallest elements to return. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `arr` — An array. [`Array(T)`](/docs/reference/data-types/array)
* `arr1, ... ,arrN` — N additional arrays, in the case when `f` accepts multiple arguments. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns up to `K` elements of `arr` with the smallest values (or smallest lambda results), sorted in ascending order.
Nulls are skipped. The returned array has element type `T` even when the input has type `Nullable(T)`.

**Examples**

**simple\_int**

```sql title=Query theme={null}
SELECT arrayBottomK(3, [1, 5, 2, 7, 3])
```

```response title=Response theme={null}
[1,2,3]
```

**skip\_nulls**

```sql title=Query theme={null}
SELECT arrayBottomK(3, [1, NULL, 5, 2, NULL, 7])
```

```response title=Response theme={null}
[1,2,5]
```

**fewer\_than\_k**

```sql title=Query theme={null}
SELECT arrayBottomK(5, [1, NULL, 2])
```

```response title=Response theme={null}
[1,2]
```

**lambda\_simple**

```sql title=Query theme={null}
SELECT arrayBottomK((x) -> -x, 2, [5, 9, 1, 3])
```

```response title=Response theme={null}
[9,5]
```

**lambda\_multi**

```sql title=Query theme={null}
SELECT arrayBottomK((x, y) -> y, 2, ['a', 'b', 'c'], [3, 1, 2])
```

```response title=Response theme={null}
['b','c']
```

## arrayCombinations

Introduced in: v26.10.0

Returns all combinations (unordered selections without repeated indexes) of length `k` from the source array. Enumeration is done by indexes, so equal values may produce duplicate rows in the result. For `k = 0`, returns `[[]]`. The total result size per block is limited by `function_range_max_elements_in_block`; every generated array counts as its size plus one.

**Syntax**

```sql theme={null}
arrayCombinations(arr, k)
```

**Arguments**

* `arr` — Source array. [`Array(T)`](/docs/reference/data-types/array)
* `k` — Length of each generated combination. Must not exceed source array size. Supports `Int8`, `Int16`, `Int32`, `Int64`, `UInt8`, `UInt16`, `UInt32`, and `UInt64`. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

All combinations of length `k`. [`Array(Array(T))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayCombinations([1, 2, 3], 2);
```

```response title=Response theme={null}
[[1,2],[1,3],[2,3]]
```

**`k = 0` example**

```sql title=Query theme={null}
SELECT arrayCombinations([1, 2, 3], 0);
```

```response title=Response theme={null}
[[]]
```

## arrayCompact

Introduced in: v20.1.0

Removes consecutive duplicate elements from an array, including `null` values. The order of values in the resulting array is determined by the order in the source array.

**Syntax**

```sql theme={null}
arrayCompact(arr)
```

**Arguments**

* `arr` — An array to remove duplicates from. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array without duplicate values [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayCompact([1, 1, nan, nan, 2, 3, 3, 3]);
```

```response title=Response theme={null}
[1,nan,2,3]
```

## arrayConcat

Introduced in: v1.1.0

Combines arrays passed as arguments.

**Syntax**

```sql theme={null}
arrayConcat(arr1 [, arr2, ... , arrN])
```

**Arguments**

* `arr1 [, arr2, ... , arrN]` — N number of arrays to concatenate. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns a single combined array from the provided array arguments. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayConcat([1, 2], [3, 4], [5, 6]) AS res
```

```response title=Response theme={null}
[1,2,3,4,5,6]
```

## arrayCount

Introduced in: v1.1.0

Returns the number of elements for which `func(arr1[i], ..., arrN[i])` returns true.
If `func` is not specified, it returns the number of non-zero elements in the array.

`arrayCount` is a [higher-order function](/docs/reference/functions/regular-functions/overview.md#higher-order-functions).

> [!NOTE]
>
> **Use setting `array_count_legacy_uint32_result` to return `UInt32`**
>
> Version 26.10 introduced a backward-incompatible change: `arrayCount` returns `UInt64` instead of `UInt32`, so that the result is exact for arrays with more than `4294967295` matching elements.
> The constness of the result also changed: for a non-constant array and a predicate that folds to a constant false, the result was a constant column before 26.10 (`isConstant(arrayCount(...))` returned `1`), and now it is a full column (`isConstant` returns `0`), matching `length(arrayFilter(...))`.
> To retain the previous behavior (both the `UInt32` result type and the result constness), set setting `array_count_legacy_uint32_result` (default: `false`) to `true`.
>
> During a rolling upgrade of a cluster, a distributed query initiated by a not-yet-upgraded server does not forward this setting, so type-sensitive expressions evaluated locally on already-upgraded shards (for example, `byteSize(arrayCount(...))`) observe `UInt64` there. To keep such queries fully unchanged until the whole cluster is upgraded, set `array_count_legacy_uint32_result = 1` on the upgraded servers for the users under which shard-side queries execute, and remove it after the upgrade is complete. Which user that is depends on the cluster configuration: with an interserver `secret` configured, the shard runs the query as the initiator's current user; otherwise it is the user from the cluster definition or from the `remote` table function (`default` unless specified). The simplest robust approach is to enable the setting for all users of the upgraded servers.

**Syntax**

```sql theme={null}
arrayCount([func, ] arr1, ...)
```

**Arguments**

* `func` — Optional. Function to apply to each element of the array(s). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `arr1, ..., arrN` — N arrays. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the number of elements for which `func` returns true. Otherwise, returns the number of non-zero elements in the array. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayCount(x -> (x % 2), groupArray(number)) FROM numbers(10)
```

```response title=Response theme={null}
5
```

## arrayCumSum

Introduced in: v1.1.0

Returns an array of the partial (running) sums of the elements in the source array. If a lambda function is specified, the sum is computed from applying the lambda to the array elements at each position.

**Syntax**

```sql theme={null}
arrayCumSum([func,] arr1[, arr2, ... , arrN])
```

**Arguments**

* `func` — Optional. A lambda function to apply to the array elements at each position. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `arr1` — The source array of numeric values. [`Array(T)`](/docs/reference/data-types/array)
* `[arr2, ..., arrN]` — Optional. Additional arrays of the same size, passed as arguments to the lambda function if specified. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the partial sums of the elements in the source array. The result type matches the input array's numeric type. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT arrayCumSum([1, 1, 1, 1]) AS res
```

```response title=Response theme={null}
[1,2,3,4]
```

**With lambda**

```sql title=Query theme={null}
SELECT arrayCumSum(x -> x * 2, [1, 2, 3]) AS res
```

```response title=Response theme={null}
[2,6,12]
```

## arrayCumSumNonNegative

Introduced in: v18.12.0

Returns an array of the partial (running) sums of the elements in the source array, replacing any negative running sum with zero. If a lambda function is specified, the sum is computed from applying the lambda to the array elements at each position.

**Syntax**

```sql theme={null}
arrayCumSumNonNegative([func,] arr1[, arr2, ... , arrN])
```

**Arguments**

* `func` — Optional. A lambda function to apply to the array elements at each position. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `arr1` — The source array of numeric values. [`Array(T)`](/docs/reference/data-types/array)
* `[arr2, ..., arrN]` — Optional. Additional arrays of the same size, passed as arguments to the lambda function if specified. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the partial sums of the elements in the source array, with any negative running sum replaced by zero. The result type matches the input array's numeric type. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT arrayCumSumNonNegative([1, 1, -4, 1]) AS res
```

```response title=Response theme={null}
[1,2,0,1]
```

**With lambda**

```sql title=Query theme={null}
SELECT arrayCumSumNonNegative(x -> x * 2, [1, -2, 3]) AS res
```

```response title=Response theme={null}
[2,0,6]
```

## arrayDifference

Introduced in: v1.1.0

Calculates an array of differences between adjacent array elements.
The first element of the result array will be 0, the second `arr[1] - arr[0]`, the third `arr[2] - arr[1]`, etc.
The type of elements in the result array are determined by the type inference rules for subtraction (e.g. `UInt8` - `UInt8` = `Int16`).

**Syntax**

```sql theme={null}
arrayDifference(arr)
```

**Arguments**

* `arr` — Array for which to calculate differences between adjacent elements. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of differences between adjacent array elements [`UInt*`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayDifference([1, 2, 3, 4]);
```

```response title=Response theme={null}
[0,1,1,1]
```

**Example of overflow due to result type Int64**

```sql title=Query theme={null}
SELECT arrayDifference([0, 10000000000000000000]);
```

```response title=Response theme={null}
┌─arrayDifference([0, 10000000000000000000])─┐
│ [0,-8446744073709551616]                   │
└────────────────────────────────────────────┘
```

## arrayDistinct

Introduced in: v1.1.0

Returns an array containing only the distinct elements of an array.

**Syntax**

```sql theme={null}
arrayDistinct(arr)
```

**Arguments**

* `arr` — Array for which to extract distinct elements. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array containing the distinct elements [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayDistinct([1, 2, 2, 3, 1]);
```

```response title=Response theme={null}
[1,2,3]
```

## arrayDotProduct

Introduced in: v23.5.0

Returns the dot product of two arrays.

> [!NOTE]
>
> The sizes of the two vectors must be equal. Arrays and Tuples may also contain mixed element types.

**Syntax**

```sql theme={null}
arrayDotProduct(v1, v2)
```

**Arguments**

* `v1` — First vector. [`Array((U)Int* | Float* | BFloat16 | Decimal)`](/docs/reference/data-types/array) or [`Tuple((U)Int* | Float* | Decimal)`](/docs/reference/data-types/tuple)
* `v2` — Second vector. [`Array((U)Int* | Float* | BFloat16 | Decimal)`](/docs/reference/data-types/array) or [`Tuple((U)Int* | Float* | Decimal)`](/docs/reference/data-types/tuple)

**Returned value**

The dot product of the two vectors.

> [!NOTE]
>
> The return type is determined by the type of the arguments. If Arrays or Tuples contain mixed element types then the result type is the supertype.
> Two `BFloat16` arrays accumulate in and return `Float32` (the same rule as two `Float32` arrays).

[`(U)Int*`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal`](/docs/reference/data-types/decimal)

**Examples**

**Array example**

```sql title=Query theme={null}
SELECT arrayDotProduct([1, 2, 3], [4, 5, 6]) AS res, toTypeName(res);
```

```response title=Response theme={null}
32	UInt16
```

**Tuple example**

```sql title=Query theme={null}
SELECT dotProduct((1::UInt16, 2::UInt8, 3::Float32),(4::Int16, 5::Float32, 6::UInt8)) AS res, toTypeName(res);
```

```response title=Response theme={null}
32	Float64
```

## arrayElement

Introduced in: v1.1.0

Gets the element of the provided array with index `n` where `n` can be any integer type.
If the index falls outside of the bounds of an array, it returns a default value (0 for numbers, an empty string for strings, etc.),
except for arguments of a non-constant array and a constant index 0. In this case there will be an error `Array indices are 1-based`.

When `n` is an array of integers, returns an array of the elements at the specified positions (a gather operation).
This is equivalent to `arrayMap(i -> arr[i], n)`, but has a separate, more efficient implementation.
Out-of-bounds positions produce the default value, the same as for a scalar index.
The index elements may be nullable. A `NULL` index produces `NULL` (and makes the result element type nullable) when the element type can be
wrapped in `Nullable`; for element types that cannot be inside `Nullable` (such as `Array`, `Map`), a `NULL` index produces the
default value instead. This is the same behavior as for a scalar `NULL` index.

> [!NOTE]
>
> Arrays in ClickHouse are one-indexed.

Negative indexes are supported. In this case, the corresponding element is selected, numbered from the end. For example, `arr[-1]` is the last item in the array.

Operator `[n]` provides the same functionality.

The first argument may also be:

* a [`Map`](/docs/reference/data-types/map): `m['key']` returns the value stored for `key`, or the default value of the value type when the key is absent.
* a [`QBit`](/docs/reference/data-types/qbit): `q[n]` reconstructs the n-th vector element at the full precision of the QBit element type, reading only the bit planes of the stride group that contains it.
* a [`JSON`](/docs/reference/data-types/newjson) or a `Nullable(JSON)`: `json['key']` returns the value stored at the path `key`, which must be a constant string, exactly as the dot syntax `json.key` does. For a `Nullable(JSON)` the result follows the same nullability rules as `json.key`: a path that can represent `NULL` (`Dynamic`, or a typed path that can be wrapped into `Nullable`) gives `NULL` for the outer `NULL` rows, while a non-nullable typed path such as `Array` or `Map` keeps its default value there. The key may also be a constant `Nullable(String)`; a `NULL` key gives `NULL`. Nested access can be chained: `json['a']['b']`.

**Syntax**

```sql theme={null}
arrayElement(arr, n)
```

**Arguments**

* `arr` — The value to read an element from. [`Array(T)`](/docs/reference/data-types/array), [`Map(K, V)`](/docs/reference/data-types/map), [`QBit`](/docs/reference/data-types/qbit), [`JSON`](/docs/reference/data-types/newjson) or `Nullable(JSON)`. - `n` — Position of the element to get, or an array of positions. The positions may be nullable. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Array((U)Int*)`](/docs/reference/data-types/array). For a `Map` argument, a key of type `K`; for a `JSON` argument, a constant [`String`](/docs/reference/data-types/string) path.

**Returned value**

When `n` is a scalar, returns the element of type `T`. When `n` is an array, returns `Array(Nullable(T))` if the index elements are nullable and `T` can be wrapped in `Nullable`, otherwise `Array(T)`. For a `Map` returns the value of type `V`, for a `JSON` the value stored at the path. [`Any`](/docs/reference/data-types/index) or [`Array(T)`](/docs/reference/data-types/array) or [`Array(Nullable(T))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayElement(arr, 2) FROM (SELECT [1, 2, 3] AS arr)
```

```response title=Response theme={null}
2
```

**Negative indexing**

```sql title=Query theme={null}
SELECT arrayElement(arr, -1) FROM (SELECT [1, 2, 3] AS arr)
```

```response title=Response theme={null}
3
```

**Using \[n] notation**

```sql title=Query theme={null}
SELECT arr[2] FROM (SELECT [1, 2, 3] AS arr)
```

```response title=Response theme={null}
2
```

**Index out of array bounds**

```sql title=Query theme={null}
SELECT arrayElement(arr, 4) FROM (SELECT [1, 2, 3] AS arr)
```

```response title=Response theme={null}
0
```

**Array of indices**

```sql title=Query theme={null}
SELECT [10, 20, 30, 40][[2, 4, 1]]
```

```response title=Response theme={null}
[20,40,10]
```

**Map key access**

```sql title=Query theme={null}
SELECT map('a', 1, 'b', 2)['b']
```

```response title=Response theme={null}
2
```

**JSON bracket access**

```sql title=Query theme={null}
SELECT json['a'] FROM (SELECT '{"a" : 42}'::JSON AS json)
```

```response title=Response theme={null}
42
```

## arrayElementOrNull

Introduced in: v1.1.0

Gets the element of the provided array with index `n` where `n` can be any integer type.
If the index falls outside of the bounds of an array, `NULL` is returned instead of a default value,
as long as the result type can be nullable. For element types that are not already nullable and cannot be
put inside `Nullable` (such as `Array`, `Map`), the default value of the element type is returned instead.

When `n` is an array of integers, returns an array of the elements at the specified positions.
This is equivalent to `arrayMap(i -> arrayElementOrNull(arr, i), n)`, but has a separate, more efficient implementation.
Out-of-bounds positions and `NULL` indexes produce `NULL` values in the result array, following the same rule as for a scalar index.

> [!NOTE]
>
> Arrays in ClickHouse are one-indexed.

Negative indexes are supported. In this case, it selects the corresponding element numbered from the end. For example, `arr[-1]` is the last item in the array.

The first argument may also be a [`Map`](/docs/reference/data-types/map): an absent key gives `NULL` instead of the default value of the value type, as long as that type can be wrapped in `Nullable`.
[`JSON`](/docs/reference/data-types/newjson) is not supported here, use `arrayElement` instead.

**Syntax**

```sql theme={null}
arrayElementOrNull(arr, n)
```

**Arguments**

* `arr` — The value to read an element from. [`Array(T)`](/docs/reference/data-types/array) or [`Map(K, V)`](/docs/reference/data-types/map). - `n` — Position of the element to get, or an array of positions. The positions may be nullable. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Array((U)Int*)`](/docs/reference/data-types/array). For a `Map` argument, a key of type `K`.

**Returned value**

When `n` is a scalar, returns `Nullable(T)` if `T` can be wrapped in `Nullable`, otherwise `T`. When `n` is an array, returns `Array(Nullable(T))` if `T` can be wrapped in `Nullable`, otherwise `Array(T)`. For a `Map` the same rule applies to the value type `V`. [`Any`](/docs/reference/data-types/index) or [`Nullable(T)`](/docs/reference/data-types/nullable) or [`Array(T)`](/docs/reference/data-types/array) or [`Array(Nullable(T))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayElementOrNull(arr, 2) FROM (SELECT [1, 2, 3] AS arr)
```

```response title=Response theme={null}
2
```

**Negative indexing**

```sql title=Query theme={null}
SELECT arrayElementOrNull(arr, -1) FROM (SELECT [1, 2, 3] AS arr)
```

```response title=Response theme={null}
3
```

**Index out of array bounds**

```sql title=Query theme={null}
SELECT arrayElementOrNull(arr, 4) FROM (SELECT [1, 2, 3] AS arr)
```

```response title=Response theme={null}
\N
```

**Array of indices**

```sql title=Query theme={null}
SELECT arrayElementOrNull([10, 20, 30], [1, 5, 2])
```

```response title=Response theme={null}
[10,NULL,20]
```

**Absent map key**

```sql title=Query theme={null}
SELECT arrayElementOrNull(map('a', 1), 'z')
```

```response title=Response theme={null}
\N
```

## arrayEnumerate

Introduced in: v1.1.0

Returns the array `[1, 2, 3, ..., length (arr)]`

This function is normally used with the [`ARRAY JOIN`](/docs/reference/statements/select/array-join) clause. It allows counting something just
once for each array after applying `ARRAY JOIN`.
This function can also be used in higher-order functions. For example, you can use it to get array indexes for elements that match a condition.

**Syntax**

```sql theme={null}
arrayEnumerate(arr)
```

**Arguments**

* `arr` — The array to enumerate. [`Array`](/docs/reference/data-types/array)

**Returned value**

Returns the array `[1, 2, 3, ..., length (arr)]`. [`Array(UInt32)`](/docs/reference/data-types/array)

**Examples**

**Basic example with ARRAY JOIN**

```sql title=Query theme={null}
CREATE TABLE test
(
    `id` UInt8,
    `tag` Array(String),
    `version` Array(String)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO test VALUES (1, ['release-stable', 'dev', 'security'], ['2.4.0', '2.6.0-alpha', '2.4.0-sec1']);

SELECT
    id,
    tag,
    version,
    seq
FROM test
ARRAY JOIN
    tag,
    version,
    arrayEnumerate(tag) AS seq
```

```response title=Response theme={null}
┌─id─┬─tag────────────┬─version─────┬─seq─┐
│  1 │ release-stable │ 2.4.0       │   1 │
│  1 │ dev            │ 2.6.0-alpha │   2 │
│  1 │ security       │ 2.4.0-sec1  │   3 │
└────┴────────────────┴─────────────┴─────┘
```

## arrayEnumerateDense

Introduced in: v18.12.0

Returns an array of the same size as the source array, indicating where each element first appears in the source array.

**Syntax**

```sql theme={null}
arrayEnumerateDense(arr)
```

**Arguments**

* `arr` — The array to enumerate. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the same size as `arr`, indicating where each element first appears in the source array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayEnumerateDense([10, 20, 10, 30])
```

```response title=Response theme={null}
[1,2,1,3]
```

## arrayEnumerateDenseRanked

Introduced in: v20.1.0

Returns an array the same size as the source array, indicating where each element first appears in the source array. It allows for enumeration of a multidimensional array with the ability to specify how deep to look inside the array.

**Syntax**

```sql theme={null}
arrayEnumerateDenseRanked(clear_depth, arr, max_array_depth)
```

**Arguments**

* `clear_depth` — Enumerate elements at the specified level separately. Must be less than or equal to `max_arr_depth`. [`UInt*`](/docs/reference/data-types/int-uint)
* `arr` — N-dimensional array to enumerate. [`Array(T)`](/docs/reference/data-types/array)
* `max_array_depth` — The maximum effective depth. Must be less than or equal to the depth of `arr`. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an array denoting where each element first appears in the source array [`Array`](/docs/reference/data-types/array)

**Examples**

**Basic usage**

```sql title=Query theme={null}
-- With clear_depth=1 and max_array_depth=1, the result is identical to what arrayEnumerateDense would give.

SELECT arrayEnumerateDenseRanked(1,[10, 20, 10, 30],1);
```

```response title=Response theme={null}
[1,2,1,3]
```

**Usage with a multidimensional array**

```sql title=Query theme={null}
-- In this example, arrayEnumerateDenseRanked is used to obtain an array indicating, for each element of the
-- multidimensional array, what its position is among elements of the same value.
-- For the first row of the passed array, [10, 10, 30, 20], the corresponding first row of the result is [1, 1, 2, 3],
-- indicating that 10 is the first number encountered in position 1 and 2, 30 the second number encountered in position 3
-- and 20 is the third number encountered in position 4.
-- For the second row, [40, 50, 10, 30], the corresponding second row of the result is [4,5,1,2], indicating that 40
-- and 50 are the fourth and fifth numbers encountered in position 1 and 2 of that row, that another 10
-- (the first encountered number) is in position 3 and 30 (the second number encountered) is in the last position.

SELECT arrayEnumerateDenseRanked(1,[[10,10,30,20],[40,50,10,30]],2);
```

```response title=Response theme={null}
[[1,1,2,3],[4,5,1,2]]
```

**Example with increased clear\_depth**

```sql title=Query theme={null}
-- Changing clear_depth=2 results in the enumeration occurring separately for each row anew.

SELECT arrayEnumerateDenseRanked(2,[[10,10,30,20],[40,50,10,30]],2);
```

```response title=Response theme={null}
[[1,1,2,3],[1,2,3,4]]
```

## arrayEnumerateUniq

Introduced in: v1.1.0

Returns an array the same size as the source array, indicating for each element what its position is among elements with the same value.

This function is useful when using `ARRAY JOIN` and aggregation of array elements.

The function can take multiple arrays of the same size as arguments. In this case, uniqueness is considered for tuples of elements in the same positions in all the arrays.

**Syntax**

```sql theme={null}
arrayEnumerateUniq(arr1[, arr2, ... , arrN])
```

**Arguments**

* `arr1` — First array to process. [`Array(T)`](/docs/reference/data-types/array)
* `arr2, ...` — Optional. Additional arrays of the same size for tuple uniqueness. [`Array(UInt32)`](/docs/reference/data-types/array)

**Returned value**

Returns an array where each element is the position among elements with the same value or tuple. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT arrayEnumerateUniq([10, 20, 10, 30]);
```

```response title=Response theme={null}
[1,1,2,1]
```

**Multiple arrays**

```sql title=Query theme={null}
SELECT arrayEnumerateUniq([1, 1, 1, 2, 2, 2], [1, 1, 2, 1, 1, 2]);
```

```response title=Response theme={null}
[1,2,1,1,2,1]
```

**ARRAY JOIN aggregation**

```sql title=Query theme={null}
-- Each goal ID has a calculation of the number of conversions (each element in the Goals nested data structure is a goal that was reached, which we refer to as a conversion)
-- and the number of sessions. Without ARRAY JOIN, we would have counted the number of sessions as sum(Sign). But in this particular case,
-- the rows were multiplied by the nested Goals structure, so in order to count each session one time after this, we apply a condition to the
-- value of the arrayEnumerateUniq(Goals.ID) function.

CREATE TABLE visits (CounterID UInt32, Sign Int8, Goals Nested(ID UInt32)) ENGINE = Memory;

INSERT INTO visits VALUES
    (160656, 1, [53225, 53225, 56600]),
    (160656, 1, [53225, 2825062]),
    (160656, 1, [56600, 56600, 2825062]),
    (160657, 1, [53225]);

SELECT
    Goals.ID AS GoalID,
    sum(Sign) AS Reaches,
    sumIf(Sign, num = 1) AS Visits
FROM visits
ARRAY JOIN
    Goals,
    arrayEnumerateUniq(Goals.ID) AS num
WHERE CounterID = 160656
GROUP BY GoalID
ORDER BY Reaches DESC, GoalID
LIMIT 10
```

```response title=Response theme={null}
┌──GoalID─┬─Reaches─┬─Visits─┐
│   53225 │       3 │      2 │
│   56600 │       3 │      2 │
│ 2825062 │       2 │      2 │
└─────────┴─────────┴────────┘
```

## arrayEnumerateUniqRanked

Introduced in: v20.1.0

Returns an array (or multi-dimensional array) with the same dimensions as the source array,
indicating for each element what it's position is among elements with the same value.
It allows for enumeration of a multi-dimensional array with the ability to specify how deep to look inside the array.

**Syntax**

```sql theme={null}
arrayEnumerateUniqRanked(clear_depth, arr, max_array_depth)
```

**Arguments**

* `clear_depth` — Enumerate elements at the specified level separately. Positive integer less than or equal to `max_arr_depth`. [`UInt*`](/docs/reference/data-types/int-uint)
* `arr` — N-dimensional array to enumerate. [`Array(T)`](/docs/reference/data-types/array)
* `max_array_depth` — The maximum effective depth. Positive integer less than or equal to the depth of `arr`. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns an N-dimensional array the same size as `arr` with each element showing the position of that element in relation to other elements of the same value. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Example 1**

```sql title=Query theme={null}
-- With clear_depth=1 and max_array_depth=1, the result of arrayEnumerateUniqRanked
-- is identical to that which arrayEnumerateUniq would give for the same array.

SELECT arrayEnumerateUniqRanked(1, [1, 2, 1], 1);
```

```response title=Response theme={null}
[1,1,2]
```

**Example 2**

```sql title=Query theme={null}
-- with clear_depth=1 and max_array_depth=1, the result of arrayEnumerateUniqRanked
-- is identical to that which arrayEnumerateUniqwould give for the same array.

SELECT arrayEnumerateUniqRanked(1, [[1, 2, 3], [2, 2, 1], [3]], 2);
```

```response title=Response theme={null}
[[1,1,1],[2,3,2],[2]]
```

**Example 3**

```sql title=Query theme={null}
-- In this example, arrayEnumerateUniqRanked is used to obtain an array indicating,
-- for each element of the multidimensional array, what its position is among elements
-- of the same value. For the first row of the passed array, [1, 2, 3], the corresponding
-- result is [1, 1, 1], indicating that this is the first time 1, 2 and 3 are encountered.
-- For the second row of the provided array, [2, 2, 1], the corresponding result is [2, 3, 3],
-- indicating that 2 is encountered for a second and third time, and 1 is encountered
-- for the second time. Likewise, for the third row of the provided array [3] the
-- corresponding result is [2] indicating that 3 is encountered for the second time.

SELECT arrayEnumerateUniqRanked(1, [[1, 2, 3], [2, 2, 1], [3]], 2);
```

```response title=Response theme={null}
[[1,1,1],[2,3,2],[2]]
```

**Example 4**

```sql title=Query theme={null}
-- Changing clear_depth=2, results in elements being enumerated separately for each row.
SELECT arrayEnumerateUniqRanked(2,[[1, 2, 3],[2, 2, 1],[3]], 2);
```

```response title=Response theme={null}
[[1,1,1],[1,2,1],[1]]
```

## arrayExcept

Introduced in: v25.9.0

Returns an array containing elements from `source` that are not present in `except`, preserving the original order.

This function performs a set difference operation between two arrays. For each element in `source`, it checks if the element exists in `except` (using exact comparison). If not, the element is included in the result.

The operation maintains these properties:

1. Order of elements from `source` is preserved
2. Duplicates in `source` are preserved if they don't exist in `except`
3. NULL is handled as a separate value

**Syntax**

```sql theme={null}
arrayExcept(source, except)
```

**Arguments**

* `source` — The source array containing elements to filter.  [`Array(T)`](/docs/reference/data-types/array)
* `except` — The array containing elements to exclude from the result.  [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the same type as the input array containing elements from `source` that weren't found in `except`.  [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**basic**

```sql title=Query theme={null}
SELECT arrayExcept([1, 2, 3, 2, 4], [3, 5])
```

```response title=Response theme={null}
[1,2,2,4]
```

**with\_nulls1**

```sql title=Query theme={null}
SELECT arrayExcept([1, NULL, 2, NULL], [2])
```

```response title=Response theme={null}
[1,NULL,NULL]
```

**with\_nulls2**

```sql title=Query theme={null}
SELECT arrayExcept([1, NULL, 2, NULL], [NULL, 2, NULL])
```

```response title=Response theme={null}
[1]
```

**strings**

```sql title=Query theme={null}
SELECT arrayExcept(['apple', 'banana', 'cherry'], ['banana', 'date'])
```

```response title=Response theme={null}
['apple','cherry']
```

## arrayExists

Introduced in: v1.1.0

Returns `1` if there is at least one element in a source array for which `func(x[, y1, y2, ... yN])` returns true. Otherwise, it returns `0`.

**Syntax**

```sql theme={null}
arrayExists(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns `1` if the lambda function returns true for at least one element, `0` otherwise [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayExists(x, y -> x=y, [1, 2, 3], [0, 0, 0])
```

```response title=Response theme={null}
0
```

## arrayFill

Introduced in: v20.1.0

The `arrayFill` function sequentially processes a source array from the first element
to the last, evaluating a lambda condition at each position using elements from
the source and condition arrays. When the lambda function evaluates to false at
position i, the function replaces that element with the element at position i-1
from the current state of the array. The first element is always preserved
regardless of any condition.

**Syntax**

```sql theme={null}
arrayFill(func(x [, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x [, y1, ..., yN])` — A lambda function `func(x [, y1, y2, ... yN]) → F(x [, y1, y2, ... yN])` which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Example with single array**

```sql title=Query theme={null}
SELECT arrayFill(x -> not isNull(x), [1, null, 2, null]) AS res
```

```response title=Response theme={null}
[1,1,2,2]
```

**Example with two arrays**

```sql title=Query theme={null}
SELECT arrayFill(x, y, z -> x > y AND x < z, [5, 3, 6, 2], [4, 7, 1, 3], [10, 2, 8, 5]) AS res
```

```response title=Response theme={null}
[5,5,6,6]
```

## arrayFilter

Introduced in: v1.1.0

Returns an array containing only the elements in the source array for which a lambda function returns true.

**Syntax**

```sql theme={null}
arrayFilter(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])]
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns a subset of the source array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Example 1**

```sql title=Query theme={null}
SELECT arrayFilter(x -> x LIKE '%World%', ['Hello', 'abc World']) AS res
```

```response title=Response theme={null}
['abc World']
```

**Example 2**

```sql title=Query theme={null}
SELECT
    arrayFilter(
        (i, x) -> x LIKE '%World%',
        arrayEnumerate(arr),
        ['Hello', 'abc World'] AS arr)
    AS res
```

```response title=Response theme={null}
[2]
```

## arrayFirst

Introduced in: v1.1.0

Returns the first element in the source array for which `func(x[, y1, y2, ... yN])` returns true, otherwise it returns a default value.

**Syntax**

```sql theme={null}
arrayFirst(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [Lambda function](/docs/reference/functions/regular-functions/overview.md#arrow-operator-and-lambda). - `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array). - `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Returns the first element of the source array for which `λ` is true, otherwise returns the default value of `T`.

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayFirst(x, y -> x=y, ['a', 'b', 'c'], ['c', 'b', 'a'])
```

```response title=Response theme={null}
b
```

**No match**

```sql title=Query theme={null}
SELECT arrayFirst(x, y -> x=y, [0, 1, 2], [3, 3, 3]) AS res, toTypeName(res)
```

```response title=Response theme={null}
0	UInt8
```

## arrayFirstIndex

Introduced in: v1.1.0

Returns the index of the first element in the source array for which `func(x[, y1, y2, ... yN])` returns true, otherwise it returns '0'.

**Syntax**

```sql theme={null}
arrayFirstIndex(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [Lambda function](/docs/reference/functions/regular-functions/overview.md#arrow-operator-and-lambda). - `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array). - `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Returns the index of the first element of the source array for which `func` is true, otherwise returns `0` [`UInt32`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayFirstIndex(x, y -> x=y, ['a', 'b', 'c'], ['c', 'b', 'a'])
```

```response title=Response theme={null}
2
```

**No match**

```sql title=Query theme={null}
SELECT arrayFirstIndex(x, y -> x=y, ['a', 'b', 'c'], ['d', 'e', 'f'])
```

```response title=Response theme={null}
0
```

## arrayFirstOrNull

Introduced in: v1.1.0

Returns the first element in the source array for which `func(x[, y1, y2, ... yN])` returns true, otherwise it returns `NULL`.

**Syntax**

```sql theme={null}
arrayFirstOrNull(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the first element of the source array for which `func` is true, otherwise returns `NULL`.

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayFirstOrNull(x, y -> x=y, ['a', 'b', 'c'], ['c', 'b', 'a'])
```

```response title=Response theme={null}
b
```

**No match**

```sql title=Query theme={null}
SELECT arrayFirstOrNull(x, y -> x=y, [0, 1, 2], [3, 3, 3]) AS res, toTypeName(res)
```

```response title=Response theme={null}
\N	Nullable(UInt8)
```

## arrayFlatten

Introduced in: v20.1.0

Converts an array of arrays to a flat array.

Function:

* Applies to any depth of nested arrays.
* Does not change arrays that are already flat.

The flattened array contains all the elements from all source arrays.

**Syntax**

```sql theme={null}
arrayFlatten(arr)
```

**Aliases**: `flatten`

**Arguments**

* `arr` — A multidimensional array. [`Array(Array(T))`](/docs/reference/data-types/array)

**Returned value**

Returns a flattened array from the multidimensional array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayFlatten([[[1]], [[2], [3]]]);
```

```response title=Response theme={null}
[1,2,3]
```

## arrayFlattenedLength

Introduced in: v26.9.0

Returns the total number of elements of a multidimensional array, as if it was flattened with the [`arrayFlatten`](/docs/reference/functions/regular-functions/array-functions#arrayFlatten) function.

Function:

* Applies to any depth of nested arrays.
* Is equivalent to [`length`](/docs/reference/functions/regular-functions/array-functions#length) for arrays that are already flat.
* Follows only `Array` nesting. The elements are counted at the first level that is not an array, so elements of a nested [`Map`](/docs/reference/data-types/map), [`Tuple`](/docs/reference/data-types/tuple), [`Dynamic`](/docs/reference/data-types/dynamic) or [`Variant`](/docs/reference/data-types/variant) are not counted individually, even when they hold arrays themselves.

This is the equivalent of `cardinality` in PostgreSQL, whereas in ClickHouse `cardinality` is an alias of `length` and counts only the elements of the outermost array.

**Syntax**

```sql theme={null}
arrayFlattenedLength(arr)
```

**Arguments**

* `arr` — A possibly multidimensional array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the number of elements of the array after all nested arrays are flattened. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Nested array**

```sql title=Query theme={null}
SELECT arrayFlattenedLength([[1, 2], [3, 4]]);
```

```response title=Response theme={null}
4
```

**Deeper nesting**

```sql title=Query theme={null}
SELECT arrayFlattenedLength([[[1]], [[2], [3]]]);
```

```response title=Response theme={null}
3
```

**Flat array**

```sql title=Query theme={null}
SELECT arrayFlattenedLength([1, 2, 3]);
```

```response title=Response theme={null}
3
```

**Non-array elements are not traversed**

```sql title=Query theme={null}
SELECT arrayFlattenedLength([map('a', [1, 2, 3])]);
```

```response title=Response theme={null}
1
```

## arrayFold

Introduced in: v23.10.0

Applies a lambda function to one or more equally-sized arrays and collects the result in an accumulator.

**Syntax**

```sql theme={null}
arrayFold(λ(acc, x1 [, x2, x3, ... xN]), arr1 [, arr2, arr3, ... arrN], acc)
```

**Arguments**

* `λ(x, x1 [, x2, x3, ... xN])` — A lambda function `λ(acc, x1 [, x2, x3, ... xN]) → F(acc, x1 [, x2, x3, ... xN])` where `F` is an operation applied to `acc` and array values from `x` with the result of `acc` re-used. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `arr1 [, arr2, arr3, ... arrN]` — N arrays over which to operate. [`Array(T)`](/docs/reference/data-types/array)
* `acc` — Accumulator value with the same type as the return type of the Lambda function.

**Returned value**

Returns the final `acc` value.

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayFold(acc,x -> acc + x*2, [1, 2, 3, 4], 3::Int64) AS res;
```

```response title=Response theme={null}
23
```

**Fibonacci sequence**

```sql title=Query theme={null}
SELECT arrayFold(acc, x -> (acc.2, acc.2 + acc.1),range(number),(1::Int64, 0::Int64)).1 AS fibonacci FROM numbers(1,10);
```

```response title=Response theme={null}
┌─fibonacci─┐
│         0 │
│         1 │
│         1 │
│         2 │
│         3 │
│         5 │
│         8 │
│        13 │
│        21 │
│        34 │
└───────────┘
```

**Example using multiple arrays**

```sql title=Query theme={null}
SELECT arrayFold(
(acc, x, y) -> acc + (x * y),
[1, 2, 3, 4],
[10, 20, 30, 40],
0::Int64
) AS res;
```

```response title=Response theme={null}
300
```

## arrayIntersect

Introduced in: v1.1.0

Takes multiple arrays and returns an array with elements which are present in all source arrays. The result contains only unique values.

**Syntax**

```sql theme={null}
arrayIntersect(arr, arr1, ..., arrN)
```

**Arguments**

* `arrN` — N arrays from which to make the new array. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Returns an array with distinct elements that are present in all N arrays [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT
arrayIntersect([1, 2], [1, 3], [2, 3]) AS empty_intersection,
arrayIntersect([1, 2], [1, 3], [1, 4]) AS non_empty_intersection
```

```response title=Response theme={null}
┌─empty_intersection─┬─non_empty_intersection─┐
│ []                 │ [1]                    │
└────────────────────┴────────────────────────┘
```

## arrayJaccardIndex

Introduced in: v23.7.0

Returns the [Jaccard index](https://en.wikipedia.org/wiki/Jaccard_index) of two arrays.

**Syntax**

```sql theme={null}
arrayJaccardIndex(arr_x, arr_y)
```

**Arguments**

* `arr_x` — First array. [`Array(T)`](/docs/reference/data-types/array)
* `arr_y` — Second array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the Jaccard index of `arr_x` and `arr_y` [`Float64`](/docs/reference/data-types/float)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayJaccardIndex([1, 2], [2, 3]) AS res
```

```response title=Response theme={null}
0.3333333333333333
```

## arrayJoin

Introduced in: v1.1.0

The `arrayJoin` function takes a row that contains an array and unfolds it, generating multiple rows – one for each element in the array.
This is in contrast to Regular Functions in ClickHouse which map input values to output values within the same row,
and Aggregate Functions which take a group of rows and "compress" or "reduce" them into a single summary row
(or a single value within a summary row if used with `GROUP BY`).

All the values in the columns are simply copied, except the values in the column where this function is applied;
these are replaced with the corresponding array value.

`unnest` (since version 26.5) is a case-insensitive alias of `arrayJoin` in function-call form (`SELECT unnest(arr)`). PostgreSQL table-source syntax is not supported (`FROM unnest(...)`, `CROSS JOIN UNNEST(...)` and `LATERAL unnest(...)`). Use the `ARRAY JOIN` clause for those queries. `JOIN LATERAL` over a correlated subquery is a separate experimental feature and does not make `unnest` usable as a table source.

`arrayJoin`, including via its `unnest` alias, cannot be used in a `JOIN ON` condition that is evaluated during the join, because such a condition must
preserve the number of rows. A condition that applies to one side only, and an equality key over `arrayJoin`, are
extracted before the join and are unaffected. A non-disjunctive `ALL INNER JOIN` condition is also unaffected,
because there the condition is applied after the join instead.
Where the expansion depends on one side only, move it into an `ARRAY JOIN` in a subquery before the join; a condition whose `arrayJoin` argument reads columns from both sides has to be restructured.

> [!NOTE]
>
> This function is non-deterministic: it can return different results for the same arguments.

**Syntax**

```sql theme={null}
arrayJoin(arr)
```

**Aliases**: `unnest`

**Arguments**

* `arr` — An array to unfold. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns a set of rows unfolded from `arr`.

**Examples**

**Basic usage**

```sql title=Query theme={null}
SELECT arrayJoin([1, 2, 3] AS src) AS dst, 'Hello', src
```

```response title=Response theme={null}
┌─dst─┬─'Hello'─┬─src─────┐
│   1 │ Hello   │ [1,2,3] │
│   2 │ Hello   │ [1,2,3] │
│   3 │ Hello   │ [1,2,3] │
└─────┴─────────┴─────────┘
```

**arrayJoin affects all sections of the query**

```sql title=Query theme={null}
-- The arrayJoin function affects all sections of the query, including the WHERE section. Notice the result 2, even though the subquery returned 1 row.

SELECT sum(1) AS impressions
FROM
(
    SELECT ['Istanbul', 'Berlin', 'Bobruisk'] AS cities
)
WHERE arrayJoin(cities) IN ['Istanbul', 'Berlin'];
```

```response title=Response theme={null}
┌─impressions─┐
│           2 │
└─────────────┘
```

**Using multiple arrayJoin functions**

```sql title=Query theme={null}
-- A query can use multiple arrayJoin functions. In this case, the transformation is performed multiple times and the rows are multiplied.

SELECT
    sum(1) AS impressions,
    arrayJoin(cities) AS city,
    arrayJoin(browsers) AS browser
FROM
(
    SELECT
        ['Istanbul', 'Berlin', 'Bobruisk'] AS cities,
        ['Firefox', 'Chrome', 'Chrome'] AS browsers
)
GROUP BY
    2,
    3
ORDER BY
    city,
    browser
```

```response title=Response theme={null}
┌─impressions─┬─city─────┬─browser─┐
│           2 │ Berlin   │ Chrome  │
│           1 │ Berlin   │ Firefox │
│           2 │ Bobruisk │ Chrome  │
│           1 │ Bobruisk │ Firefox │
│           2 │ Istanbul │ Chrome  │
│           1 │ Istanbul │ Firefox │
└─────────────┴──────────┴─────────┘
```

**Unexpected results due to optimizations**

```sql title=Query theme={null}
-- Using multiple arrayJoin with the same expression may not produce the expected result due to optimizations.
-- For these cases, consider modifying the repeated array expression with extra operations that do not affect join result.
-- e.g. arrayJoin(arraySort(arr)), arrayJoin(arrayConcat(arr, []))

SELECT
    arrayJoin(dice) as first_throw,
    /* arrayJoin(dice) as second_throw */ -- is technically correct, but will annihilate result set
    arrayJoin(arrayConcat(dice, [])) as second_throw -- intentionally changed expression to force re-evaluation
FROM (
    SELECT [1, 2, 3, 4, 5, 6] as dice
);
```

```response title=Response theme={null}
┌─first_throw─┬─second_throw─┐
│           1 │            1 │
│           1 │            2 │
│           1 │            3 │
│           1 │            4 │
│           1 │            5 │
│           1 │            6 │
│           2 │            1 │
│           2 │            2 │
│           2 │            3 │
│           2 │            4 │
│           2 │            5 │
│           2 │            6 │
│           3 │            1 │
│           3 │            2 │
│           3 │            3 │
│           3 │            4 │
│           3 │            5 │
│           3 │            6 │
│           4 │            1 │
│           4 │            2 │
│           4 │            3 │
│           4 │            4 │
│           4 │            5 │
│           4 │            6 │
│           5 │            1 │
│           5 │            2 │
│           5 │            3 │
│           5 │            4 │
│           5 │            5 │
│           5 │            6 │
│           6 │            1 │
│           6 │            2 │
│           6 │            3 │
│           6 │            4 │
│           6 │            5 │
│           6 │            6 │
└─────────────┴──────────────┘
```

**Using the ARRAY JOIN syntax**

```sql title=Query theme={null}
-- Note the ARRAY JOIN syntax in the `SELECT` query below, which provides broader possibilities.
-- ARRAY JOIN allows you to convert multiple arrays with the same number of elements at a time.

SELECT
    sum(1) AS impressions,
    city,
    browser
FROM
(
    SELECT
        ['Istanbul', 'Berlin', 'Bobruisk'] AS cities,
        ['Firefox', 'Chrome', 'Chrome'] AS browsers
)
ARRAY JOIN
    cities AS city,
    browsers AS browser
GROUP BY
    2,
    3
ORDER BY
    2,
    3
```

```response title=Response theme={null}
┌─impressions─┬─city─────┬─browser─┐
│           1 │ Berlin   │ Chrome  │
│           1 │ Bobruisk │ Chrome  │
│           1 │ Istanbul │ Firefox │
└─────────────┴──────────┴─────────┘
```

**Using Tuple**

```sql title=Query theme={null}
-- You can also use Tuple

SELECT
    sum(1) AS impressions,
    (arrayJoin(arrayZip(cities, browsers)) AS t).1 AS city,
    t.2 AS browser
FROM
(
    SELECT
        ['Istanbul', 'Berlin', 'Bobruisk'] AS cities,
        ['Firefox', 'Chrome', 'Chrome'] AS browsers
)
GROUP BY
    2,
    3
ORDER BY
    2,
    3
```

```response title=Response theme={null}
┌─impressions─┬─city─────┬─browser─┐
│           1 │ Berlin   │ Chrome  │
│           1 │ Bobruisk │ Chrome  │
│           1 │ Istanbul │ Firefox │
└─────────────┴──────────┴─────────┘
```

## arrayLast

Introduced in: v1.1.0

Returns the last element in the source array for which a lambda `func(x [, y1, y2, ... yN])` returns true, otherwise it returns a default value.

**Syntax**

```sql theme={null}
arrayLast(func(x[, y1, ..., yN]), source[, cond1, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [Lambda function](/docs/reference/functions/regular-functions/overview.md#arrow-operator-and-lambda). - `source` — The source array to process. [`Array(T)`](/docs/reference/data-types/array). - `[, cond1, ... , condN]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Returns the last element of the source array for which `func` is true, otherwise returns the default value of `T`.

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayLast(x, y -> x=y, ['a', 'b', 'c'], ['a', 'b', 'c'])
```

```response title=Response theme={null}
c
```

**No match**

```sql title=Query theme={null}
SELECT arrayFirst(x, y -> x=y, [0, 1, 2], [3, 3, 3]) AS res, toTypeName(res)
```

```response title=Response theme={null}
0	UInt8
```

## arrayLastIndex

Introduced in: v1.1.0

Returns the index of the last element in the source array for which `func(x[, y1, y2, ... yN])` returns true, otherwise it returns '0'.

**Syntax**

```sql theme={null}
arrayLastIndex(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the index of the last element of the source array for which `func` is true, otherwise returns `0` [`UInt32`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayLastIndex(x, y -> x=y, ['a', 'b', 'c'], ['a', 'b', 'c']);
```

```response title=Response theme={null}
3
```

**No match**

```sql title=Query theme={null}
SELECT arrayLastIndex(x, y -> x=y, ['a', 'b', 'c'], ['d', 'e', 'f']);
```

```response title=Response theme={null}
0
```

## arrayLastOrNull

Introduced in: v1.1.0

Returns the last element in the source array for which a lambda `func(x [, y1, y2, ... yN])` returns true, otherwise it returns `NULL`.

**Syntax**

```sql theme={null}
arrayLastOrNull(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x [, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [Lambda function](/docs/reference/functions/regular-functions/overview.md#arrow-operator-and-lambda). - `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array). - `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Returns the last element of the source array for which `λ` is not true, otherwise returns `NULL`.

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayLastOrNull(x, y -> x=y, ['a', 'b', 'c'], ['a', 'b', 'c'])
```

```response title=Response theme={null}
c
```

**No match**

```sql title=Query theme={null}
SELECT arrayLastOrNull(x, y -> x=y, [0, 1, 2], [3, 3, 3]) AS res, toTypeName(res)
```

```response title=Response theme={null}
\N	Nullable(UInt8)
```

## arrayLevenshteinDistance

Introduced in: v25.4.0

Calculates the Levenshtein distance for two arrays.

**Syntax**

```sql theme={null}
arrayLevenshteinDistance(from, to)
```

**Arguments**

* `from` — The first array. [`Array(T)`](/docs/reference/data-types/array). - `to` — The second array. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Levenshtein distance between the first and the second arrays. [`Float64`](/docs/reference/data-types/float)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayLevenshteinDistance([1, 2, 4], [1, 2, 3])
```

```response title=Response theme={null}
1
```

## arrayLevenshteinDistanceWeighted

Introduced in: v25.4.0

Calculates Levenshtein distance for two arrays with custom weights for each element.
The number of elements for the array and its weights should match.

**Syntax**

```sql theme={null}
arrayLevenshteinDistanceWeighted(from, to, from_weights, to_weights)
```

**Arguments**

* `from` — first array. [`Array(T)`](/docs/reference/data-types/array). - `to` — second array. [`Array(T)`](/docs/reference/data-types/array). - `from_weights` — weights for the first array. [`Array((U)Int*|Float*)`](/docs/reference/data-types/array)
* `to_weights` — weights for the second array. [`Array((U)Int*|Float*)`](/docs/reference/data-types/array)

**Returned value**

Levenshtein distance between the first and the second arrays with custom weights for each element [`Float64`](/docs/reference/data-types/float)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayLevenshteinDistanceWeighted(['A', 'B', 'C'], ['A', 'K', 'L'], [1.0, 2, 3], [3.0, 4, 5])
```

```response title=Response theme={null}
14
```

## arrayMap

Introduced in: v1.1.0

Returns an array obtained from the original arrays by applying a lambda function to each element.

**Syntax**

```sql theme={null}
arrayMap(func, arr)
```

**Arguments**

* `func` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `arr` — N arrays to process. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array from the lambda results [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayMap(x -> (x + 2), [1, 2, 3]) as res;
```

```response title=Response theme={null}
[3,4,5]
```

**Creating a tuple of elements from different arrays**

```sql title=Query theme={null}
SELECT arrayMap((x, y) -> (x, y), [1, 2, 3], [4, 5, 6]) AS res
```

```response title=Response theme={null}
[(1,4),(2,5),(3,6)]
```

## arrayMax

Introduced in: v21.1.0

Returns the maximum element in the source array.

If a lambda function `func` is specified, returns the maximum element of the lambda results.

**Syntax**

```sql theme={null}
arrayMax([func(x[, y1, ..., yN])], source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — Optional. A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the maximum element in the source array, or the maximum element of the lambda results if provided.

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT arrayMax([5, 3, 2, 7]);
```

```response title=Response theme={null}
7
```

**Usage with lambda function**

```sql title=Query theme={null}
SELECT arrayMax(x, y -> x/y, [4, 8, 12, 16], [1, 2, 1, 2]);
```

```response title=Response theme={null}
12
```

## arrayMaxIndex

Introduced in: v26.10.0

Returns the 1-based index of the maximum element in the source array, or `0` if the array is empty.

If a lambda function `func` is specified, returns the index of the element corresponding to the maximum lambda result. If multiple elements have the same maximum value, returns the index of the first one.

**Syntax**

```sql theme={null}
arrayMaxIndex([func(x[, y1, ..., yN])], source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — Optional. A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `cond1_arr, ...` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the 1-based index of the first maximum element, or `0` for an empty array. [`UInt32`](/docs/reference/data-types/int-uint)

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT arrayMaxIndex([5, 3, 2, 7]);
```

```response title=Response theme={null}
4
```

**First equal maximum**

```sql title=Query theme={null}
SELECT arrayMaxIndex([5, 7, 7, 3]);
```

```response title=Response theme={null}
2
```

**Usage with lambda function**

```sql title=Query theme={null}
SELECT arrayMaxIndex(x, y -> x/y, [4, 8, 12, 16], [1, 2, 1, 2]);
```

```response title=Response theme={null}
3
```

## arrayMin

Introduced in: v21.1.0

Returns the minimum element in the source array.

If a lambda function `func` is specified, returns the minimum element of the lambda results.

**Syntax**

```sql theme={null}
arrayMin([func(x[, y1, ..., yN])], source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — Optional. A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `cond1_arr, ...` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the minimum element in the source array, or the minimum element of the lambda results if provided.

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT arrayMin([5, 3, 2, 7]);
```

```response title=Response theme={null}
2
```

**Usage with lambda function**

```sql title=Query theme={null}
SELECT arrayMin(x, y -> x/y, [4, 8, 12, 16], [1, 2, 1, 2]);
```

```response title=Response theme={null}
4
```

## arrayMinIndex

Introduced in: v26.10.0

Returns the 1-based index of the minimum element in the source array, or `0` if the array is empty.

If a lambda function `func` is specified, returns the index of the element corresponding to the minimum lambda result. If multiple elements have the same minimum value, returns the index of the first one.

**Syntax**

```sql theme={null}
arrayMinIndex([func(x[, y1, ..., yN])], source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — Optional. A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `cond1_arr, ...` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the 1-based index of the first minimum element, or `0` for an empty array. [`UInt32`](/docs/reference/data-types/int-uint)

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT arrayMinIndex([5, 3, 2, 7]);
```

```response title=Response theme={null}
3
```

**First equal minimum**

```sql title=Query theme={null}
SELECT arrayMinIndex([5, 3, 3, 7]);
```

```response title=Response theme={null}
2
```

**Usage with lambda function**

```sql title=Query theme={null}
SELECT arrayMinIndex(x, y -> x/y, [4, 8, 12, 16], [1, 2, 1, 2]);
```

```response title=Response theme={null}
1
```

## arrayNormalizedGini

Introduced in: v25.1.0

Calculates the normalized Gini coefficient.

**Syntax**

```sql theme={null}
arrayNormalizedGini(predicted, label)
```

**Arguments**

* `predicted` — The predicted value. [`Array(T)`](/docs/reference/data-types/array)
* `label` — The actual value. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

A tuple containing the Gini coefficients of the predicted values, the Gini coefficient of the normalized values, and the normalized Gini coefficient (= the ratio of the former two Gini coefficients) [`Tuple(Float64, Float64, Float64)`](/docs/reference/data-types/tuple)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayNormalizedGini([0.9, 0.3, 0.8, 0.7],[6, 1, 0, 2]);
```

```response title=Response theme={null}
(0.18055555555555558,0.2638888888888889,0.6842105263157896)
```

## arrayPackBitGroupsToFixedString

Introduced in: v26.10.0

The same as `arrayPackBitsToFixedString`, but the lambda returns an integer whose low `g` bits form a group, and the groups
are packed contiguously (most-significant-bit first) into a `FixedString(n)`. The result is the first `n` bytes of
`arrayPackBitGroupsToString` (a group that straddles the boundary contributes only its leading bits), zero-padded to `n`
bytes. Both the size `n` and the group size `g` must be positive constants, and `g` must not exceed 64.

**Syntax**

```sql theme={null}
arrayPackBitGroupsToFixedString(f, n, g, arr1[, arr2, ...])
```

**Arguments**

* `f` — Lambda function producing the group value for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `n` — The size of the resulting `FixedString` in bytes. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `g` — The number of bits per group. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `arr1[, arr2, ...]` — One or more arrays of equal size to pack. The lambda takes one argument per array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the packed bits. [`FixedString(n)`](/docs/reference/data-types/fixedstring)

**Examples**

**Example**

```sql title=Query theme={null}
SELECT arrayPackBitGroupsToFixedString(x -> x, 2, 4, [3, 0, 3, 1])
```

```response title=Response theme={null}
01
```

## arrayPackBitGroupsToString

Introduced in: v26.10.0

The same as `arrayPackBitsToString`, but the lambda returns an integer whose low `g` bits form a group, and the groups
are packed contiguously (most-significant-bit first). The length of the result is `ceil(size_of_array * g / 8)` bytes.
The group size `g` must be a constant between 1 and 64.

**Syntax**

```sql theme={null}
arrayPackBitGroupsToString(f, g, arr1[, arr2, ...])
```

**Arguments**

* `f` — Lambda function producing the group value for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `g` — The number of bits per group. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `arr1[, arr2, ...]` — One or more arrays of equal size to pack. The lambda takes one argument per array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the packed bits. [`String`](/docs/reference/data-types/string)

**Examples**

**Example**

```sql title=Query theme={null}
SELECT arrayPackBitGroupsToString(x -> x, 4, [3, 0, 3, 1])
```

```response title=Response theme={null}
01
```

## arrayPackBitGroupsToUInt64

Introduced in: v26.10.0

The same as `arrayPackBitsToUInt64`, but the lambda returns an integer whose low `g` bits form a group, and the groups
are packed contiguously (most-significant-bit first within each byte, bytes interpreted in little-endian order, so
`arrayPackBitGroupsToUInt64(f, g, arr) = reinterpretAsUInt64(arrayPackBitGroupsToString(f, g, arr))`). The result
holds the first 64 bits of the packed stream: if `g` does not divide 64, the group that straddles the boundary
contributes only its leading bits. The group size `g` must be a constant between 1 and 64.

**Syntax**

```sql theme={null}
arrayPackBitGroupsToUInt64(f, g, arr1[, arr2, ...])
```

**Arguments**

* `f` — Lambda function producing the group value for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `g` — The number of bits per group. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `arr1[, arr2, ...]` — One or more arrays of equal size to pack. The lambda takes one argument per array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the packed bits. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Example**

```sql title=Query theme={null}
SELECT arrayPackBitGroupsToUInt64(x -> x, 4, [1, 2, 3])
```

```response title=Response theme={null}
12306
```

## arrayPackBitsToFixedString

Introduced in: v26.10.0

Applies a lambda function to each element of the array and packs the resulting bits into a `FixedString(n)`.
For each element the lambda returns an integer that is treated as a single bit (zero or non-zero).
Bits are written most-significant-bit first, so the result is the first `n` bytes of `arrayPackBitsToString`.
If the array has more than `n * 8` elements the rest are ignored; if it has fewer, the result is zero-padded to `n` bytes.
The size `n` must be a positive constant.

**Syntax**

```sql theme={null}
arrayPackBitsToFixedString(f, n, arr1[, arr2, ...])
```

**Arguments**

* `f` — Lambda function producing the bit for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `n` — The size of the resulting `FixedString` in bytes. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `arr1[, arr2, ...]` — One or more arrays of equal size to pack. The lambda takes one argument per array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the packed bits. [`FixedString(n)`](/docs/reference/data-types/fixedstring)

**Examples**

**Example**

```sql title=Query theme={null}
SELECT arrayPackBitsToFixedString(x -> x, 2, [0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1])
```

```response title=Response theme={null}
01
```

## arrayPackBitsToString

Introduced in: v26.10.0

Applies a lambda function to each element of the array and packs the resulting bits into a `String`.
For each element the lambda returns an integer that is treated as a single bit (zero or non-zero).
Bits are written most-significant-bit first; the length of the result is `ceil(size_of_array / 8)` bytes.

**Syntax**

```sql theme={null}
arrayPackBitsToString(f, arr1[, arr2, ...])
```

**Arguments**

* `f` — Lambda function producing the bit for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `arr1[, arr2, ...]` — One or more arrays of equal size to pack. The lambda takes one argument per array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the packed bits. [`String`](/docs/reference/data-types/string)

**Examples**

**Example**

```sql title=Query theme={null}
SELECT arrayPackBitsToString(x -> x, [0, 0, 1, 1, 0, 0, 0, 0])
```

```response title=Response theme={null}
0
```

## arrayPackBitsToUInt64

Introduced in: v26.10.0

Applies a lambda function to each element of the array and packs the resulting bits into a `UInt64`.
For each element the lambda returns an integer that is treated as a single bit (zero or non-zero).
The bit stream is laid out across bytes most-significant-bit first (the same bytes as `arrayPackBitsToString`),
and the bytes are interpreted in little-endian order, so
`arrayPackBitsToUInt64(f, arr) = reinterpretAsUInt64(arrayPackBitsToString(f, arr))`.
Only the first 64 elements are used; if there are fewer, the remaining bits are zero.

**Syntax**

```sql theme={null}
arrayPackBitsToUInt64(f, arr1[, arr2, ...])
```

**Arguments**

* `f` — Lambda function producing the bit for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `arr1[, arr2, ...]` — One or more arrays of equal size to pack. The lambda takes one argument per array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the packed bits. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Example**

```sql title=Query theme={null}
SELECT arrayPackBitsToUInt64(x -> x, [1, 0, 0, 0, 0, 0])
```

```response title=Response theme={null}
128
```

## arrayPartialPermutations

Introduced in: v26.10.0

Returns all partial permutations (ordered selections without repeated indexes) of length `k` from the source array. Enumeration is done by indexes, so equal values may produce duplicate rows in the result. For `k = 0`, returns `[[]]`. The total result size per block is limited by `function_range_max_elements_in_block`; every generated array counts as its size plus one.

**Syntax**

```sql theme={null}
arrayPartialPermutations(arr, k)
```

**Arguments**

* `arr` — Source array. [`Array(T)`](/docs/reference/data-types/array)
* `k` — Length of each generated partial permutation. Must not exceed source array size. Supports `Int8`, `Int16`, `Int32`, `Int64`, `UInt8`, `UInt16`, `UInt32`, and `UInt64`. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

All partial permutations of length `k`. [`Array(Array(T))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayPartialPermutations([1, 2, 3], 2);
```

```response title=Response theme={null}
[[1,2],[1,3],[2,1],[2,3],[3,1],[3,2]]
```

**`k = 0` example**

```sql title=Query theme={null}
SELECT arrayPartialPermutations([1, 2, 3], 0);
```

```response title=Response theme={null}
[[]]
```

## arrayPartialReverseSort

Introduced in: v23.2.0

This function is the same as `arrayReverseSort` but with an additional `limit` argument allowing partial sorting.

> [!TIP]
>
> To retain only the sorted elements use `arrayResize`.

> [!NOTE]
>
> This function is non-deterministic: it can return different results for the same arguments.

**Syntax**

```sql theme={null}
arrayPartialReverseSort([f,] limit, arr [, arr1, ... ,arrN])
```

**Arguments**

* `f(arr[, arr1, ... ,arrN])` — The lambda function to apply to elements of array `x`. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `limit` — Index value up until which sorting will occur. [`(U)Int*`](/docs/reference/data-types/int-uint)
* `arr` — Array to be sorted. [`Array(T)`](/docs/reference/data-types/array)
* `arr1, ... ,arrN` — N additional arrays, in the case when `f` accepts multiple arguments. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the same size as the original array where elements in the range `[1..limit]` are sorted
in descending order. The remaining elements `(limit..N]` are in an unspecified order.

**Examples**

**simple\_int**

```sql title=Query theme={null}
SELECT arrayPartialReverseSort(2, [5, 9, 1, 3])
```

```response title=Response theme={null}
[9,5,1,3]
```

**simple\_string**

```sql title=Query theme={null}
SELECT arrayPartialReverseSort(2, ['expenses','lasso','embolism','gladly'])
```

```response title=Response theme={null}
['lasso','gladly','expenses','embolism']
```

**retain\_sorted**

```sql title=Query theme={null}
SELECT arrayResize(arrayPartialReverseSort(2, [5, 9, 1, 3]), 2)
```

```response title=Response theme={null}
[9,5]
```

**lambda\_simple**

```sql title=Query theme={null}
SELECT arrayPartialReverseSort((x) -> -x, 2, [5, 9, 1, 3])
```

```response title=Response theme={null}
[1,3,5,9]
```

**lambda\_complex**

```sql title=Query theme={null}
SELECT arrayPartialReverseSort((x, y) -> -y, 1, [0, 1, 2], [1, 2, 3]) as res
```

```response title=Response theme={null}
[0,1,2]
```

## arrayPartialShuffle

Introduced in: v23.2.0

Returns an array of the same size as the original array where elements in range `[1..limit]` are a random
subset of the original array. Remaining `(limit..n]` shall contain the elements not in `[1..limit]` range in undefined order.
Value of limit shall be in range `[1..n]`. Values outside of that range are equivalent to performing full `arrayShuffle`:

> [!NOTE]
>
> This function will not materialize constants.
>
> The value of `limit` should be in the range `[1..N]`. Values outside of that range are equivalent to performing full [`arrayShuffle`](#arrayShuffle).

> [!NOTE]
>
> This function is non-deterministic: it can return different results for the same arguments.

**Syntax**

```sql theme={null}
arrayPartialShuffle(arr [, limit[, seed]])
```

**Arguments**

* `arr` — The array to shuffle. [`Array(T)`](/docs/reference/data-types/array)
* `seed` — Optional. The seed to be used with random number generation. If not provided, a random one is used. [`(U)Int*`](/docs/reference/data-types/int-uint)
* `limit` — Optional. The number to limit element swaps to, in the range `[1..N]`. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

Array with elements partially shuffled. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**no\_limit1**

```sql title=Query theme={null}
SELECT arrayPartialShuffle([1, 2, 3, 4], 0)
```

```response title=Response theme={null}
[2, 4, 3, 1]
```

**no\_limit2**

```sql title=Query theme={null}
SELECT arrayPartialShuffle([1, 2, 3, 4])
```

```response title=Response theme={null}
[2,3,4,1]
```

**random\_seed**

```sql title=Query theme={null}
SELECT arrayPartialShuffle([1, 2, 3, 4], 2)
```

```response title=Response theme={null}
[3, 4, 1, 2]
```

**explicit\_seed**

```sql title=Query theme={null}
SELECT arrayPartialShuffle([1, 2, 3, 4], 2, 41)
```

```response title=Response theme={null}
[3,2,1,4]
```

**materialize**

```sql title=Query theme={null}
SELECT arrayPartialShuffle(materialize([1, 2, 3, 4]), 2, 42), arrayPartialShuffle([1, 2, 3], 2, 42) FROM numbers(10)
```

```response title=Response theme={null}
┌─arrayPartialShuffle(materialize([1, 2, 3, 4]), 2, 42)─┬─arrayPartialShuffle([1, 2, 3], 2, 42)─┐
│ [3,2,1,4]                                             │ [3,2,1]                               │
│ [3,2,1,4]                                             │ [3,1,2]                               │
│ [4,3,2,1]                                             │ [1,3,2]                               │
│ [1,4,3,2]                                             │ [2,1,3]                               │
│ [3,4,1,2]                                             │ [3,2,1]                               │
│ [1,2,3,4]                                             │ [3,2,1]                               │
│ [1,4,3,2]                                             │ [1,2,3]                               │
│ [1,4,3,2]                                             │ [3,2,1]                               │
│ [3,1,2,4]                                             │ [3,2,1]                               │
│ [1,3,2,4]                                             │ [2,1,3]                               │
└───────────────────────────────────────────────────────┴───────────────────────────────────────┘
```

## arrayPartialSort

Introduced in: v23.2.0

This function is the same as `arraySort` but with an additional `limit` argument allowing partial sorting.

> [!TIP]
>
> To retain only the sorted elements use `arrayResize`.

> [!NOTE]
>
> This function is non-deterministic: it can return different results for the same arguments.

**Syntax**

```sql theme={null}
arrayPartialSort([f,] limit, arr [, arr1, ... ,arrN])
```

**Arguments**

* `f(arr[, arr1, ... ,arrN])` — The lambda function to apply to elements of array `x`. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `limit` — Index value up until which sorting will occur. [`(U)Int*`](/docs/reference/data-types/int-uint)
* `arr` — Array to be sorted. [`Array(T)`](/docs/reference/data-types/array)
* `arr1, ... ,arrN` — N additional arrays, in the case when `f` accepts multiple arguments. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the same size as the original array where elements in the range `[1..limit]` are sorted
in ascending order. The remaining elements `(limit..N]` are in an unspecified order.

**Examples**

**simple\_int**

```sql title=Query theme={null}
SELECT arrayPartialSort(2, [5, 9, 1, 3])
```

```response title=Response theme={null}
[1,3,5,9]
```

**simple\_string**

```sql title=Query theme={null}
SELECT arrayPartialSort(2, ['expenses', 'lasso', 'embolism', 'gladly'])
```

```response title=Response theme={null}
['embolism','expenses','gladly','lasso']
```

**retain\_sorted**

```sql title=Query theme={null}
SELECT arrayResize(arrayPartialSort(2, [5, 9, 1, 3]), 2)
```

```response title=Response theme={null}
[1,3]
```

**lambda\_simple**

```sql title=Query theme={null}
SELECT arrayPartialSort((x) -> -x, 2, [5, 9, 1, 3])
```

```response title=Response theme={null}
[9,5,1,3]
```

**lambda\_complex**

```sql title=Query theme={null}
SELECT arrayPartialSort((x, y) -> -y, 1, [0, 1, 2], [1, 2, 3]) as res
```

```response title=Response theme={null}
[2,1,0]
```

## arrayPermutations

Introduced in: v26.10.0

Returns all permutations of elements from the source array. Enumeration is done by indexes, so equal values may produce duplicate rows in the result. For an empty source array, returns `[[]]`. The total result size per block is limited by `function_range_max_elements_in_block`; every generated array counts as its size plus one.

**Syntax**

```sql theme={null}
arrayPermutations(arr)
```

**Arguments**

* `arr` — Source array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

All permutations of the source array. [`Array(Array(T))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayPermutations([1, 2, 3]);
```

```response title=Response theme={null}
[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]
```

## arrayPopBack

Introduced in: v1.1.0

Removes the last element from the array.

**Syntax**

```sql theme={null}
arrayPopBack(arr)
```

**Arguments**

* `arr` — The array for which to remove the last element from. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array identical to `arr` but without the last element of `arr` [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayPopBack([1, 2, 3]) AS res;
```

```response title=Response theme={null}
[1,2]
```

## arrayPopFront

Introduced in: v1.1.0

Removes the first item from the array.

**Syntax**

```sql theme={null}
arrayPopFront(arr)
```

**Arguments**

* `arr` — The array for which to remove the first element from. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array identical to `arr` but without the first element of `arr` [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayPopFront([1, 2, 3]) AS res;
```

```response title=Response theme={null}
[2,3]
```

## arrayProduct

Introduced in: v21.1.0

Returns the product of elements in the source array.

If a lambda function `func` is specified, returns the product of elements of the lambda results.

**Syntax**

```sql theme={null}
arrayProduct([func(x[, y1, ..., yN])], source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — Optional. A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the product of elements in the source array, or the product of elements of the lambda results if provided. [`Float64`](/docs/reference/data-types/float)

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT arrayProduct([1, 2, 3, 4]);
```

```response title=Response theme={null}
24
```

**Usage with lambda function**

```sql title=Query theme={null}
SELECT arrayProduct(x, y -> x+y, [2, 2], [2, 2]) AS res;
```

```response title=Response theme={null}
16
```

## arrayPushBack

Introduced in: v1.1.0

Adds one item to the end of the array.

**Syntax**

```sql theme={null}
arrayPushBack(arr, x)
```

**Arguments**

* `arr` — The array for which to add value `x` to the end of. [`Array(T)`](/docs/reference/data-types/array)
* `x` —
* Single value to add to the end of the array. [`Array(T)`](/docs/reference/data-types/array).

> [!NOTE]
>
> * Only numbers can be added to an array with numbers, and only strings can be added to an array of strings.
> * When adding numbers, ClickHouse automatically sets the type of `x` for the data type of the array.
> * Can be `NULL`. The function adds a `NULL` element to an array, and the type of array elements converts to `Nullable`.
>
> For more information about the types of data in ClickHouse, see [Data types](/docs/reference/data-types/index.md).

**Returned value**

Returns an array identical to `arr` but with an additional value `x` at the end of the array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayPushBack(['a'], 'b') AS res;
```

```response title=Response theme={null}
['a','b']
```

## arrayPushFront

Introduced in: v1.1.0

Adds one element to the beginning of the array.

**Syntax**

```sql theme={null}
arrayPushFront(arr, x)
```

**Arguments**

* `arr` — The array for which to add value `x` to the end of. [`Array(T)`](/docs/reference/data-types/array). - `x` —
* Single value to add to the start of the array. [`Array(T)`](/docs/reference/data-types/array).

> [!NOTE]
>
> * Only numbers can be added to an array with numbers, and only strings can be added to an array of strings.
> * When adding numbers, ClickHouse automatically sets the type of `x` for the data type of the array.
> * Can be `NULL`. The function adds a `NULL` element to an array, and the type of array elements converts to `Nullable`.
>
> For more information about the types of data in ClickHouse, see [Data types](/docs/reference/data-types/index.md).

**Returned value**

Returns an array identical to `arr` but with an additional value `x` at the beginning of the array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayPushFront(['b'], 'a') AS res;
```

```response title=Response theme={null}
['a','b']
```

## arrayROCAUC

Introduced in: v20.4.0

Calculates the area under the receiver operating characteristic (ROC) curve.
A ROC curve is created by plotting True Positive Rate (TPR) on the y-axis and False Positive Rate (FPR) on the x-axis across all thresholds.
With `scale` set to true, the default, the resulting value ranges from zero to one, with a higher value indicating better model performance, and the result is `NaN` when the ROC AUC is undefined, for example if there are no positive or no negative labels.
A `NaN` score always produces a `NaN` result.

The ROC AUC (also known as simply AUC) is a concept in machine learning.
For more details, please see [here](https://developers.google.com/machine-learning/glossary#pr-auc-area-under-the-pr-curve), [here](https://developers.google.com/machine-learning/crash-course/classification/roc-and-auc#expandable-1) and [here](https://en.wikipedia.org/wiki/Receiver_operating_characteristic#Area_under_the_curve).

**Syntax**

```sql theme={null}
arrayROCAUC(scores, labels[, scale[, partial_offsets]])
```

**Aliases**: `arrayAUC`

**Arguments**

* `scores` — Scores prediction model gives. [`Array((U)Int*)`](/docs/reference/data-types/array) or [`Array(Float*)`](/docs/reference/data-types/array)
* `labels` — Labels of samples, usually 1 for positive sample and 0 for negative sample. [`Array((U)Int*)`](/docs/reference/data-types/array) or [`Enum`](/docs/reference/data-types/enum)
* `scale` — Optional. Decides whether to return the normalized area. If false, returns the area under the TP (true positives) x FP (false positives) curve instead. Default value: true. [`Bool`](/docs/reference/data-types/boolean)
* `partial_offsets` —
* An array of four non-negative integers for calculating a partial area under the ROC curve (equivalent to a vertical band of the ROC space) instead of the whole AUC. This option is useful for distributed computation of the ROC AUC. The array must contain the following elements \[`higher_partitions_tp`, `higher_partitions_fp`, `total_positives`, `total_negatives`]. [Array](/docs/reference/data-types/array.md) of non-negative [Integers](/docs/reference/data-types/int-uint.md). Optional.
  * `higher_partitions_tp`: The number of positive labels in the higher-scored partitions.
  * `higher_partitions_fp`: The number of negative labels in the higher-scored partitions.
  * `total_positives`: The total number of positive samples in the entire dataset.
  * `total_negatives`: The total number of negative samples in the entire dataset.

> [!NOTE]
>
> When `arr_partial_offsets` is used, the `arr_scores` and `arr_labels` should be only a partition of the entire dataset, containing an interval of scores.
> The dataset should be divided into contiguous partitions, where each partition contains the subset of the data whose scores fall within a specific range.
> For example:
>
> * One partition could contain all scores in the range \[0, 0.5).
> * Another partition could contain scores in the range \[0.5, 1.0].

**Returned value**

Returns area under the receiver operating characteristic (ROC) curve. Returns `NaN` if a score is `NaN`, and, when `scale` is true, also when the ROC AUC is undefined because there are no positive or no negative labels. [`Float64`](/docs/reference/data-types/float)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayROCAUC([0.1, 0.4, 0.35, 0.8], [0, 0, 1, 1]);
```

```response title=Response theme={null}
0.75
```

## arrayRandomSample

Introduced in: v23.10.0

Returns a subset with `samples`-many random elements of an input array. If `samples` exceeds the size of the input array, the sample size is limited to the size of the array, i.e. all array elements are returned but their order is not guaranteed. The function can handle both flat arrays and nested arrays.

> [!NOTE]
>
> This function is non-deterministic: it can return different results for the same arguments.

**Syntax**

```sql theme={null}
arrayRandomSample(arr, samples)
```

**Arguments**

* `arr` — The input array or multidimensional array from which to sample elements. [`Array(T)`](/docs/reference/data-types/array)
* `samples` — The number of elements to include in the random sample. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

An array containing a random sample of elements from the input array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayRandomSample(['apple', 'banana', 'cherry', 'date'], 2) as res;
```

```response title=Response theme={null}
['cherry','apple']
```

**Using a multidimensional array**

```sql title=Query theme={null}
SELECT arrayRandomSample([[1, 2], [3, 4], [5, 6]], 2) as res;
```

```response title=Response theme={null}
[[3,4],[5,6]]
```

## arrayReduce

Introduced in: v1.1.0

Applies an aggregate function to array elements and returns its result.
The name of the aggregation function is passed as a string in single quotes `'max'`, `'sum'`.
When using parametric aggregate functions, the parameter is indicated after the function name in parentheses `'uniqUpTo(6)'`.

**Syntax**

```sql theme={null}
arrayReduce(agg_f, arr1[, arr2, ... , arrN])
```

**Arguments**

* `agg_f` — The name of an aggregate function which should be a constant. [`String`](/docs/reference/data-types/string)
* `arr1[, arr2, ... , arrN]` — N arrays corresponding to the arguments of `agg_f`. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the result of the aggregate function

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayReduce('max', [1, 2, 3]);
```

```response title=Response theme={null}
┌─arrayReduce('max', [1, 2, 3])─┐
│                             3 │
└───────────────────────────────┘
```

**Example with aggregate function using multiple arguments**

```sql title=Query theme={null}
--If an aggregate function takes multiple arguments, then this function must be applied to multiple arrays of the same size.

SELECT arrayReduce('maxIf', [3, 5], [1, 0]);
```

```response title=Response theme={null}
┌─arrayReduce('maxIf', [3, 5], [1, 0])─┐
│                                    3 │
└──────────────────────────────────────┘
```

**Example with a parametric aggregate function**

```sql title=Query theme={null}
SELECT arrayReduce('uniqUpTo(3)', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
```

```response title=Response theme={null}
┌─arrayReduce('uniqUpTo(3)', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10])─┐
│                                                           4 │
└─────────────────────────────────────────────────────────────┘
```

## arrayReduceInRanges

Introduced in: v20.4.0

Applies an aggregate function to array elements in the given ranges and returns an array containing the result corresponding to each range.
The function will return the same result as multiple `arrayReduce(agg_func, arraySlice(arr1, index, length), ...)`.

**Syntax**

```sql theme={null}
arrayReduceInRanges(agg_f, ranges, arr1[, arr2, ... ,arrN])
```

**Arguments**

* `agg_f` — The name of the aggregate function to use. [`String`](/docs/reference/data-types/string)
* `ranges` — The range over which to aggregate. An array of tuples, `(i, r)` containing the index `i` from which to begin from and the range `r` over which to aggregate. [`Array(T)`](/docs/reference/data-types/array) or [`Tuple(T)`](/docs/reference/data-types/tuple)
* `arr1[, arr2, ... ,arrN]` — N arrays as arguments to the aggregate function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array containing results of the aggregate function over the specified ranges [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayReduceInRanges(
    'sum',
    [(1, 5), (2, 3), (3, 4), (4, 4)],
    [1000000, 200000, 30000, 4000, 500, 60, 7]
) AS res
```

```response title=Response theme={null}
┌─res─────────────────────────┐
│ [1234500,234000,34560,4567] │
└─────────────────────────────┘
```

## arrayRemove

Introduced in: v25.11.0

Removes all elements equal to a given value from an array.
NULLs are treated as equal.

**Syntax**

```sql theme={null}
arrayRemove(arr, elem)
```

**Aliases**: `array_remove`

**Arguments**

* `arr` — Array(T) - `elem` — T

**Returned value**

Returns a subset of the source array [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Example 1**

```sql title=Query theme={null}
SELECT arrayRemove([1, 2, 2, 3], 2)
```

```response title=Response theme={null}
[1,3]
```

**Example 2**

```sql title=Query theme={null}
SELECT arrayRemove(['a', NULL, 'b', NULL], NULL)
```

```response title=Response theme={null}
['a','b']
```

## arrayRemoveAt

Introduced in: v26.10.0

Removes the element at the specified index from an array.
Indexes are 1-based. Negative indexes count from the end of the array.
If the index is outside the array bounds, the array is returned unchanged.
Index 0 is invalid.

**Syntax**

```sql theme={null}
arrayRemoveAt(arr, index)
```

**Arguments**

* `arr` — Source array. [`Array(T)`](/docs/reference/data-types/array)
* `index` — Non-Nullable integer index of the element to remove. Negative indexes count from the end. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns the source array without the element at `index`, or the original array if `index` is out of bounds. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Positive index**

```sql title=Query theme={null}
SELECT arrayRemoveAt([1, 2, 3, 4], 2)
```

```response title=Response theme={null}
[1,3,4]
```

**Negative index**

```sql title=Query theme={null}
SELECT arrayRemoveAt([1, 2, 3, 4], -1)
```

```response title=Response theme={null}
[1,2,3]
```

**Out of bounds**

```sql title=Query theme={null}
SELECT arrayRemoveAt([1, 2, 3, 4], 10)
```

```response title=Response theme={null}
[1,2,3,4]
```

## arrayResize

Introduced in: v1.1.0

Changes the length of the array.

**Syntax**

```sql theme={null}
arrayResize(arr, size[, extender])
```

**Arguments**

* `arr` — Array to resize. [`Array(T)`](/docs/reference/data-types/array)
* `size` —
  -The new length of the array.
  If `size` is less than the original size of the array, the array is truncated from the right.
  If `size` is larger than the initial size of the array, the array is extended to the right with `extender` values or default values for the data type of the array items.
* `extender` — Value to use for extending the array. Can be `NULL`.

**Returned value**

An array of length `size`. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Example 1**

```sql title=Query theme={null}
SELECT arrayResize([1], 3);
```

```response title=Response theme={null}
[1,0,0]
```

**Example 2**

```sql title=Query theme={null}
SELECT arrayResize([1], 3, NULL);
```

```response title=Response theme={null}
[1,NULL,NULL]
```

## arrayReverse

Introduced in: v1.1.0

Reverses the order of elements of a given array.

> [!NOTE]
>
> Function `reverse(arr)` performs the same functionality but works on other data-types
> in addition to Arrays.

**Syntax**

```sql theme={null}
arrayReverse(arr)
```

**Arguments**

* `arr` — The array to reverse. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the same size as the original array containing the elements in reverse order [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayReverse([1, 2, 3])
```

```response title=Response theme={null}
[3,2,1]
```

## arrayReverseFill

Introduced in: v20.1.0

The `arrayReverseFill` function sequentially processes a source array from the last
element to the first, evaluating a lambda condition at each position using elements
from the source and condition arrays. When the condition evaluates to false at
position i, the function replaces that element with the element at position i+1
from the current state of the array. The last element is always preserved
regardless of any condition.

**Syntax**

```sql theme={null}
arrayReverseFill(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array with elements of the source array replaced by the results of the lambda. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Example with a single array**

```sql title=Query theme={null}
SELECT arrayReverseFill(x -> not isNull(x), [1, null, 2, null]) AS res
```

```response title=Response theme={null}
[1,2,2,NULL]
```

**Example with two arrays**

```sql title=Query theme={null}
SELECT arrayReverseFill(x, y, z -> x > y AND x < z, [5, 3, 6, 2], [4, 7, 1, 3], [10, 2, 8, 5]) AS res;
```

```response title=Response theme={null}
[5,6,6,2]
```

## arrayReverseSort

Introduced in: v1.1.0

Sorts the elements of an array in descending order.
If a function `f` is specified, the provided array is sorted according to the result
of the function applied to the elements of the array, and then the sorted array is reversed.
If `f` accepts multiple arguments, the `arrayReverseSort` function is passed several arrays that
the arguments of `func` will correspond to.

If the array to sort contains `-Inf`, `NULL`, `NaN`, or `Inf` they will be sorted in the following order:

1. `-Inf`
2. `Inf`
3. `NaN`
4. `NULL`

`arrayReverseSort` is a [higher-order function](/docs/reference/functions/regular-functions/overview.md#higher-order-functions).

**Syntax**

```sql theme={null}
arrayReverseSort([f,] arr [, arr1, ... ,arrN])
```

**Arguments**

* `f(y1[, y2 ... yN])` — The lambda function to apply to elements of array `x`. - `arr` — An array to be sorted. [`Array(T)`](/docs/reference/data-types/array) - `arr1, ..., arrN` — Optional. N additional arrays, in the case when `f` accepts multiple arguments.

**Returned value**

Returns the array `x` sorted in descending order if no lambda function is provided, otherwise
it returns an array sorted according to the logic of the provided lambda function, and then reversed. [`Array(T)`](/docs/reference/data-types/array).

**Examples**

**Example 1**

```sql title=Query theme={null}
SELECT arrayReverseSort((x, y) -> y, [4, 3, 5], ['a', 'b', 'c']) AS res;
```

```response title=Response theme={null}
[5,3,4]
```

**Example 2**

```sql title=Query theme={null}
SELECT arrayReverseSort((x, y) -> -y, [4, 3, 5], [1, 2, 3]) AS res;
```

```response title=Response theme={null}
[4,3,5]
```

## arrayReverseSplit

Introduced in: v20.1.0

Split a source array into multiple arrays. When `func(x[, y1, ..., yN])` returns something other than zero, the array will be split to the right of the element. The array will not be split after the last element.

**Syntax**

```sql theme={null}
arrayReverseSplit(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of arrays. [`Array(Array(T))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayReverseSplit((x, y) -> y, [1, 2, 3, 4, 5], [1, 0, 0, 1, 0]) AS res
```

```response title=Response theme={null}
[[1],[2,3,4],[5]]
```

## arrayRotateLeft

Introduced in: v23.8.0

Rotates an array to the left by the specified number of elements. Negative values of `n` are treated as rotating to the right by the absolute value of the rotation.

**Syntax**

```sql theme={null}
arrayRotateLeft(arr, n)
```

**Arguments**

* `arr` — The array for which to rotate the elements.[`Array(T)`](/docs/reference/data-types/array). - `n` — Number of elements to rotate. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint).

**Returned value**

An array rotated to the left by the specified number of elements [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayRotateLeft([1,2,3,4,5,6], 2) as res;
```

```response title=Response theme={null}
[3,4,5,6,1,2]
```

**Negative value of n**

```sql title=Query theme={null}
SELECT arrayRotateLeft([1,2,3,4,5,6], -2) as res;
```

```response title=Response theme={null}
[5,6,1,2,3,4]
```

## arrayRotateRight

Introduced in: v23.8.0

Rotates an array to the right by the specified number of elements. Negative values of `n` are treated as rotating to the left by the absolute value of the rotation.

**Syntax**

```sql theme={null}
arrayRotateRight(arr, n)
```

**Arguments**

* `arr` — The array for which to rotate the elements.[`Array(T)`](/docs/reference/data-types/array). - `n` — Number of elements to rotate. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint).

**Returned value**

An array rotated to the right by the specified number of elements [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayRotateRight([1,2,3,4,5,6], 2) as res;
```

```response title=Response theme={null}
[5,6,1,2,3,4]
```

**Negative value of n**

```sql title=Query theme={null}
SELECT arrayRotateRight([1,2,3,4,5,6], -2) as res;
```

```response title=Response theme={null}
[3,4,5,6,1,2]
```

## arrayShiftLeft

Introduced in: v23.8.0

Shifts an array to the left by the specified number of elements.
New elements are filled with the provided argument or the default value of the array element type.
If the number of elements is negative, the array is shifted to the right.

**Syntax**

```sql theme={null}
arrayShiftLeft(arr, n[, default])
```

**Arguments**

* `arr` — The array for which to shift the elements.[`Array(T)`](/docs/reference/data-types/array). - `n` — Number of elements to shift.[`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint). - `default` — Optional. Default value for new elements.

**Returned value**

An array shifted to the left by the specified number of elements [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayShiftLeft([1,2,3,4,5,6], 2) as res;
```

```response title=Response theme={null}
[3,4,5,6,0,0]
```

**Negative value of n**

```sql title=Query theme={null}
SELECT arrayShiftLeft([1,2,3,4,5,6], -2) as res;
```

```response title=Response theme={null}
[0,0,1,2,3,4]
```

**Using a default value**

```sql title=Query theme={null}
SELECT arrayShiftLeft([1,2,3,4,5,6], 2, 42) as res;
```

```response title=Response theme={null}
[3,4,5,6,42,42]
```

## arrayShiftRight

Introduced in: v23.8.0

Shifts an array to the right by the specified number of elements.
New elements are filled with the provided argument or the default value of the array element type.
If the number of elements is negative, the array is shifted to the left.

**Syntax**

```sql theme={null}
arrayShiftRight(arr, n[, default])
```

**Arguments**

* `arr` — The array for which to shift the elements. [`Array(T)`](/docs/reference/data-types/array)
* `n` — Number of elements to shift. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `default` — Optional. Default value for new elements.

**Returned value**

An array shifted to the right by the specified number of elements [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayShiftRight([1, 2, 3, 4, 5, 6], 2) as res;
```

```response title=Response theme={null}
[0,0,1,2,3,4]
```

**Negative value of n**

```sql title=Query theme={null}
SELECT arrayShiftRight([1, 2, 3, 4, 5, 6], -2) as res;
```

```response title=Response theme={null}
[3,4,5,6,0,0]
```

**Using a default value**

```sql title=Query theme={null}
SELECT arrayShiftRight([1, 2, 3, 4, 5, 6], 2, 42) as res;
```

```response title=Response theme={null}
[42,42,1,2,3,4]
```

## arrayShingles

Introduced in: v24.1.0

Generates an array of shingles (similar to ngrams for strings), i.e. consecutive sub-arrays with a specified length of the input array.

**Syntax**

```sql theme={null}
arrayShingles(arr, l)
```

**Arguments**

* `arr` — Array for which to generate an array of shingles. [`Array(T)`](/docs/reference/data-types/array)
* `l` — The length of each shingle. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

An array of generated shingles [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayShingles([1, 2, 3, 4], 3) as res;
```

```response title=Response theme={null}
[[1,2,3],[2,3,4]]
```

## arrayShuffle

Introduced in: v23.2.0

Returns an array of the same size as the original array containing the elements in shuffled order.
Elements are reordered in such a way that each possible permutation of those elements has equal probability of appearance.

> [!NOTE]
>
> This function will not materialize constants.

> [!NOTE]
>
> This function is non-deterministic: it can return different results for the same arguments.

**Syntax**

```sql theme={null}
arrayShuffle(arr [, seed])
```

**Arguments**

* `arr` — The array to shuffle. [`Array(T)`](/docs/reference/data-types/array)
* `seed (optional)` — Optional. The seed to be used with random number generation. If not provided a random one is used. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

Array with elements shuffled [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Example without seed (unstable results)**

```sql title=Query theme={null}
SELECT arrayShuffle([1, 2, 3, 4]);
```

```response title=Response theme={null}
[1,4,2,3]
```

**Example without seed (stable results)**

```sql title=Query theme={null}
SELECT arrayShuffle([1, 2, 3, 4], 41);
```

```response title=Response theme={null}
[3,2,1,4]
```

## arraySimilarity

Introduced in: v25.4.0

Calculates the similarity of two arrays from `0` to `1` based on weighted Levenshtein distance.

**Syntax**

```sql theme={null}
arraySimilarity(from, to, from_weights, to_weights)
```

**Arguments**

* `from` — first array [`Array(T)`](/docs/reference/data-types/array)
* `to` — second array [`Array(T)`](/docs/reference/data-types/array)
* `from_weights` — weights for the first array. [`Array((U)Int*|Float*)`](/docs/reference/data-types/array)
* `to_weights` — weights for the second array. [`Array((U)Int*|Float*)`](/docs/reference/data-types/array)

**Returned value**

Returns the similarity between `0` and `1` of the two arrays based on the weighted Levenshtein distance [`Float64`](/docs/reference/data-types/float)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arraySimilarity(['A', 'B', 'C'], ['A', 'K', 'L'], [1.0, 2, 3], [3.0, 4, 5]);
```

```response title=Response theme={null}
0.2222222222222222
```

## arraySlice

Introduced in: v1.1.0

Returns a slice of the array, with `NULL` elements included.

The first argument may also be a [QBit](/docs/reference/data-types/qbit.md): the result is a QBit over the selected dimensions (a projection to a subset of dimensions). In that case `offset` and `length` must be constants, because the dimension of a QBit is part of its type, and the slice must select at least one dimension. A slice aligned to the QBit's stride-group boundaries keeps the stride and reuses the stored bit-plane streams without copying.

**Syntax**

```sql theme={null}
arraySlice(arr, offset [, length])
```

**Aliases**: `slice`

**Arguments**

* `arr` — Array to slice. [`Array(T)`](/docs/reference/data-types/array) or [`QBit`](/docs/reference/data-types/qbit)
* `offset` — Indent from the edge of the array. A positive value indicates an offset on the left, and a negative value is an indent on the right. Numbering of the array items begins with `1`. [`(U)Int*`](/docs/reference/data-types/int-uint)
* `length` — The length of the required slice. If you specify a negative value, the function returns an open slice `[offset, array_length - length]`. If you omit the value, the function returns the slice `[offset, the_end_of_array]`. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns a slice of the array with `length` elements from the specified `offset` [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arraySlice([1, 2, NULL, 4, 5], 2, 3) AS res;
```

```response title=Response theme={null}
[2,NULL,4]
```

## arraySort

Introduced in: v1.1.0

Sorts the elements of the provided array in ascending order.
If a lambda function `f` is specified, sorting order is determined by the result of
the lambda applied to each element of the array.
If the lambda accepts multiple arguments, the `arraySort` function is passed several
arrays that the arguments of `f` will correspond to.

If the array to sort contains `-Inf`, `NULL`, `NaN`, or `Inf` they will be sorted in the following order:

1. `-Inf`
2. `Inf`
3. `NaN`
4. `NULL`

`arraySort` is a [higher-order function](/docs/reference/functions/regular-functions/overview.md#higher-order-functions).

**Syntax**

```sql theme={null}
arraySort([f,] arr [, arr1, ... ,arrN])
```

**Arguments**

* `f(y1[, y2 ... yN])` — The lambda function to apply to elements of array `x`. - `arr` — An array to be sorted. [`Array(T)`](/docs/reference/data-types/array) - `arr1, ..., arrN` — Optional. N additional arrays, in the case when `f` accepts multiple arguments.

**Returned value**

Returns the array `arr` sorted in ascending order if no lambda function is provided, otherwise
it returns an array sorted according to the logic of the provided lambda function. [`Array(T)`](/docs/reference/data-types/array).

**Examples**

**Example 1**

```sql title=Query theme={null}
SELECT arraySort([1, 3, 3, 0]);
```

```response title=Response theme={null}
[0,1,3,3]
```

**Example 2**

```sql title=Query theme={null}
SELECT arraySort(['hello', 'world', '!']);
```

```response title=Response theme={null}
['!','hello','world']
```

**Example 3**

```sql title=Query theme={null}
SELECT arraySort([1, nan, 2, NULL, 3, nan, -4, NULL, inf, -inf]);
```

```response title=Response theme={null}
[-inf,-4,1,2,3,inf,nan,nan,NULL,NULL]
```

## arraySplit

Introduced in: v20.1.0

Split a source array into multiple arrays. When `func(x [, y1, ..., yN])` returns something other than zero, the array will be split to the left of the element. The array will not be split before the first element.

**Syntax**

```sql theme={null}
arraySplit(func(x[, y1, ..., yN]), source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`).[Lambda function](/docs/reference/functions/regular-functions/overview.md#arrow-operator-and-lambda). - `source_arr` — The source array to split [`Array(T)`](/docs/reference/data-types/array). - `[, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Returns an array of arrays [`Array(Array(T))`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arraySplit((x, y) -> y, [1, 2, 3, 4, 5], [1, 0, 0, 1, 0]) AS res
```

```response title=Response theme={null}
[[1,2,3],[4,5]]
```

## arraySum

Introduced in: v21.1.0

Returns the sum of elements in the source array.

If a lambda function `func` is specified, returns the sum of elements of the lambda results.

**Syntax**

```sql theme={null}
arraySum([func(x[, y1, ..., yN])], source_arr[, cond1_arr, ... , condN_arr])
```

**Arguments**

* `func(x[, y1, ..., yN])` — Optional. A lambda function which operates on elements of the source array (`x`) and condition arrays (`y`). [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `source_arr` — The source array to process. [`Array(T)`](/docs/reference/data-types/array)
* `, cond1_arr, ... , condN_arr]` — Optional. N condition arrays providing additional arguments to the lambda function. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns the sum of elements in the source array, or the sum of elements of the lambda results if provided.

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT arraySum([1, 2, 3, 4]);
```

```response title=Response theme={null}
10
```

**Usage with lambda function**

```sql title=Query theme={null}
SELECT arraySum(x, y -> x+y, [1, 1, 1, 1], [1, 1, 1, 1]);
```

```response title=Response theme={null}
8
```

## arraySymmetricDifference

Introduced in: v25.4.0

Takes multiple arrays and returns an array with elements that are not present in all source arrays. The result contains only unique values.

> [!NOTE]
>
> The symmetric difference of *more than two sets* is [mathematically defined](https://en.wikipedia.org/wiki/Symmetric_difference#n-ary_symmetric_difference)
> as the set of all input elements which occur in an odd number of input sets.
> In contrast, function `arraySymmetricDifference` simply returns the set of input elements which do not occur in all input sets.

**Syntax**

```sql theme={null}
arraySymmetricDifference(arr1, arr2, ... , arrN)
```

**Arguments**

* `arrN` — N arrays from which to make the new array. [`Array(T)`](/docs/reference/data-types/array).

**Returned value**

Returns an array of distinct elements not present in all source arrays [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT
arraySymmetricDifference([1, 2], [1, 2], [1, 2]) AS empty_symmetric_difference,
arraySymmetricDifference([1, 2], [1, 2], [1, 3]) AS non_empty_symmetric_difference;
```

```response title=Response theme={null}
┌─empty_symmetric_difference─┬─non_empty_symmetric_difference─┐
│ []                         │ [3,2]                          │
└────────────────────────────┴────────────────────────────────┘
```

## arrayTopK

Introduced in: v26.6.0

Returns an array of the K largest elements of the input array, sorted in descending order.
If a lambda function `f` is specified, elements are compared by the result of `f` applied to each element.
If `f` accepts multiple arguments, additional arrays are passed to `arrayTopK`, their elements
correspond to the arguments of `f`.

`NULL` values are skipped and do not appear in the result. The result size is at most `K`
and may be smaller when the input array contains fewer non-null elements than `K`.
The element type of the result is the non-nullable counterpart of the input element type.

`arrayTopK` is a [higher-order function](/docs/reference/functions/regular-functions/overview.md#higher-order-functions).

See also `arrayBottomK`, which returns the K smallest elements instead.

**Syntax**

```sql theme={null}
arrayTopK([f,] K, arr [, arr1, ... ,arrN])
```

**Arguments**

* `f(arr[, arr1, ... ,arrN])` — Optional. A lambda function to compute the sort key for each element. [`Lambda function`](/docs/reference/functions/regular-functions/overview#arrow-operator-and-lambda)
* `K` — The number of largest elements to return. [`(U)Int8/16/32/64`](/docs/reference/data-types/int-uint)
* `arr` — An array. [`Array(T)`](/docs/reference/data-types/array)
* `arr1, ... ,arrN` — N additional arrays, in the case when `f` accepts multiple arguments. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns up to `K` elements of `arr` with the largest values (or largest lambda results), sorted in descending order.
Nulls are skipped. The returned array has element type `T` even when the input has type `Nullable(T)`.

**Examples**

**simple\_int**

```sql title=Query theme={null}
SELECT arrayTopK(3, [1, 5, 2, 7, 3])
```

```response title=Response theme={null}
[7,5,3]
```

**skip\_nulls**

```sql title=Query theme={null}
SELECT arrayTopK(3, [1, NULL, 5, 2, NULL, 7])
```

```response title=Response theme={null}
[7,5,2]
```

**fewer\_than\_k**

```sql title=Query theme={null}
SELECT arrayTopK(5, [1, NULL, 2])
```

```response title=Response theme={null}
[2,1]
```

**lambda\_simple**

```sql title=Query theme={null}
SELECT arrayTopK((x) -> -x, 2, [5, 9, 1, 3])
```

```response title=Response theme={null}
[1,3]
```

**lambda\_multi**

```sql title=Query theme={null}
SELECT arrayTopK((x, y) -> y, 2, ['a', 'b', 'c'], [3, 1, 2])
```

```response title=Response theme={null}
['a','c']
```

## arrayTranspose

Introduced in: v26.4.0

Transposes a two-dimensional array.

All inner arrays must have the same length.

**Syntax**

```sql theme={null}
arrayTranspose(arr)
```

**Arguments**

* `arr` — A two-dimensional array to transpose. All inner arrays must have the same length. [`Array(Array(T))`](/docs/reference/data-types/array)

**Returned value**

A transposed two-dimensional array where element `[i][j]` of the result equals element `[j][i]` of the input. [`Array(Array(T))`](/docs/reference/data-types/array)

**Examples**

**Square matrix**

```sql title=Query theme={null}
SELECT arrayTranspose([[1, 2], [3, 4]])
```

```response title=Response theme={null}
[[1,3],[2,4]]
```

**Non-square matrix**

```sql title=Query theme={null}
SELECT arrayTranspose([[1, 2, 3], [4, 5, 6]])
```

```response title=Response theme={null}
[[1,4],[2,5],[3,6]]
```

**String elements**

```sql title=Query theme={null}
SELECT arrayTranspose([['a', 'b'], ['c', 'd']])
```

```response title=Response theme={null}
[['a','c'],['b','d']]
```

## arrayUnion

Introduced in: v24.10.0

Takes multiple arrays and returns an array which contains all elements that are present in one of the source arrays.The result contains only unique values.

**Syntax**

```sql theme={null}
arrayUnion(arr1, arr2, ..., arrN)
```

**Aliases**: `array_union`

**Arguments**

* `arrN` — N arrays from which to make the new array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array with distinct elements from the source arrays [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT
arrayUnion([-2, 1], [10, 1], [-2], []) as num_example,
arrayUnion(['hi'], [], ['hello', 'hi']) as str_example,
arrayUnion([1, 3, NULL], [2, 3, NULL]) as null_example
```

```response title=Response theme={null}
┌─num_example─┬─str_example────┬─null_example─┐
│ [10,-2,1]   │ ['hello','hi'] │ [3,2,1,NULL] │
└─────────────┴────────────────┴──────────────┘
```

## arrayUniq

Introduced in: v1.1.0

For a single argument passed, counts the number of different elements in the array.
For multiple arguments passed, it counts the number of different **tuples** made of elements at matching positions across multiple arrays.

For example `SELECT arrayUniq([1,2], [3,4], [5,6])` will form the following tuples:

* Position 1: (1,3,5)
* Position 2: (2,4,6)

It will then count the number of unique tuples. In this case `2`.

All arrays passed must have the same length.

> [!TIP]
>
> If you want to get a list of unique items in an array, you can use `arrayReduce('groupUniqArray', arr)`.

**Syntax**

```sql theme={null}
arrayUniq(arr1[, arr2, ..., arrN])
```

**Arguments**

* `arr1` — Array for which to count the number of unique elements. [`Array(T)`](/docs/reference/data-types/array)
* `[, arr2, ..., arrN]` — Optional. Additional arrays used to count the number of unique tuples of elements at corresponding positions in multiple arrays. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

For a single argument returns the number of unique
elements. For multiple arguments returns the number of unique tuples made from
elements at corresponding positions across the arrays.
[`UInt32`](/docs/reference/data-types/int-uint)

**Examples**

**Single argument**

```sql title=Query theme={null}
SELECT arrayUniq([1, 1, 2, 2])
```

```response title=Response theme={null}
2
```

**Multiple argument**

```sql title=Query theme={null}
SELECT arrayUniq([1, 2, 3, 1], [4, 5, 6, 4])
```

```response title=Response theme={null}
3
```

## arrayWithConstant

Introduced in: v20.1.0

Creates an array of length `length` filled with the constant `x`.

**Syntax**

```sql theme={null}
arrayWithConstant(N, x)
```

**Arguments**

* `length` — Number of elements in the array. [`(U)Int*`](/docs/reference/data-types/int-uint)
* `x` — The value of the `N` elements in the array, of any type.

**Returned value**

Returns an Array with `N` elements of value `x`. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayWithConstant(3, 1)
```

```response title=Response theme={null}
[1,1,1]
```

## arrayZip

Introduced in: v20.1.0

Combines multiple arrays into a single array. The resulting array contains the corresponding elements of the source arrays grouped into tuples in the listed order of arguments.

**Syntax**

```sql theme={null}
arrayZip(arr1, arr2, ... , arrN)
```

**Arguments**

* `arr1, arr2, ... , arrN` — N arrays to combine into a single array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array with elements from the source arrays grouped in tuples. Data types in the tuple are the same as types of the input arrays and in the same order as arrays are passed [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayZip(['a', 'b', 'c'], [5, 2, 1]);
```

```response title=Response theme={null}
[('a',5),('b',2),('c',1)]
```

## arrayZipUnaligned

Introduced in: v20.1.0

Combines multiple arrays into a single array, allowing for unaligned arrays (arrays of differing lengths). The resulting array contains the corresponding elements of the source arrays grouped into tuples in the listed order of arguments.

**Syntax**

```sql theme={null}
arrayZipUnaligned(arr1, arr2, ..., arrN)
```

**Aliases**: `zip`

**Arguments**

* `arr1, arr2, ..., arrN` — N arrays to combine into a single array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array with elements from the source arrays grouped in tuples. Data types in the tuple are the same as types of the input arrays and in the same order as arrays are passed. [`Array(T)`](/docs/reference/data-types/array) or [`Tuple(T1, T2, ...)`](/docs/reference/data-types/tuple)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT arrayZipUnaligned(['a'], [1, 2, 3]);
```

```response title=Response theme={null}
[('a',1),(NULL,2),(NULL,3)]
```

## array\_position

Introduced in: v26.8.0

PostgreSQL compatibility function. Returns the 1-based position of the first occurrence of the element in the array, or `NULL` when the element does not occur. A `NULL` element searches for the first `NULL` of the array, as in PostgreSQL. The native ClickHouse counterpart is `indexOf`, which returns 0 instead of `NULL`.

**Syntax**

```sql theme={null}
array_position(array, element)
```

**Arguments**

* `array` — The array to search. [`Array(T)`](/docs/reference/data-types/array)
* `element` — The element to search for. [`Any`](/docs/reference/data-types/index)

**Returned value**

The 1-based position of the first occurrence, or `NULL` when the element does not occur. [`Nullable(UInt64)`](/docs/reference/data-types/nullable)

**Examples**

**Example**

```sql title=Query theme={null}
SELECT array_position(['a', 'b'], 'b')
```

```response title=Response theme={null}
2
```

## countEqual

Introduced in: v1.1.0

Returns the number of elements in the array equal to `x`. Equivalent to `arrayCount(elem -> elem = x, arr)`.

`NULL` elements are handled as separate values.

**Syntax**

```sql theme={null}
countEqual(arr, x)
```

**Arguments**

* `arr` — Array to search. [`Array(T)`](/docs/reference/data-types/array)
* `x` — Value in the array to count. Any type.

**Returned value**

Returns the number of elements in the array equal to `x` [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT countEqual([1, 2, NULL, NULL], NULL)
```

```response title=Response theme={null}
2
```

## empty

Introduced in: v1.1.0

Checks whether the input array is empty.

An array is considered empty if it does not contain any elements.

> [!NOTE]
>
> Can be optimized by enabling the [`optimize_functions_to_subcolumns` setting](/docs/reference/settings/session-settings/optimize#optimize_functions_to_subcolumns). With `optimize_functions_to_subcolumns = 1` the function reads only [size0](/docs/reference/data-types/array.md#array-size) subcolumn instead of reading and processing the whole array column. The query `SELECT empty(arr) FROM TABLE;` transforms to `SELECT arr.size0 = 0 FROM TABLE;`.

The function also works for Strings or UUIDs.

**Syntax**

```sql theme={null}
empty(arr)
```

**Arguments**

* `arr` — Input array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns `1` for an empty array or `0` for a non-empty array [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT empty([]);
```

```response title=Response theme={null}
1
```

## emptyArrayDate

Introduced in: v1.1.0

Returns an empty Date array

**Syntax**

```sql theme={null}
emptyArrayDate()
```

**Arguments**

* None.

**Returned value**

An empty Date array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayDate()
```

```response title=Response theme={null}
[]
```

## emptyArrayDateTime

Introduced in: v1.1.0

Returns an empty DateTime array

**Syntax**

```sql theme={null}
emptyArrayDateTime()
```

**Arguments**

* None.

**Returned value**

An empty DateTime array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayDateTime()
```

```response title=Response theme={null}
[]
```

## emptyArrayFloat32

Introduced in: v1.1.0

Returns an empty Float32 array

**Syntax**

```sql theme={null}
emptyArrayFloat32()
```

**Arguments**

* None.

**Returned value**

An empty Float32 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayFloat32()
```

```response title=Response theme={null}
[]
```

## emptyArrayFloat64

Introduced in: v1.1.0

Returns an empty Float64 array

**Syntax**

```sql theme={null}
emptyArrayFloat64()
```

**Arguments**

* None.

**Returned value**

An empty Float64 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayFloat64()
```

```response title=Response theme={null}
[]
```

## emptyArrayInt16

Introduced in: v1.1.0

Returns an empty Int16 array

**Syntax**

```sql theme={null}
emptyArrayInt16()
```

**Arguments**

* None.

**Returned value**

An empty Int16 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayInt16()
```

```response title=Response theme={null}
[]
```

## emptyArrayInt32

Introduced in: v1.1.0

Returns an empty Int32 array

**Syntax**

```sql theme={null}
emptyArrayInt32()
```

**Arguments**

* None.

**Returned value**

An empty Int32 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayInt32()
```

```response title=Response theme={null}
[]
```

## emptyArrayInt64

Introduced in: v1.1.0

Returns an empty Int64 array

**Syntax**

```sql theme={null}
emptyArrayInt64()
```

**Arguments**

* None.

**Returned value**

An empty Int64 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayInt64()
```

```response title=Response theme={null}
[]
```

## emptyArrayInt8

Introduced in: v1.1.0

Returns an empty Int8 array

**Syntax**

```sql theme={null}
emptyArrayInt8()
```

**Arguments**

* None.

**Returned value**

An empty Int8 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayInt8()
```

```response title=Response theme={null}
[]
```

## emptyArrayString

Introduced in: v1.1.0

Returns an empty String array

**Syntax**

```sql theme={null}
emptyArrayString()
```

**Arguments**

* None.

**Returned value**

An empty String array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayString()
```

```response title=Response theme={null}
[]
```

## emptyArrayToSingle

Introduced in: v1.1.0

Accepts an empty array and returns a one-element array that is equal to the default value.

**Syntax**

```sql theme={null}
emptyArrayToSingle(arr)
```

**Arguments**

* `arr` — An empty array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

An array with a single value of the Array's default type. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Basic example**

```sql title=Query theme={null}
CREATE TABLE test (
  a Array(Int32),
  b Array(String),
  c Array(DateTime)
)
ENGINE = MergeTree
ORDER BY tuple();

INSERT INTO test VALUES ([], [], []);

SELECT emptyArrayToSingle(a), emptyArrayToSingle(b), emptyArrayToSingle(c) FROM test;
```

```response title=Response theme={null}
┌─emptyArrayToSingle(a)─┬─emptyArrayToSingle(b)─┬─emptyArrayToSingle(c)───┐
│ [0]                   │ ['']                  │ ['1970-01-01 00:00:00'] │
└───────────────────────┴───────────────────────┴─────────────────────────┘
```

## emptyArrayUInt16

Introduced in: v1.1.0

Returns an empty UInt16 array

**Syntax**

```sql theme={null}
emptyArrayUInt16()
```

**Arguments**

* None.

**Returned value**

An empty UInt16 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayUInt16()
```

```response title=Response theme={null}
[]
```

## emptyArrayUInt32

Introduced in: v1.1.0

Returns an empty UInt32 array

**Syntax**

```sql theme={null}
emptyArrayUInt32()
```

**Arguments**

* None.

**Returned value**

An empty UInt32 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayUInt32()
```

```response title=Response theme={null}
[]
```

## emptyArrayUInt64

Introduced in: v1.1.0

Returns an empty UInt64 array

**Syntax**

```sql theme={null}
emptyArrayUInt64()
```

**Arguments**

* None.

**Returned value**

An empty UInt64 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayUInt64()
```

```response title=Response theme={null}
[]
```

## emptyArrayUInt8

Introduced in: v1.1.0

Returns an empty UInt8 array

**Syntax**

```sql theme={null}
emptyArrayUInt8()
```

**Arguments**

* None.

**Returned value**

An empty UInt8 array. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT emptyArrayUInt8()
```

```response title=Response theme={null}
[]
```

## has

Introduced in: v1.1.0

Returns whether the array contains the specified element, the map contains the specified key, or the JSON object contains the specified path.

For JSON, nested paths are supported using dot notation (e.g., 'a.b.c').

When the first argument is a constant array and the second argument is a column or expression, `has(constant_array, column)` behaves like `column IN (constant_array)` and can use primary key and data-skipping indexes for optimization. For example, `has([1, 10, 100], id)` can leverage the primary key index if `id` is part of the `PRIMARY KEY`.

This optimization also applies when the column is wrapped in monotonic functions (e.g., `has([...], toDate(ts))`).

**Syntax**

```sql theme={null}
has(haystack, needle)
```

**Arguments**

* `haystack` — The source array, map, or JSON. [`Array`](/docs/reference/data-types/array) or [`Map`](/docs/reference/data-types/map) or [`JSON`](/docs/reference/data-types/newjson)
* `needle` — The value to search for (element in array, key in map, or path string in JSON).

**Returned value**

Returns `1` if the haystack contains the specified needle, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Array basic usage**

```sql title=Query theme={null}
SELECT has([1, 2, 3], 2)
```

```response title=Response theme={null}
1
```

**Array not found**

```sql title=Query theme={null}
SELECT has([1, 2, 3], 4)
```

```response title=Response theme={null}
0
```

**Map basic usage**

```sql title=Query theme={null}
SELECT has(map('a', 1, 'b', 2), 'b')
```

```response title=Response theme={null}
1
```

**JSON path**

```sql title=Query theme={null}
SELECT has('{"a": {"b": 1}}'::JSON, 'a.b')
```

```response title=Response theme={null}
1
```

## hasAll

Introduced in: v1.1.0

Checks whether one array is a subset of another.

* An empty array is a subset of any array.
* `Null` is processed as a value.
* The order of values in both the arrays does not matter.

**Syntax**

```sql theme={null}
hasAll(set, subset)
```

**Arguments**

* `set` — Array of any type with a set of elements. [`Array(T)`](/docs/reference/data-types/array)
* `subset` — Array of any type that shares a common supertype with `set` containing elements that should be tested to be a subset of `set`. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

* `1`, if `set` contains all of the elements from `subset`.
* `0`, otherwise.

Raises a `NO_COMMON_TYPE` exception if the set and subset elements do not share a common supertype.

**Examples**

**Empty arrays**

```sql title=Query theme={null}
SELECT hasAll([], [])
```

```response title=Response theme={null}
1
```

**Arrays containing NULL values**

```sql title=Query theme={null}
SELECT hasAll([1, Null], [Null])
```

```response title=Response theme={null}
1
```

**Arrays containing values of a different type**

```sql title=Query theme={null}
SELECT hasAll([1.0, 2, 3, 4], [1, 3])
```

```response title=Response theme={null}
1
```

**Arrays containing String values**

```sql title=Query theme={null}
SELECT hasAll(['a', 'b'], ['a'])
```

```response title=Response theme={null}
1
```

**Arrays without a common type**

```sql title=Query theme={null}
SELECT hasAll([1], ['a'])
```

```response title=Response theme={null}
Received exception:
Code: 386. DB::Exception: There is no supertype for types UInt8, String because some of them are String/FixedString/Enum and some of them are not. (NO_COMMON_TYPE)
```

**Array of arrays**

```sql title=Query theme={null}
SELECT hasAll([[1, 2], [3, 4]], [[1, 2], [3, 5]])
```

```response title=Response theme={null}
0
```

## hasAny

Introduced in: v1.1.0

Checks whether two arrays have intersection by some elements.

* `Null` is processed as a value.
* The order of the values in both of the arrays does not matter.

**Syntax**

```sql theme={null}
hasAny(arr_x, arr_y)
```

**Arguments**

* `arr_x` — Array of any type with a set of elements. [`Array(T)`](/docs/reference/data-types/array)
* `arr_y` — Array of any type that shares a common supertype with array `arr_x`. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

* `1`, if `arr_x` and `arr_y` have one similar element at least.
* `0`, otherwise.

Raises a `NO_COMMON_TYPE` exception if any of the elements of the two arrays do not share a common supertype.

**Examples**

**One array is empty**

```sql title=Query theme={null}
SELECT hasAny([1], [])
```

```response title=Response theme={null}
0
```

**Arrays containing NULL values**

```sql title=Query theme={null}
SELECT hasAny([Null], [Null, 1])
```

```response title=Response theme={null}
1
```

**Arrays containing values of a different type**

```sql title=Query theme={null}
SELECT hasAny([-128, 1., 512], [1])
```

```response title=Response theme={null}
1
```

**Arrays without a common type**

```sql title=Query theme={null}
SELECT hasAny([[1, 2], [3, 4]], ['a', 'c'])
```

```response title=Response theme={null}
Received exception:
Code: 386. DB::Exception: There is no supertype for types Array(UInt8), String because some of them are Array and some of them are not. (NO_COMMON_TYPE)
```

**Array of arrays**

```sql title=Query theme={null}
SELECT hasAll([[1, 2], [3, 4]], [[1, 2], [1, 2]])
```

```response title=Response theme={null}
1
```

## hasSubstr

Introduced in: v20.6.0

Checks whether all the elements of array2 appear in a array1 in the same exact order.
Therefore, the function will return `1`, if and only if array1 = prefix + array2 + suffix.

In other words, the functions will check whether all the elements of array2 are contained in array1 like the `hasAll` function.
In addition, it will check that the elements are observed in the same order in both array1 and array2.

* The function will return `1` if array2 is empty.
* `Null` is processed as a value. In other words `hasSubstr([1, 2, NULL, 3, 4], [2,3])` will return `0`. However, `hasSubstr([1, 2, NULL, 3, 4], [2,NULL,3])` will return `1`
* The order of values in both the arrays does matter.

Raises a `NO_COMMON_TYPE` exception if any of the elements of the two arrays do not share a common supertype.

**Syntax**

```sql theme={null}
hasSubstr(arr1, arr2)
```

**Arguments**

* `arr1` — Array of any type with a set of elements. [`Array(T)`](/docs/reference/data-types/array)
* `arr2` — Array of any type with a set of elements. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns `1` if array `arr1` contains array `arr2`. Otherwise, returns `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Both arrays are empty**

```sql title=Query theme={null}
SELECT hasSubstr([], [])
```

```response title=Response theme={null}
1
```

**Arrays containing NULL values**

```sql title=Query theme={null}
SELECT hasSubstr([1, Null], [Null])
```

```response title=Response theme={null}
1
```

**Arrays containing values of a different type**

```sql title=Query theme={null}
SELECT hasSubstr([1.0, 2, 3, 4], [1, 3])
```

```response title=Response theme={null}
0
```

**Arrays containing strings**

```sql title=Query theme={null}
SELECT hasSubstr(['a', 'b'], ['a'])
```

```response title=Response theme={null}
1
```

**Arrays with valid ordering**

```sql title=Query theme={null}
SELECT hasSubstr(['a', 'b' , 'c'], ['a', 'b'])
```

```response title=Response theme={null}
1
```

**Arrays with invalid ordering**

```sql title=Query theme={null}
SELECT hasSubstr(['a', 'b' , 'c'], ['a', 'c'])
```

```response title=Response theme={null}
0
```

**Array of arrays**

```sql title=Query theme={null}
SELECT hasSubstr([[1, 2], [3, 4], [5, 6]], [[1, 2], [3, 4]])
```

```response title=Response theme={null}
1
```

**Arrays without a common type**

```sql title=Query theme={null}
SELECT hasSubstr([1, 2, NULL, 3, 4], ['a'])
```

```response title=Response theme={null}
Received exception:
Code: 386. DB::Exception: There is no supertype for types UInt8, String because some of them are String/FixedString/Enum and some of them are not. (NO_COMMON_TYPE)
```

## indexOf

Introduced in: v1.1.0

Returns the index of the first element with value 'x' (starting from 1) if it is in the array.
If the array does not contain the searched-for value, the function returns `0`.

Elements set to `NULL` are handled as normal values.

`NaN` elements do not follow the `NULL` rule above.
A scalar comparison of two `NaN` values (`NaN = NaN`) is `0`, but `indexOf` may still report a `NaN` element as found.
Whether it does is an implementation detail. Do not rely on a specific behavior.
To find one, test for it: `arrayFirstIndex(x -> isNaN(x), arr)` returns its position, `arrayExists(x -> isNaN(x), arr)` a flag.

**Syntax**

```sql theme={null}
indexOf(arr, x)
```

**Arguments**

* `arr` — An array to search in for `x`. [`Array(T)`](/docs/reference/data-types/array)
* `x` — Value of the first matching element in `arr` for which to return an index. [`UInt64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns the index (numbered from one) of the first `x` in `arr` if it exists. Otherwise, returns `0`. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT indexOf([5, 4, 1, 3], 3)
```

```response title=Response theme={null}
4
```

**Array with nulls**

```sql title=Query theme={null}
SELECT indexOf([1, 3, NULL, NULL], NULL)
```

```response title=Response theme={null}
3
```

## indexOfAssumeSorted

Introduced in: v24.12.0

Returns the index of the first element with value 'x' (starting from `1`) if it is in the array.
If the array does not contain the searched-for value, the function returns `0`.

> [!NOTE]
>
> Unlike the `indexOf` function, this function assumes that the array is sorted in
> ascending order. If the array is not sorted, results are undefined.

**Syntax**

```sql theme={null}
indexOfAssumeSorted(arr, x)
```

**Arguments**

* `arr` — A sorted array to search. [`Array(T)`](/docs/reference/data-types/array)
* `x` — Value of the first matching element in sorted `arr` for which to return an index. [`UInt64`](/docs/reference/data-types/int-uint)

**Returned value**

Returns the index (numbered from one) of the first `x` in `arr` if it exists. Otherwise, returns `0`. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Basic example**

```sql title=Query theme={null}
SELECT indexOfAssumeSorted([1, 3, 3, 3, 4, 4, 5], 4)
```

```response title=Response theme={null}
5
```

## length

Introduced in: v1.1.0

Calculates the length of a string or array.

* For String or FixedString arguments: calculates the number of bytes in the string.
* For Array arguments: calculates the number of elements in the array.
* For QBit arguments: calculates the dimension of the vector.
* If applied to a FixedString or QBit argument, the function is a constant expression.

Please note that the number of bytes in a string is not the same as the number of
Unicode "code points" and it is not the same as the number of Unicode "grapheme clusters"
(what we usually call "characters") and it is not the same as the visible string width.

It is ok to have ASCII NULL bytes in strings, and they will be counted as well.

**Syntax**

```sql theme={null}
length(x)
```

**Aliases**: `CARDINALITY`, `OCTET_LENGTH`

**Arguments**

* `x` — Value for which to calculate the number of bytes (for String/FixedString), elements (for Array), or the dimension (for QBit). [`String`](/docs/reference/data-types/string) or [`FixedString`](/docs/reference/data-types/fixedstring) or [`Array(T)`](/docs/reference/data-types/array) or [`QBit`](/docs/reference/data-types/qbit)

**Returned value**

Returns the number of bytes in the String/FixedString `x`, the number of elements in array `x`, or the dimension of the QBit `x` [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**String example**

```sql title=Query theme={null}
SELECT length('Hello, world!')
```

```response title=Response theme={null}
13
```

**Array example**

```sql title=Query theme={null}
SELECT length(['Hello', 'world'])
```

```response title=Response theme={null}
2
```

**QBit example**

```sql title=Query theme={null}
SELECT length([0, 0, 0, 0, 0, 0, 0, 0]::QBit(Float32, 8))
```

```response title=Response theme={null}
8
```

**constexpr example**

```sql title=Query theme={null}
WITH 'hello' || toString(number) AS str
SELECT str,
isConstant(length(str)) AS str_length_is_constant,
isConstant(length(str::FixedString(6))) AS fixed_str_length_is_constant
FROM numbers(3)
```

```response title=Response theme={null}
┌─str────┬─str_length_is_constant─┬─fixed_str_length_is_constant─┐
│ hello0 │                      0 │                            1 │
│ hello1 │                      0 │                            1 │
│ hello2 │                      0 │                            1 │
└────────┴────────────────────────┴──────────────────────────────┘
```

**unicode example**

```sql title=Query theme={null}
SELECT 'ёлка' AS str1, length(str1), lengthUTF8(str1), normalizeUTF8NFKD(str1) AS str2, length(str2), lengthUTF8(str2)
```

```response title=Response theme={null}
┌─str1─┬─length(str1)─┬─lengthUTF8(str1)─┬─str2─┬─length(str2)─┬─lengthUTF8(str2)─┐
│ ёлка │            8 │                4 │ ёлка │           10 │                5 │
└──────┴──────────────┴──────────────────┴──────┴──────────────┴──────────────────┘
```

**ascii\_vs\_utf8 example**

```sql title=Query theme={null}
SELECT 'ábc' AS str, length(str), lengthUTF8(str)
```

```response title=Response theme={null}
┌─str─┬─length(str)─┬─lengthUTF8(str)─┐
│ ábc │           4 │               3 │
└─────┴─────────────┴─────────────────┘
```

## notEmpty

Introduced in: v1.1.0

Checks whether the input array is non-empty.

An array is considered non-empty if it contains at least one element.

> [!NOTE]
>
> Can be optimized by enabling the [`optimize_functions_to_subcolumns`](/docs/reference/settings/session-settings/optimize#optimize_functions_to_subcolumns) setting. With `optimize_functions_to_subcolumns = 1` the function reads only [size0](/docs/reference/data-types/array.md#array-size) subcolumn instead of reading and processing the whole array column. The query `SELECT notEmpty(arr) FROM table` transforms to `SELECT arr.size0 != 0 FROM TABLE`.

The function also works for Strings or UUIDs.

**Syntax**

```sql theme={null}
notEmpty(arr)
```

**Arguments**

* `arr` — Input array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns `1` for a non-empty array or `0` for an empty array [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT notEmpty([1,2]);
```

```response title=Response theme={null}
1
```

## notHas

Introduced in: v26.8.0

Returns whether the array does not contain the specified element, the map does not contain the specified key, or the JSON object does not contain the specified path. The negation of `has`.

**Syntax**

```sql theme={null}
notHas(haystack, needle)
```

**Arguments**

* `haystack` — The source array, map, or JSON. [`Array`](/docs/reference/data-types/array) or [`Map`](/docs/reference/data-types/map) or [`JSON`](/docs/reference/data-types/newjson)
* `needle` — The value to search for (element in array, key in map, or path string in JSON).

**Returned value**

Returns `1` if the haystack does not contain the specified needle, otherwise `0`. [`UInt8`](/docs/reference/data-types/int-uint)

**Examples**

**Array basic usage**

```sql title=Query theme={null}
SELECT notHas([1, 2, 3], 2)
```

```response title=Response theme={null}
0
```

**Array not found**

```sql title=Query theme={null}
SELECT notHas([1, 2, 3], 4)
```

```response title=Response theme={null}
1
```

**Map basic usage**

```sql title=Query theme={null}
SELECT notHas(map('a', 1, 'b', 2), 'c')
```

```response title=Response theme={null}
1
```

**JSON basic usage**

```sql title=Query theme={null}
SELECT notHas('{"a" : 1, "b" : {"c" : 2}}'::JSON, 'b.c')
```

```response title=Response theme={null}
0
```

## randomHadamardTransform

Introduced in: v26.7.0

Applies a randomized Hadamard transform to a float vector: `y = (1/sqrt(k)) * (H * D * x)`, where
`D` is a diagonal matrix of deterministic +/-1 signs chosen by `seed` and `H` is the Walsh-Hadamard
transform.

The transform is an orthogonal, **norm-preserving** rotation that spreads a vector's energy evenly
across coordinates, making the per-coordinate distribution approximately Gaussian and
data-independent. It is useful as a preprocessing step before scalar quantization, and -- when
truncated -- as a Johnson-Lindenstrauss / subsampled-randomized-Hadamard (SRHT) random projection.

The full transform (no truncation) keeps the input length. It is exact for the following lengths:

* a power of two (a plain fast Walsh-Hadamard transform);
* `2^k * m` with `m` in `{12, 20}` (orders that have a `+/-1` Hadamard matrix, e.g. `768 = 64 * 12`,
  `1536 = 128 * 12`, `3072 = 256 * 12`, `2560 = 128 * 20`), applied as the exact Kronecker transform
  `H_(2^k) (x) H_m` (no float multiplies);
* `2^k * m` with any other odd `m` up to `64` (orders that have no `+/-1` Hadamard matrix -- those
  exist only for orders `1`, `2`, and multiples of `4`), applied as the exact Kronecker transform
  `H_(2^k) (x) C_m`, where `C_m` is a real orthogonal Discrete Hartley Transform matrix. This covers
  the remaining embedding families such as `3584 = 512 * 7`, `1152 = 128 * 9`, `1408 = 128 * 11`.

A full transform of a length whose largest odd factor exceeds `64` has no exact form and would need
zero-padding to a longer power of two; it is **rejected with an exception** rather than silently
returning a longer vector. Use a supported length, or pass `output_dims` to compute a truncated
projection of an arbitrary length (see below).

The result has the same element type as the input; an empty input array returns an empty array
(`output_dims` does not apply to it).

* `seed` (optional, default `0`): selects the sign pattern; the same seed always yields the same
  transform.
* `output_dims` (optional, default the transform length): keeps only the first `output_dims`
  coordinates, turning the transform into a random projection that accepts **any** length. The
  `1/sqrt(output_dims)` scaling keeps the result norm-preserving for the full transform and
  norm-preserving in expectation when truncated. It must not exceed the transform length. Because a
  truncated prefix of the Discrete Hartley factor `C_m` does not have the uniform leverage of a
  `+/-1` Hadamard matrix, a truncating `output_dims` on a Hartley-family length (or on any length
  without an exact factor) uses the zero-padded power-of-two transform, which does keep that property.

**Syntax**

```sql theme={null}
randomHadamardTransform(vector[, seed[, output_dims]])
```

**Arguments**

* `vector` — Vector to transform. [`Array(BFloat16)`](/docs/reference/data-types/array) or [`Array(Float32)`](/docs/reference/data-types/array) or [`Array(Float64)`](/docs/reference/data-types/array)
* `seed` — Optional. Seed for the deterministic +/-1 signs (default 0). [`UInt*`](/docs/reference/data-types/int-uint)
* `output_dims` — Optional. Truncate the result to this many leading coordinates (default: the full transform length, which equals the input length for every supported dimension). Passing output\_dims also enables the transform for lengths that have no exact full-transform form. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

The transformed vector (same element type as the input). Its length is the transform length (the input length for a full transform of a supported dimension), optionally truncated to output\_dims. [`Array(BFloat16)`](/docs/reference/data-types/array) or [`Array(Float32)`](/docs/reference/data-types/array) or [`Array(Float64)`](/docs/reference/data-types/array)

**Examples**

**Full transform of a power-of-two length**

```sql title=Query theme={null}
SELECT length(randomHadamardTransform([1, 2, 3, 4]::Array(Float32)))
```

```response title=Response theme={null}
4
```

**Norm is preserved**

```sql title=Query theme={null}
SELECT round(arraySum(x -> x * x, randomHadamardTransform([1, 2, 3, 4]::Array(Float32))) - 30, 4)
```

```response title=Response theme={null}
0
```

**Truncated projection to 3 dimensions (accepts any length)**

```sql title=Query theme={null}
SELECT length(randomHadamardTransform([1, 2, 3, 4, 5, 6, 7, 8]::Array(Float32), 42, 3))
```

```response title=Response theme={null}
3
```

**Exact transform of a 2^k \* m dimension keeps the input length (no padding)**

```sql title=Query theme={null}
SELECT length(randomHadamardTransform(CAST(range(1152), 'Array(Float32)')))
```

```response title=Response theme={null}
1152
```

## range

Introduced in: v1.1.0

Returns an array of numbers from `start` to `end - 1` by `step`.

The supported types are:

* `UInt8/16/32/64`

* `Int8/16/32/64]`

* All arguments `start`, `end`, `step` must be one of the above supported types. Elements of the returned array will be a super type of the arguments.

* An exception is thrown if the function returns an array with a total length more than the number of elements specified by setting [`function_range_max_elements_in_block`](/docs/reference/settings/session-settings/function#function_range_max_elements_in_block).

* Returns `NULL` if any argument has Nullable(nothing) type. An exception is thrown if any argument has `NULL` value (Nullable(T) type).

**Syntax**

```sql theme={null}
range([start, ] end [, step])
```

**Arguments**

* `start` — Optional. The first element of the array. Required if `step` is used. Default value: `0`. - `end` — Required. The number before which the array is constructed. - `step` — Optional. Determines the incremental step between each element in the array. Default value: `1`.

**Returned value**

Array of numbers from `start` to `end - 1` by `step`. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT range(5), range(1, 5), range(1, 5, 2), range(-1, 5, 2);
```

```response title=Response theme={null}
┌─range(5)────┬─range(1, 5)─┬─range(1, 5, 2)─┬─range(-1, 5, 2)─┐
│ [0,1,2,3,4] │ [1,2,3,4]   │ [1,3]          │ [-1,1,3]        │
└─────────────┴─────────────┴────────────────┴─────────────────┘
```

## replicate

Introduced in: v1.1.0

Creates an array with a single value.

**Syntax**

```sql theme={null}
replicate(x, arr)
```

**Arguments**

* `x` — The value to fill the result array with. [`Any`](/docs/reference/data-types/index)
* `arr` — An array. [`Array(T)`](/docs/reference/data-types/array)

**Returned value**

Returns an array of the same length as `arr` filled with value `x`. [`Array(T)`](/docs/reference/data-types/array)

**Examples**

**Usage example**

```sql title=Query theme={null}
SELECT replicate(1, ['a', 'b', 'c']);
```

```response title=Response theme={null}
┌─replicate(1, ['a', 'b', 'c'])─┐
│ [1,1,1]                       │
└───────────────────────────────┘
```

## reverse

Introduced in: v1.1.0

Reverses the order of the elements in the input array or the characters in the input string.

**Syntax**

```sql theme={null}
reverse(arr | str)
```

**Arguments**

* `arr | str` — The source array or string. [`Array(T)`](/docs/reference/data-types/array) or [`String`](/docs/reference/data-types/string)

**Returned value**

Returns an array or string with the order of elements or characters reversed.

**Examples**

**Reverse array**

```sql title=Query theme={null}
SELECT reverse([1, 2, 3, 4]);
```

```response title=Response theme={null}
[4,3,2,1]
```

**Reverse string**

```sql title=Query theme={null}
SELECT reverse('abcd');
```

```response title=Response theme={null}
dcba
```

## Distance functions

All supported functions are described in [distance functions documentation](/docs/reference/functions/regular-functions/distance-functions.md).
