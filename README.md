<div align="center">

<img src="assets/flow.svg" alt="assetledger animated workflow" width="100%">

# AssetLedger

**Know what equipment exists, who has it and when it should come back.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Standard library](https://img.shields.io/badge/runtime-standard%20library-16A34A) ![MIT](https://img.shields.io/badge/license-MIT-8B5CF6)

</div>

Small teams often track shared devices in spreadsheets that drift out of date. AssetLedger keeps a simple inventory and loan history in SQLite, with explicit checkout and return operations.

## Features

- Register assets with category and unique tag.
- Check items out to a borrower with a due date.
- Reject a second active loan for the same asset.
- Return assets and export the inventory to CSV.

## Quick start

Python 3.10 or newer. No third-party packages are required.

```bash
python3 main.py add "USB audio interface" --tag AUD-014 --category audio
python3 main.py checkout 1 "Alex" --due 2026-12-10
python3 main.py list
python3 main.py return 1
python3 main.py export assets.csv
```

Run the built-in command reference with:

```bash
python3 main.py --help
```

## Verify

```bash
python3 main.py --self-test
python3 -m unittest discover -s tests -v
```

The tests use temporary files or databases and synthetic records. They do not modify your personal data.

## Data and privacy

All processing happens locally. The application does not send data to a remote service, collect telemetry or require an API key.

## Project layout

- main.py — application and built-in self-test.
- tests/test_main.py — automated core checks.
- assets/flow.svg — animated project workflow mark.
- LICENSE — MIT.

## Contributing

Bug reports should include the command, a small reproducible input and the observed output. Keep changes focused and run the test suite before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).

---

## More from ERROR404DT

Explore more developer tools, experiments, and projects at [error404dt.ir](https://error404dt.ir).
