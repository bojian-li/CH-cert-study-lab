> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for the SimpleAggregateFunction data type

# SimpleAggregateFunction Type

## Description

The `SimpleAggregateFunction` data type stores the intermediate state of an
aggregate function, but not its full state as the [`AggregateFunction`](/docs/reference/data-types/aggregatefunction)
type does.

This optimization can be applied to functions for which the following property
holds:

> the result of applying a function `f` to a row set `S1 UNION ALL S2` can
> be obtained by applying `f` to parts of the row set separately, and then again
> applying `f` to the results: `f(S1 UNION ALL S2) = f(f(S1) UNION ALL f(S2))`.

This property guarantees that partial aggregation results are enough to compute
the combined one, so we do not have to store and process any extra data. For
example, the result of the `min` or `max` functions require no extra steps to
calculate the final result from the intermediate steps, whereas the `avg` function
requires keeping track of a sum and a count, which will be divided to get the
average in a final `Merge` step which combines the intermediate states.

Aggregate function values are commonly produced by calling an aggregate function
with the [`-SimpleState`](/docs/reference/functions/aggregate-functions/combinators#-simplestate) combinator appended to the function name.

## Syntax

```sql theme={null}
SimpleAggregateFunction(aggregate_function_name, types_of_arguments...)
```

**Parameters**

* `aggregate_function_name` - The name of an aggregate function.
* `Type` - Types of the aggregate function arguments.

## Supported functions

The following aggregate functions are supported:

* [`any`](/docs/reference/functions/aggregate-functions/any)
* [`any_respect_nulls`](/docs/reference/functions/aggregate-functions/any)
* [`anyLast`](/docs/reference/functions/aggregate-functions/anyLast)
* [`anyLast_respect_nulls`](/docs/reference/functions/aggregate-functions/anyLast)
* [`min`](/docs/reference/functions/aggregate-functions/min)
* [`max`](/docs/reference/functions/aggregate-functions/max)
* [`sum`](/docs/reference/functions/aggregate-functions/sum)
* [`sumWithOverflow`](/docs/reference/functions/aggregate-functions/sumWithOverflow)
* [`groupBitAnd`](/docs/reference/functions/aggregate-functions/groupBitAnd)
* [`groupBitOr`](/docs/reference/functions/aggregate-functions/groupBitOr)
* [`groupBitXor`](/docs/reference/functions/aggregate-functions/groupBitXor)
* [`groupArrayArray`](/docs/reference/functions/aggregate-functions/groupArrayArray)
* [`groupUniqArrayArray`](/docs/reference/functions/aggregate-functions/groupUniqArray)
* [`groupUniqArrayArrayMap`](/docs/reference/functions/aggregate-functions/combinators#-map)
* [`sumMap` (`sumMappedArrays`)](/docs/reference/functions/aggregate-functions/sumMap)
* [`minMap` (`minMappedArrays`)](/docs/reference/functions/aggregate-functions/minMap)
* [`maxMap` (`maxMappedArrays`)](/docs/reference/functions/aggregate-functions/maxMap)
* [`timeSeriesGroupArray`](/docs/reference/functions/aggregate-functions/timeSeriesGroupArray) (with a single argument of type `Array(Tuple(timestamp, value))`)

> [!NOTE]
>
> Values of the `SimpleAggregateFunction(func, Type)` have the same `Type`,
> so unlike with the `AggregateFunction` type there is no need to apply
> `-Merge`/`-State` combinators.
>
> The `SimpleAggregateFunction` type has better performance than the `AggregateFunction`
> for the same aggregate functions.

## Example

```sql theme={null}
CREATE TABLE simple (id UInt64, val SimpleAggregateFunction(sum, Double)) ENGINE=AggregatingMergeTree ORDER BY id;
```

## Related Content

* Blog: [Using Aggregate Combinators in ClickHouse](https://clickhouse.com/blog/aggregate-functions-combinators-in-clickhouse-for-arrays-maps-and-states)
* [AggregateFunction](/docs/reference/data-types/aggregatefunction.md) type.
