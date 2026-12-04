> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Calculates the approximate number of different argument values, using the Theta Sketch Framework.

# uniqTheta

## uniqTheta

Introduced in: v21.6.0

Calculates the approximate number of different argument values, using the [Theta Sketch Framework](https://datasketches.apache.org/docs/Theta/ThetaSketches.html#theta-sketch-framework).

> **Implementation details**
>
> This function calculates a hash for all parameters in the aggregate, then uses it in calculations.
> It uses the [KMV](https://datasketches.apache.org/docs/Theta/InverseEstimate.html) algorithm to approximate the number of different argument values.
>
> 4096(2^12) 64-bit sketch are used.
> The size of the state is about 41 KB.
>
> The relative error is 3.125% (95% confidence), see the [relative error table](https://datasketches.apache.org/docs/Theta/ThetaErrorTable.html) for detail.

**Syntax**

```sql theme={null}
uniqTheta(x[, ...])
```

**Arguments**

* `x` — The function takes a variable number of parameters. [`Tuple(T)`](/docs/reference/data-types/tuple) or [`Array(T)`](/docs/reference/data-types/array) or [`Date`](/docs/reference/data-types/date) or [`DateTime`](/docs/reference/data-types/datetime) or [`String`](/docs/reference/data-types/string) or [`(U)Int*`](/docs/reference/data-types/int-uint) or [`Float*`](/docs/reference/data-types/float) or [`Decimal`](/docs/reference/data-types/decimal)

**Returned value**

Returns a UInt64-type number representing the approximate number of different argument values. [`UInt64`](/docs/reference/data-types/int-uint)

**Examples**

**Basic usage**

```sql title=Query theme={null}
CREATE TABLE example_theta
(
    id UInt32,
    category String
)
ENGINE = Memory;

INSERT INTO example_theta VALUES
(1, 'A'), (2, 'B'), (3, 'A'), (4, 'C'), (5, 'B'), (6, 'A');

SELECT uniqTheta(category) as theta_unique_categories
FROM example_theta;
```

```response title=Response theme={null}
┌─theta_unique_categories─┐
│                       3 │
└─────────────────────────┘
```

**See Also**

* [uniq](/docs/reference/functions/aggregate-functions/uniq.md)
* [uniqCombined](/docs/reference/functions/aggregate-functions/uniqCombined.md)
* [uniqCombined64](/docs/reference/functions/aggregate-functions/uniqCombined64.md)
* [uniqHLL12](/docs/reference/functions/aggregate-functions/uniqHLL12.md)
* [uniqExact](/docs/reference/functions/aggregate-functions/uniqExact.md)
