> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Documentation for Files

# Files

## file

Reads a file as string and loads the data into the specified column. The file content is not interpreted.

Also see table function [file](/docs/reference/functions/table-functions/file.md).

**Syntax**

```sql theme={null}
file(path[, default])
```

**Arguments**

* `path` — The path of the file relative to [user\_files\_path](/docs/reference/settings/server-settings/settings/user.md#user_files_path). Supports wildcards `*`, `**`, `?`, `{abc,def}` and `{N..M}` where `N`, `M` are numbers and `'abc', 'def'` are strings.
* `default` — The value returned if the file does not exist or cannot be accessed. Supported data types: [String](/docs/reference/data-types/string.md) and [NULL](/docs/reference/settings/formats/input-format.md#input_format_null_as_default).

**Example**

Inserting data from files a.txt and b.txt into a table as strings:

```sql theme={null}
INSERT INTO table SELECT file('a.txt'), file('b.txt');
```
