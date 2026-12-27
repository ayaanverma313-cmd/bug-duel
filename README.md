# Bug Duel

Compare C++17 solutions for the integer-array input format. The seeded demo compares two maximum-element implementations. One initializes its accumulator to zero and fails on all-negative arrays.

## Reproduce the bug

The reference prints `-1` for this input. The challenger prints `0` because its starting value beats every negative number.

```text
1
-1
```

The search tries the original array, deletes chunks, then simplifies individual numbers. It assumes deterministic programs and reuses outputs for identical arrays within one search. The report counts unique inputs actually run against the pair.

Run the search tests with Python alone, without Docker, Streamlit or API keys.

```sh
python -m unittest -v test_duel
```

## Run locally

Use Python 3.11 or newer. In a virtual environment in this repository, run:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Claude features are optional. Set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` to an API key and a vision-capable Messages API model ID available to your account. Restart the app after setting them. Clicking a Claude control sends the selected material to Anthropic and may incur API charges. The local demo uses no key.

Start Docker and pull the official image with `docker pull gcc:14` first. Each program gets a separate network-disabled container. For trusted code on your own computer, install g++, set `BUG_DUEL_TRUSTED_LOCAL=1` (PowerShell: `$env:BUG_DUEL_TRUSTED_LOCAL='1'`), and tick the trusted execution option. Keep this app local. The search reduces failing cases by deleting chunks and simplifying integers. It finds a small witness, with no guarantee of a global minimum. Claude can propose extra test arrays from the two source files.

