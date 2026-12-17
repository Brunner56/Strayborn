# Strayborn

A Guitar Hero / Rock Band style browser game starring a gritty animal metal band. One self-contained HTML file, no libraries, made for desktop PCs.

- **Play:** open `Strayborn.html` in a desktop browser. This is the current live build.
- **Read first:** [`HANDOFF.md`](HANDOFF.md) covers the design direction, the source map, building and testing.
- **Build:** `cd src && bash build.sh` (needs Python 3 and Node). Edit the files in `src/`, never the built output.

## Branches

- `main` is the live build. `Strayborn.html` here matches what's published.
- `test` is where big changes and features land first, so they can be played in a separate test build before they reach `main`.
