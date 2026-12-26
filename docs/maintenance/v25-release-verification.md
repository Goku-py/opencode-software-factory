# V25 release verification

- The V25 factory remains the distributable local OpenCode installation.
  Benchmark demos and their generated evidence were removed.
- Retired V24 material was preserved in the archive. Moving the old OpenCode
  definitions out of discovery paths prevents them from overriding V25.
- The installer and Doctor resolve MCP keys from the active user's OpenCode
  configuration directory. Process variables take precedence. Project
  `.env` files are never loaded, copied or removed.
- The launcher was verified from a separate temporary project against a local
  MCP server using a disposable fake key. The runtime connected and received
  the key. Existing configured GitHub and Firecrawl connections also connected.
  Context7 was skipped because its key was missing.
- Repository verification passed 35 tests. Disposable installer preview,
  fresh install, repeat install, Doctor, OpenCode discovery and local MCP
  discovery passed. Live allow, deny and ask probes passed.
- A clean staged export was checked with a fresh profile. Orchestrator,
  Build and Plan were discovered and the expected permission rules loaded.
- Staged content was checked for private-key markers, common token patterns,
  credential-bearing URLs, machine-specific paths and private key filenames.
  No matches were found. This pattern scan cannot guarantee absence of secrets.
