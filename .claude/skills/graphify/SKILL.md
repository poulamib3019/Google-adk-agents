---
name: graphify
description: Token-saving AI coding assistant skill. Builds a symbol-and-import graph of a large repo (or a long file) and lets you fetch only the slice you need, instead of reading entire files. Use BEFORE reading any source file longer than 300 lines, or any time you need to understand a codebase you haven't touched yet.
---

# graphify

LLMs burn tokens on long files. `graphify` turns a repo into a compact graph so you read only the slice you need.

## When to invoke

- Any file > 300 lines.
- Any new (to you) repo or subfolder.
- "Where is X defined?" / "What calls Y?" questions.
- Before a large refactor — start from the graph, not the file tree.

## How it works (mental model)

1. **Index** — walk the repo, parse every source file into a graph: nodes are symbols (functions, classes, modules), edges are imports / calls / inheritance / references.
2. **Summarize** — emit a one-line summary per symbol (signature + first docstring line).
3. **Query** — answer questions by traversing the graph instead of reading raw files.
4. **Slice** — when you do need source, read only the symbol's byte range, not the whole file.

## Operating procedure

### Step 1: Check for an existing index

Look for `.graphify/index.json` at the repo root. If present and `mtime` newer than the most recent source file, use it.

### Step 2: Build / refresh the index

If no fresh index exists, build one. Two acceptable backends:

- **Lightweight (default)**: shell out to `ctags -R --output-format=json -f .graphify/tags.json` and merge with `git ls-files`. Fast, no deps.
- **Tree-sitter (when available)**: use `tree-sitter` parsers for Python / TS / Go / Java; richer call graph.

Either way, the on-disk format is:

```json
{
  "version": 1,
  "built_at": "<iso>",
  "files": {
    "src/foo/bar.py": {
      "lang": "python",
      "symbols": [
        {"name": "Foo", "kind": "class", "line": 12, "end_line": 87,
         "summary": "Foo handles ...", "refs_out": ["util.parse", "bar.Baz"]}
      ]
    }
  },
  "symbol_index": { "Foo": ["src/foo/bar.py:12"] }
}
```

### Step 3: Answer with the graph

Before reading any source:

1. Look up the symbol in `symbol_index`.
2. If the question is "what does it do?" → return the one-line `summary`.
3. If the question is "who uses it?" → reverse-lookup `refs_out` across files.
4. Only if the answer still requires source, read **just** `line..end_line`, not the whole file.

### Step 4: Honest fallback

If the language isn't supported by the indexer (e.g. obscure DSL), fall back to a normal `Grep` + targeted `Read` — but say so out loud, so the developer knows you're spending tokens.

## Hard rules

- **Karpathy guideline #2 (simplicity)**: don't index what you don't need. A targeted Grep on one file is cheaper than building a 50k-symbol index.
- **Cache invalidation**: if you edit a file, mark its entry stale in `.graphify/index.json` so the next read rebuilds it.
- **Never commit the index** — it lives in `.graphify/` which is in `.gitignore`.
- **Cite when you've used the graph** — say "from `.graphify/index.json`" so the developer can challenge your source.

## Quick reference

| Operation | Command (lightweight backend) |
|---|---|
| Build index | `ctags -R --output-format=json -f .graphify/tags.json && python -m graphify.merge` |
| Find symbol | `jq '.symbol_index["FooBar"]' .graphify/index.json` |
| Find callers | `jq '.files[] \| .symbols[] \| select(.refs_out[] == "FooBar")' .graphify/index.json` |
| Slice read | `sed -n "${start},${end}p" <file>` |

(For LLMs without shell access, use the equivalent `Read offset/limit` + `Grep` combo.)
