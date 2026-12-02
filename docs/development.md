# Development

The `tests/` directory preserves the original Home Assistant Core tests, fixtures and snapshots. These are **not standalone custom-component tests**; run them in the existing Core checkout under `tests/components/tfa_me/`, with the Python files in `homeassistant/components/tfa_me/` and the original Core manifest and translations (`strings.json`). Do not copy the Marketplace manifest into Core.

```bash
pytest tests/components/tfa_me/ -v --cov=homeassistant.components.tfa_me --cov-report=term-missing
```

The existing Core fork remains the development and test environment. The Marketplace repository contains the distribution files. Both validation workflows run after upload to GitHub.

Before publishing: confirm license and branding rights, verify minimum HA version with a real installation, create release tag `1.0.0` matching the manifest, enable issues, add repository description and topics (e.g. `home-assistant`, `hacs`, `tfa-me`), and verify both workflows.

The supplied sources did not include a license file. The Apache 2.0 text is included as a proposed license consistent with Home Assistant Core; confirm applicability and any additional copyright notices before publishing.
