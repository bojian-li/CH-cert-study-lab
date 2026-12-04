> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Applies bit-wise `OR` to a series of numbers.

# groupBitOr

## groupBitOr

Introduced in: v1.1.0

Applies bitwise OR for series of numbers.

**Syntax**

```sql theme={null}
groupBitOr(expr)
```

**Aliases**: `BIT_OR`, `bitwise_or_agg`

**Arguments**

* `expr` — Expression of `(U)Int*` type. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Returned value**

Returns a value of `(U)Int*` type. [`(U)Int*`](/docs/reference/data-types/int-uint)

**Examples**

**Bitwise OR example**

```sql title=Query theme={null}
CREATE TABLE t (num UInt32) ENGINE = Memory;
INSERT INTO t VALUES (44), (28), (13), (85);

-- Test data:
-- binary     decimal
-- 00101100 = 44
-- 00011100 = 28
-- 00001101 = 13
-- 01010101 = 85

SELECT groupBitOr(num) FROM t;
```

```response title=Response theme={null}
125
```
