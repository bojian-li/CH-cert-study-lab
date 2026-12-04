> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Obtain your Cloud connection details

> Learn how to find the hostname, port, and credentials for your ClickHouse Cloud service so you can connect from external clients, CLIs, and applications.

[All quickstarts](/docs/get-started/quickstarts/home.md)

Real-Time AnalyticsData WarehousingObservabilityAI/MLCloud

This page covers locating the connection details for an existing ClickHouse Cloud service - the hostname, port numbers, username, and password - from the command line with the [ClickHouse CLI](/docs/products/cloud/features/cli.md) (`clickhousectl`). Commands are non-interactive; `clickhousectl` emits JSON with `--json`.

## Prerequisites

Install the ClickHouse CLI:

```bash theme={null}
curl https://clickhouse.com/cli | sh
```

You also need `jq`.

The write steps below require [API key authentication](/docs/products/cloud/features/admin-features/api/openapi.md): `cloud service start` (only if your service is `stopped`) and `reset-password`. OAuth login is read-only and covers only the read steps (`service list`, `service get`):

```bash theme={null}
clickhousectl cloud auth login --api-key <YOUR_KEY> --api-secret <YOUR_SECRET>
```

Alternatively, set the `CLICKHOUSE_CLOUD_API_KEY` and `CLICKHOUSE_CLOUD_API_SECRET` environment variables. Verify with `clickhousectl cloud auth status`; expect an entry with scope `read/write`.

You should also have an existing ClickHouse Cloud service to retrieve connection details from, for example one created in the [Create your first Cloud service](/docs/get-started/quickstarts/create-your-first-service-on-cloud.md) quickstart or in the [Cloud quick start](/docs/getting-started/quick-start/cloud.md) CLI flow.

## Find your service

List the services in your organization and note the ID of the one you want to connect to:

```bash theme={null}
clickhousectl cloud service list --json | jq -r '.[] | [.id, .name, .state] | @tsv'
```

```text theme={null}
9c2d4e61-7a35-49c8-8f0e-2b5a1d7c3e90	my-first-service	running
```

Save the service ID; every other command in this guide takes it as an argument. To look it up by name:

```bash theme={null}
CH_ID=$(clickhousectl cloud service list --json | jq -r '.[] | select(.name == "my-first-service") | .id')
```

You'll need the service running to verify connectivity in a later step. If its state is `stopped`, start it and poll until it is `running` (a service that is `idle` from idle scaling wakes automatically on the first connection, so it needs no action here):

```bash theme={null}
clickhousectl cloud service start "$CH_ID"
while [ "$(clickhousectl cloud service get "$CH_ID" --json | jq -r .state)" != "running" ]; do
  sleep 15
done
```

## Get your connection details

`clickhousectl cloud service get` returns the full service details, including one endpoint per exposed protocol. Save the response and extract the pieces you need:

```bash theme={null}
clickhousectl cloud service get "$CH_ID" --json > service.json
jq '.endpoints' service.json
```

```json theme={null}
[
  {
    "host": "abc123.us-east-1.aws.clickhouse.cloud",
    "port": 9440,
    "protocol": "nativesecure"
  },
  {
    "host": "abc123.us-east-1.aws.clickhouse.cloud",
    "port": 8443,
    "protocol": "https"
  }
]
```

These are the two main network protocols of ClickHouse Cloud, each on its own port:

* **Native protocol (`nativesecure`, port 9440)** - A binary protocol used by `clickhouse-client`, `clickhouse-local`, and most language-specific drivers. It is the fastest option and supports all ClickHouse features. TLS is required on Cloud.
* **HTTPS protocol (`https`, port 8443)** - An HTTP-based interface useful for REST clients, `curl`, web-based tools, and drivers that prefer HTTP. Also requires TLS on Cloud.

Both protocols require TLS encryption when connecting to ClickHouse Cloud - you cannot connect over plaintext. Most tools handle this automatically when you specify the correct port, but you may need to pass a `--secure` flag or set `ssl=true` depending on the client. For most quickstarts and CLI workflows in this series, you'll use the **native protocol on port 9440**.

