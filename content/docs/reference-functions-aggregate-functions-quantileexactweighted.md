> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Exactly computes the quantile of a numeric data sequence, taking into account the weight of each element.

# quantileExactWeighted

## quantileExactWeighted

Introduced in: v1.1.0

Exactly computes the [quantile](https://en.wikipedia.org/wiki/Quantile) of a numeric data sequence, taking into account the weight of each element.

To get the exact value, all the passed values are combined into an array, which is then partially sorted.
Each value is counted with its weight, as if it is present `weight` times.
A hash table is used in the algorithm.
Because of this, if the passed values are frequently repeated, the function consumes less RAM than [`quantileExact`](/docs/reference/functions/aggregate-functions/quantileExact#quantileExact).
You can use this function instead of `quantileExact` and specify the weight 1.

When using multiple `quantile*` functions with different levels in a query, the internal states are not combined (that is, the query works less efficiently than it could).
In this case, use the [quantiles](/docs/reference/functions/aggregate-functions/quantiles.md#quantiles) function.

**Syntax**

```sql theme={null}
quantileExactWeighted(level)(expr, weight)
```

**Aliases**: `medianExactWeighted`

**Parameters**

* `level` — Optional. Level of quantile. Constant floating-point number from 0 to 1. We recommend using a `level` value in the range of `[0.01, 0.99]`. Default value: 0.5. At `level=0.5` the function calculates median. [`Float*`](/docs/reference/data-types/float)

**Arguments**

* `expr` — Expression over the column values resulting in numeric data types, `Date`, `DateTime` or `DateTime64`. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Int128`](/docs/reference/data-types/int-uint) or [`UInt128`](/docs/reference/data-types/int-uint) or [`Int256`](/docs/reference/data-types/int-uint) or [`UInt256`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal*`](/docs/reference/data-types/decimal) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime) or [`DateTime64`](/docs/reference/data-types/datetime64)
* `weight` — Column with weights of sequence members. Weight is a number of value occurrences. [`UInt*`](/docs/reference/data-types/int-uint)

**Returned value**

Quantile of the specified level. For numeric data types the output format matches the input format. [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Int128`](/docs/reference/data-types/int-uint) or [`UInt128`](/docs/reference/data-types/int-uint) or [`Int256`](/docs/reference/data-types/int-uint) or [`UInt256`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal*`](/docs/reference/data-types/decimal) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime) or [`DateTime64`](/docs/reference/data-types/datetime64)

**Examples**

**Computing exact weighted quantile**

```sql title=Query theme={null}
CREATE TABLE t (
    n Int32,
    val UInt32
) ENGINE = Memory;

-- Insert the sample data
INSERT INTO t VALUES
(0, 3),
(1, 2),
(2, 1),
(5, 4);

SELECT quantileExactWeighted(n, val) FROM t;
```

```response title=Response theme={null}
┌─quantileExactWeighted(n, val)─┐
│                             1 │
└───────────────────────────────┘
```

**See Also**

* [median](/docs/reference/functions/aggregate-functions/median.md)
* [quantiles](/docs/reference/functions/aggregate-functions/quantiles.md)
