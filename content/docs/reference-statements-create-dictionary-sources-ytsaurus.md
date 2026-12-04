> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# YTsaurus dictionary source

> Configure YTsaurus as a dictionary source in ClickHouse.

[Experimental feature](https://clickhouse.com/docs/reference/settings/beta-and-experimental-features.md#experimental-features)

[Not supported in ClickHouse Cloud](https://clickhouse.com/docs/products/cloud/guides/cloud-compatibility.md#list-of-unsupported-features)

> [!NOTE]
>
> This is an experimental feature that may change in backwards-incompatible ways in future releases.
> Enable usage of the YTsaurus dictionary source
> using setting [`allow_experimental_ytsaurus_dictionary_source`](/docs/reference/settings/session-settings/allow-experimental#allow_experimental_ytsaurus_dictionary_source).

Example of settings:

**DDL**

```sql theme={null}
SOURCE(YTSAURUS(
    http_proxy_urls 'http://localhost:8000'
    cypress_path '//tmp/test'
    oauth_token 'password'
))
```

**Configuration file**

```xml theme={null}
<source>
    <ytsaurus>
        <http_proxy_urls>http://localhost:8000</http_proxy_urls>
        <cypress_path>//tmp/test</cypress_path>
        <oauth_token>password</oauth_token>
        <check_table_schema>1</check_table_schema>
    </ytsaurus>
</source>
```

Setting fields:

| Setting | Description |
| - | - |
| `http_proxy_urls` | URL to the YTsaurus http proxy. |
| `cypress_path` | Cypress path to the table source. |
| `oauth_token` | OAuth token. |
| `lookup_throttler_max_requests_per_second` | Maximum number of YTsaurus lookup requests per second when fetching keys for selective dictionary loads (`CACHE`, `COMPLEX_KEY_CACHE`, etc.). `0` disables throttling. The default is `200000`. |
| `lookup_max_rows_per_query` | Maximum number of rows per single YTsaurus lookup request. Selective loads are split into chunks of this size. `0`, the default, means unlimited: a selective load is sent as a single request. |
