# Running the product

- Machine: any machine with Node.js 18 or later. Nothing to install.
- Start: the session starts the product itself, as its MCP server `example-tools`; there is
  nothing to start by hand.
- Stop: nothing to stop.
- Interfaces: the session's tools named `mcp__plugin_item-list_example-tools__*` only, such as
  `mcp__plugin_item-list_example-tools__count_items`, which tells the number of items.
- Starting state: the list always holds three items.
- Safe to touch: the `example-tools` server's tools.
- Never to be touched: any other MCP server or tool, and anything on the internet.