Extract the hostname and ports:

```bash theme={null}
CH_HOST=$(jq -r '.endpoints[] | select(.protocol == "nativesecure") | .host' service.json)
CH_NATIVE_PORT=$(jq -r '.endpoints[] | select(.protocol == "nativesecure") | .port' service.json)
CH_HTTPS_PORT=$(jq -r '.endpoints[] | select(.protocol == "https") | .port' service.json)
```

The username is `default` unless you created additional database users.

## Get a password

The password for the `default` user is returned exactly once, by `clickhousectl cloud service create` - no API or CLI call can read it back later. If you saved it at creation time, assign it to the variable the later steps use and skip the reset:

```bash theme={null}
CH_PASSWORD='<your saved password>'
```

If it's lost, generate a new one:

```bash theme={null}
CH_PASSWORD=$(clickhousectl cloud service reset-password "$CH_ID" --json | jq -r .password)
```

> [!WARNING]
>
> `reset-password` invalidates the previous password for the `default` user immediately - any client still configured with the old password stops authenticating. If the service is part of a [warehouse](/docs/products/cloud/features/infrastructure/warehouses.md), database users are shared across all services in that warehouse, so the reset rotates the password for every sibling service too. Like the original, the new password is returned only once, so store it somewhere safe.

## Save your connection details for reuse

You'll use these connection details frequently across quickstarts. To avoid retyping them every time, you can export them as environment variables in your terminal session:

```bash theme={null}
export CLICKHOUSE_HOST=$CH_HOST
export CLICKHOUSE_USER=default
export CLICKHOUSE_PASSWORD=$CH_PASSWORD
```

> [!WARNING]
>
> These environment variables only persist for your current terminal session. Do not store passwords in shell profile files (`.bashrc`, `.zshrc`) or commit them to version control.

## Verify connectivity

Verify the HTTPS interface (port 8443) with `curl`:

```bash theme={null}
curl --user "$CLICKHOUSE_USER:$CLICKHOUSE_PASSWORD" \
  "https://$CLICKHOUSE_HOST:8443/?query=SELECT%201"
```

```text theme={null}
1
```

Verify the native protocol (port 9440) with [**clickhouse client**](/docs/concepts/features/interfaces/client.md). The ClickHouse CLI manages the `clickhouse` binary for you, so if you don't already have it, `clickhousectl local use latest` installs it and symlinks it to `~/.local/bin/clickhouse`. Then:

```bash theme={null}
clickhouse client --host "$CLICKHOUSE_HOST" --secure --port 9440 \
  --user "$CLICKHOUSE_USER" --password "$CLICKHOUSE_PASSWORD" \
  --query "SELECT concat('Connected to ClickHouse ', version(), ' as ', currentUser())"
```

```text theme={null}
Connected to ClickHouse 26.2.1.558 as default
```

## Cleanup

This guide only reads service metadata and (optionally) resets a password - it creates no new cloud resources, so there is nothing to clean up.

One exception: if your service was `stopped` and you started it just to verify connectivity, it now keeps running and billing for compute. Stop it again if you don't need it running yet:

```bash theme={null}
clickhousectl cloud service stop "$CH_ID"
```

## Next steps

You now have all the connection details needed to connect to your ClickHouse Cloud service from any external tool. The hostname, port, username, and password you found here are used throughout the rest of the quickstart series.

Check out the following quickstarts next:

* [Insert data using clickhouse-client](/docs/get-started/quickstarts/insert-data-using-clickhouse-client.md)
* [Create your first MergeTree table](/docs/get-started/quickstarts/create-your-first-mergetree-table.md)

Or go deeper with the reference documentation:

* [Native interface (TCP)](/docs/concepts/features/interfaces/tcp.md)
* [HTTP interface](/docs/concepts/features/interfaces/http.md)
