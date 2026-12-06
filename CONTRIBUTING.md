# Contributing

1. Open an issue describing the proposed feature or bug, with reproducible steps.
2. Fork the repository, create a branch, and install requirements-dev.txt.
3. Add or update tests; run `python -m pytest -q`.
4. Submit a pull request explaining the change and any financial assumptions.

Keep the indicator engine independent of the interface and network. Do not commit private data, API credentials or market data without redistribution rights. Use synthetic fixtures in tests. New strategies must document execution timing, trading costs and known biases; avoid claims of guaranteed profits.
