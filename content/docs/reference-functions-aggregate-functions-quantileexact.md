> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> quantileExact, quantileExactLow, quantileExactHigh, quantileExactExclusive, quantileExactInclusive functions

# quantileExact Functions

## quantileExact

Introduced in: v1.1.0

Exactly computes the [quantile](https://en.wikipedia.org/wiki/Quantile) of a numeric data sequence.

To get exact value, all the passed values are combined into an array, which is then partially sorted.
Therefore, the function consumes `O(n)` memory, where `n` is a number of values that were passed.
However, for a small number of values, the function is very effective.

When using multiple `quantile*` functions with different levels in a query, the internal states are not combined (that is, the query works less efficiently than it could).
In this case, use the [`quantiles`](/docs/reference/functions/aggregate-functions/quantiles#quantiles) function.

**Syntax**

```sql theme={null}
quantileExact(level)(expr)
```

**Aliases**: `medianExact`

**Parameters**

* `level` — Optional. Level of quantile. Constant floating-point number from 0 to 1. We recommend using a `level` value in the range of `[0.01, 0.99]`. Default value: 0.5. At `level=0.5` the function calculates median. [`Float*`](/docs/reference/data-types/float)

**Arguments**

* `expr` — Expression over the column values resulting in numeric data types, `Date`, `DateTime` or `DateTime64`. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Int128`](/docs/reference/data-types/int-uint) or [`UInt128`](/docs/reference/data-types/int-uint) or [`Int256`](/docs/reference/data-types/int-uint) or [`UInt256`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal*`](/docs/reference/data-types/decimal) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime) or [`DateTime64`](/docs/reference/data-types/datetime64)

**Returned value**

Quantile of the specified level. For numeric data types the output format will be the same as the input format. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Int128`](/docs/reference/data-types/int-uint) or [`UInt128`](/docs/reference/data-types/int-uint) or [`Int256`](/docs/reference/data-types/int-uint) or [`UInt256`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal*`](/docs/reference/data-types/decimal) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime) or [`DateTime64`](/docs/reference/data-types/datetime64)

**Examples**

**Computing exact quantile**

```sql title=Query theme={null}
SELECT quantileExact(number) FROM numbers(10);
```

```response title=Response theme={null}
┌─quantileExact(number)─┐
│                     5 │
└───────────────────────┘
```

**See Also**

* [median](/docs/reference/functions/aggregate-functions/median.md)
* [quantiles](/docs/reference/functions/aggregate-functions/quantiles.md)
