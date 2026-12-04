> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Using JOINs in ClickHouse

> How to join tables in ClickHouse

ClickHouse supports a wide selection of JOIN algorithms that trade execution speed for memory use. For JOIN syntax and semantics, see the [`JOIN` clause reference](/docs/reference/statements/select/join). For prescriptive optimization guidance and worked examples, see [Minimize and optimize JOINs](/docs/concepts/best-practices/minimize-optimize-joins.md).

## Choosing a JOIN algorithm

ClickHouse supports a number of [join algorithms](https://clickhouse.com/blog/clickhouse-fully-supports-joins-part1). These algorithms typically trade memory usage for performance. The following provides an overview of the ClickHouse join algorithms based on their relative memory consumption and execution time:

![speed by memory for joins](https://mintcdn.com/private-7c7dfe99/RmrqVxuoD5jjFNYu/images/guides/joins-2.png?fit=max\&auto=format\&n=RmrqVxuoD5jjFNYu\&q=85\&s=951f3d9ef653b04b97f84d6b42fb0e93)

These algorithms dictate the manner in which a join query is planned and executed. By default, ClickHouse uses the direct or the hash join algorithm based on the used join type and strictness and engine of the joined tables. Alternatively, ClickHouse can be configured to adaptively choose and dynamically change the join algorithm to use at runtime, depending on resource availability and usage: When `join_algorithm=auto`, ClickHouse tries the hash join algorithm first, and if that algorithm's memory limit is violated, the algorithm is switched on the fly to partial merge join. You can observe which algorithm was chosen via trace logging. ClickHouse also allows you to specify the desired join algorithm themselves via the `join_algorithm` setting.

The supported `JOIN` types for each join algorithm are shown below and should be considered prior to optimization:

![join features](https://mintcdn.com/private-7c7dfe99/RmrqVxuoD5jjFNYu/images/guides/joins-3.webp?fit=max\&auto=format\&n=RmrqVxuoD5jjFNYu\&q=85\&s=bb4f750cfaf40dd5a090308099f6299b)

A full detailed description of each `JOIN` algorithm can be found [here](https://clickhouse.com/blog/clickhouse-fully-supports-joins-hash-joins-part2), including their pros, cons, and scaling properties.

Selecting the appropriate join algorithms depends on whether you're looking to optimize for memory or performance.
