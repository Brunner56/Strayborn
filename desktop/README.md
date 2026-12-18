# Strayborn desktop app

The same game as `Strayborn.html`, wrapped in Electron so it runs as a normal Windows program.

- **Guitar Hero Live dongle** works (WebHID). The app picks the receiver itself when you press Connect, since there is no browser device list.
- **Gamepads, MIDI drums and the microphone** are allowed without prompts.
- **Saves** (`backline-v1` and your imported songs) are kept in `%APPDATA%\Strayborn` and survive updates.
- **Quit** button on the home menu, or **Ctrl+Q** / **Alt+F4**, closes the app.
- **F11** or **Alt+Enter** toggles full screen. **Ctrl+Shift+F12** opens dev tools.

## Build

Needs Node 22 and Python 3.

```
cd desktop
npm install
npm start          # build the game from ../src and run it
npm run dist       # Windows installer in dist/ (on Windows; on Linux needs a working wine)
npm run dist:portable   # single portable .exe (works from Linux too)
```

GitHub Actions (`.github/workflows/desktop.yml`) builds both .exe files on Windows for every push that touches `desktop/` or `src/`. Download them from the run's **Strayborn-Windows** artifact.
