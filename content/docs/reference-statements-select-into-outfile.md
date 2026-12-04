> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for INTO OUTFILE Clause

# INTO OUTFILE

`INTO OUTFILE` clause redirects the result of a `SELECT` query to a file on the **client** side.

Compressed files are supported. Compression type is detected by the extension of the file name (mode `'auto'` is used by default). Or it can be explicitly specified in a `COMPRESSION` clause. The compression level for a certain compression type can be specified in a `LEVEL` clause.

**Syntax**

```sql theme={null}
SELECT <expr_list> INTO OUTFILE file_name [AND STDOUT] [APPEND | TRUNCATE] [COMPRESSION type [LEVEL level]]
```

`file_name` and `type` are string literals. Supported compression types are: `'none'`, `'gzip'`, `'deflate'`, `'br'`, `'xz'`, `'zstd'`, `'lz4'`, `'bz2'`, `'snappy'`. For `snappy`, the wire format is selected by the [snappy\_mode](/docs/reference/settings/session-settings/other.md#snappy_mode) setting (`basic` by default).

`level` is a numeric literal. Positive integers in following ranges are supported: `1-12` for `gzip`, `deflate` and `lz4` types, `1-22` for `zstd` type and `1-9` for other compression types. For `gzip` and `deflate`, levels above `9` require the default build with `libdeflate`; a build without `libdeflate` supports levels `1-9`.

## Implementation Details

* This functionality is available in the [command-line client](/docs/concepts/features/interfaces/client.md) and [clickhouse-local](/docs/concepts/features/tools-and-utilities/clickhouse-local.md). Thus a query sent via [HTTP interface](/docs/concepts/features/interfaces/http.md) will fail.
* The query will fail if a file with the same file name already exists.
* The default [output format](/docs/reference/formats/index.md) is `TabSeparated` (like in the command-line client batch mode). Use [FORMAT](/docs/reference/statements/select/format.md) clause to change it.
* If `AND STDOUT` is mentioned in the query then the output that is written to the file is also displayed on standard output. If used with compression, the plaintext is displayed on standard output.
* If `APPEND` is mentioned in the query then the output is appended to an existing file. If compression is used, append cannot be used. Formats that do not support appending, such as `JSON`, `Parquet`, `Arrow`, `ORC` and `Avro`, cannot be appended to a non-empty file: the query fails with `CANNOT_APPEND_TO_FILE`. When appending to a non-empty file, the header of formats such as `CSVWithNames` is not written again.
* When writing to a file that already exists, `APPEND` or `TRUNCATE` must be used.

**Example**

Execute the following query using [command-line client](/docs/concepts/features/interfaces/client.md):

```bash title="Query" theme={null}
clickhouse-client --query="SELECT 1,'ABC' INTO OUTFILE 'select.gz' FORMAT CSV;"
zcat select.gz
```

```text title="Response" theme={null}
1,"ABC"
```
