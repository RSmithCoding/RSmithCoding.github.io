# Contract: Build CLI

```
python -m portfolio build [--content DIR] [--out DIR] [--base-url PATH] [--site-url URL]
python -m portfolio serve [--out DIR] [--port N]
```

| Option | Default | Meaning |
|--------|---------|---------|
| `--content` | `content` | Content data directory |
| `--out` | `dist` | Output directory (wiped and recreated) |
| `--base-url` | `/` | Path prefix for all internal links; normalised to start and end with `/` |
| `--site-url` | `""` | Absolute origin for canonical/OG URLs (e.g. `https://user.github.io`) |
| `--port` | `8000` | `serve` port; serves `--out` at the base path given at build time |

Environment overrides: `BASE_URL`, `SITE_URL`.

**Exit codes**: `0` success; `1` content validation error (stderr: `content/<file>: <entry>: <field>: <message>`, one per line); `2` other build error.

**Warnings** (stderr, exit 0): more than 3 featured projects; a project without a diagram file.
