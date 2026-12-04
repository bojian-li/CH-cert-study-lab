> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> The `median*` functions are the aliases for the corresponding `quantile*` functions. They calculate median of a numeric data sample.

# median

The `median*` functions are the aliases for the corresponding `quantile*` functions. They calculate median of a numeric data sample.

Functions:

* `median` — Alias for [quantile](/docs/reference/functions/aggregate-functions/quantile.md).
* `medianDeterministic` — Alias for [quantileDeterministic](/docs/reference/functions/aggregate-functions/quantileDeterministic.md).
* `medianExact` — Alias for [quantileExact](/docs/reference/functions/aggregate-functions/quantileExact.md).
* `medianExactWeighted` — Alias for [quantileExactWeighted](/docs/reference/functions/aggregate-functions/quantileExactWeighted.md).
* `medianTiming` — Alias for [quantileTiming](/docs/reference/functions/aggregate-functions/quantileTiming.md).
* `medianTimingWeighted` — Alias for [quantileTimingWeighted](/docs/reference/functions/aggregate-functions/quantileTimingWeighted.md).
* `medianTDigest` — Alias for [quantileTDigest](/docs/reference/functions/aggregate-functions/quantileTDigest.md).
* `medianTDigestWeighted` — Alias for [quantileTDigestWeighted](/docs/reference/functions/aggregate-functions/quantileTDigestWeighted.md).
* `medianBFloat16` — Alias for [quantileBFloat16](/docs/reference/functions/aggregate-functions/quantileBFloat16.md).
* `medianDD` — Alias for [quantileDD](/docs/reference/functions/aggregate-functions/quantileddsketch.md).

**Example**

Input table:

```text theme={null}
┌─val─┐
│   1 │
│   1 │
│   2 │
│   3 │
└─────┘
```

```sql title="Query" theme={null}
SELECT medianDeterministic(val, 1) FROM t;
```

```text title="Response" theme={null}
┌─medianDeterministic(val, 1)─┐
│                         1.5 │
└─────────────────────────────┘
```
