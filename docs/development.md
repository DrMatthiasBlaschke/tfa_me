# Development

The `tests/` directory preserves the original Home Assistant Core tests, fixtures and snapshots. These are **not standalone custom-component tests**; run them in the existing Core checkout under `tests/components/tfa_me/`, with the Python files in `homeassistant/components/tfa_me/` and the original Core manifest and translations (`strings.json`). Do not copy the Marketplace manifest into Core.

```bash
pytest tests/components/tfa_me/ -v --cov=homeassistant.components.tfa_me --cov-report=term-missing
```

The existing Core fork remains the development and test environment. The Marketplace repository contains the distribution files. Both validation workflows run after upload to GitHub.

## Release checklist

- Run the Core tests, snapshots, Ruff, Mypy and Hassfest.
- Publish any required library update to PyPI (v1.1.0 requires `tfa-me-ha-local==1.0.12`).
- Copy the tested integration files and tests; preserve the Marketplace manifest fields, branding and workflows. Use compiled English translations and update German translations.
- Test an upgrade and a fresh setup on Home Assistant 2026.12.0, including Zeroconf and A7. Verify existing entity IDs and configuration remain intact.
- Commit and push normally; do not rewrite branch history.
- Require both HACS and Hassfest GitHub workflows to pass before publishing.
- Publish a stable GitHub release tagged `v1.1.0`, matching manifest version `1.1.0`, and verify the Marketplace update.

The existing license and branding are retained. Confirm rights if not already done.
