> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Overview of network interfaces, drivers, and tools for connecting to ClickHouse

# Drivers and interfaces

ClickHouse provides two network interfaces (they can be optionally wrapped in TLS for additional security):

* [HTTP](/docs/concepts/features/interfaces/http.md), which is documented and easy to use directly.
* [Native TCP](/docs/concepts/features/interfaces/tcp.md), which has less overhead.

In most cases it is recommended to use an appropriate tool or library instead of interacting with those directly. The following are officially supported by ClickHouse:

* [Command-line client](/docs/concepts/features/interfaces/client.md)
* [ADBC driver](/docs/concepts/features/interfaces/adbc.md)
* [JDBC driver](/docs/integrations/language-clients/java/jdbc.md)
* [ODBC driver](/docs/concepts/features/interfaces/odbc.md)
* [C++ client library](/docs/integrations/language-clients/cpp.md)

ClickHouse also supports two RPC protocols:

* [gRPC protocol](/docs/concepts/features/interfaces/grpc.md) specially designed for ClickHouse.
* [Apache Arrow Flight](/docs/concepts/features/interfaces/arrowflight.md).

ClickHouse server provides embedded visual interfaces for power users:

* Play UI: open `/play` in the browser;
* Advanced Dashboard: open `/dashboard` in the browser;
* Binary symbols viewer for ClickHouse engineers: open `/binary` in the browser;
* ClickStack UI for observability: open `/clickstack` in the browser;

> [!NOTE]
>
> **ClickStack**
>
> This version of ClickStack is great for local debugging and quick investigation, but isn't meant for production environments. For production ready full-featured ClickStack, see [Open Source ClickStack](/docs/clickstack/getting-started/oss.md).

There are also a wide range of third-party libraries for working with ClickHouse:

* [Client libraries](/docs/integrations/language-clients/third-party/client-libraries.md)
* [Integrations](/docs/integrations/connectors/tools/third-party-libraries.md)
* [Visual interfaces](/docs/integrations/connectors/tools/gui.md)
