# Contributing

Reports and pull requests are welcome.

## Ground rules

- English only in code, docs, tests and commit messages.
- No secrets, tokens, emails, private paths or chat IDs in any file, including history. The maintainer runs a scrub over the working tree and `git log -p --all` before publishing; a hit blocks the release.
- Tests are mandatory. Add a test for every behaviour change, and run the full suite before pushing:
  `python3 -m unittest discover -s tests -v`
- The suite must show the new property failing before it passes when the change is behavioural.
- Keep the public exit-code contract: 0 pass, 1 fail, 3 unverified, 4 usage/IO error.

## Development setup

```sh
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
```

## Style

Standard library only. No dependencies, no network, no globals in the core logic. Core functions pure; I/O only in the CLI.