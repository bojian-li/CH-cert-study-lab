> ## Documentation Index
> Fetch the complete documentation index at: https://clickhouse.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

> Overview page for settings.

# Settings Overview

## Overview

> [!NOTE]
>
> XML-based Settings Profiles and [configuration files](/docs/concepts/features/configuration/server-config/configuration-files.md) are currently not
> supported for ClickHouse Cloud. To specify settings for your ClickHouse Cloud
> service, you must use [SQL-driven Settings Profiles](/docs/concepts/features/security/access-rights.md#settings-profiles-management).

There are following main groups of ClickHouse settings:

* Global server settings
* Session settings
* Query settings
* Background operations settings

Global settings apply by default unless overridden at further levels. Session settings can be specified via profiles, user configuration and SET commands. Query settings can be provided via SETTINGS clause and are applied to individual queries. Background operations settings are applied to Mutations, Merges and potentially other operations, executed asynchronously in the background.

## Viewing non-default settings

To view which settings have been changed from their default value you can query the
`system.settings` table:

```sql theme={null}
SELECT name, value FROM system.settings WHERE changed
```

If no settings have been changed from their default value, then ClickHouse will
return nothing.

To check the value of a particular setting, you can specify the `name` of the
setting in your query:

```sql theme={null}
SELECT name, value FROM system.settings WHERE name = 'max_threads'
```

Which will return something like this:

```response theme={null}
┌─name────────┬─value───┐
│ max_threads │ auto(8) │
└─────────────┴─────────┘

1 row in set. Elapsed: 0.002 sec.
```

## Further reading

* See [global server settings](/docs/reference/settings/server-settings/settings.md) to learn more about configuring your
  ClickHouse server at the global server level.
* See [session settings](/docs/concepts/features/configuration/settings/settings-query-level.md) to learn more about configuring your ClickHouse
  server at the session level.
* See [context hierarchy](/docs/resources/develop-contribute/introduction/architecture.md#context) to learn more about configuration processing by ClickHouse.
