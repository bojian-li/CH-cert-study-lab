> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Computes an approximate quantile of a numeric data sequence using the t-digest algorithm.

# quantileTDigest

## quantileTDigest

Introduced in: v1.1.0

Computes an approximate [quantile](https://en.wikipedia.org/wiki/Quantile) of a numeric data sequence using the [t-digest](https://github.com/tdunning/t-digest/blob/master/docs/t-digest-paper/histo.pdf) algorithm.

Memory consumption is `log(n)`, where `n` is a number of values. The result depends on the order of running the query, and is nondeterministic.

The performance of the function is lower than performance of [`quantile`](/docs/reference/functions/aggregate-functions/quantile) or [`quantileTiming`](/docs/reference/functions/aggregate-functions/quantileTiming). In terms of the ratio of State size to precision, this function is much better than `quantile`.

When using multiple `quantile*` functions with different levels in a query, the internal states are not combined (that is, the query works less efficiently than it could). In this case, use the [`quantiles`](/docs/reference/functions/aggregate-functions/quantiles#quantiles) function.

**Syntax**

```sql theme={null}
quantileTDigest(level)(expr)
```

**Aliases**: `medianTDigest`

**Parameters**

* `level` — Optional. Level of quantile. Constant floating-point number from 0 to 1. We recommend using a `level` value in the range of `[0.01, 0.99]`. Default value: 0.5. At `level=0.5` the function calculates median. [`Float*`](/docs/reference/data-types/float)

**Arguments**

* `expr` — Expression over the column values resulting in numeric data types, `Date` or `DateTime`. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime)

**Returned value**

Approximate quantile of the specified level. For `Date` and `DateTime` inputs the output format matches the input format. [`Float32`](/docs/reference/data-types/float) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime)

**Examples**

**Computing quantile with t-digest**

```sql title=Query theme={null}
SELECT quantileTDigest(number) FROM numbers(10);
```

```response title=Response theme={null}
┌─quantileTDigest(number)─┐
│                       4 │
└─────────────────────────┘
```

**See Also**

* [median](/docs/reference/functions/aggregate-functions/median.md)
* [quantiles](/docs/reference/functions/aggregate-functions/quantiles.md)
