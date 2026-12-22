// Strayborn desktop app: runs the same single-file game inside Electron's Chrome,
// with the USB guitar (WebHID), MIDI drums, gamepads and microphone allowed,
// and saves kept on this PC.
const { app, BrowserWindow, session, protocol, net, Menu, shell, ipcMain, dialog } = require('electron');
const path = require('path');
const { pathToFileURL } = require('url');

// The game is served from strayborn://game/ so its origin never changes.
// Saves (localStorage 'backline-v1' and the 'backline' song database) live under
// %APPDATA%\Strayborn and survive updates and reinstalls to a different folder.
protocol.registerSchemesAsPrivileged([{
  scheme: 'strayborn',
  privileges: { standard: true, secure: true, supportFetchAPI: true, corsEnabled: true, stream: true }
}]);

// Guitar Hero Live PS3/PS4/Wii U receiver: vendor 0x1430 (Red Octane), product 0x07bb
const GHL = d => d.vendorId === 0x1430 && d.productId === 0x07bb;
const ALLOWED = new Set(['hid', 'media', 'midi', 'midiSysex', 'fullscreen', 'pointerLock', 'clipboard-sanitized-write']);

// A second copy hands over to the one already running and stops right here (app.quit() alone would still open a window first)
if (!app.requestSingleInstanceLock()) app.exit(0);

// On laptops with two graphics chips, run on the fast one
app.commandLine.appendSwitch('force_high_performance_gpu');

let win = null;

function setup(ses) {
  ses.setPermissionRequestHandler((_wc, perm, cb) => cb(ALLOWED.has(perm)));
  ses.setPermissionCheckHandler((_wc, perm) => ALLOWED.has(perm));
  // Let the game re-open a receiver it used before without asking again
  ses.setDevicePermissionHandler(d => d.deviceType === 'hid');
  // Chrome shows a device chooser for navigator.hid.requestDevice(); Electron has none,
  // so pick the guitar receiver ourselves (or the first device the game's filter matched).
  ses.on('select-hid-device', (e, details, cb) => {
    e.preventDefault();
    const pick = details.deviceList.find(GHL) || details.deviceList[0];
    cb(pick ? pick.deviceId : '');
  });
  ses.on('hid-device-added', () => {});
  ses.on('hid-device-removed', () => {});
}

function createWindow() {
  win = new BrowserWindow({
    width: 1600, height: 900, minWidth: 960, minHeight: 540,
    backgroundColor: '#000000',
    title: 'Strayborn',
    icon: path.join(__dirname, 'app', 'icon.png'),
    autoHideMenuBar: true,
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      sandbox: true,
      backgroundThrottling: false,  // keep the song clock steady
      autoplayPolicy: 'no-user-gesture-required'
    }
  });
  win.once('ready-to-show', () => { win.maximize(); win.show(); });
  // Links to other sites (lyrics credits and so on) open in the normal browser
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https?:/.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('strayborn://')) { e.preventDefault(); if (/^https?:/.test(url)) shell.openExternal(url); } });
  win.webContents.on('before-input-event', (e, i) => {
    if (i.type !== 'keyDown') return;
    if (i.control && i.key.toLowerCase() === 'q') { app.quit(); e.preventDefault(); }
    else if (i.key === 'F11' || (i.alt && i.key === 'Enter')) { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); }
    else if (i.key === 'F12' && i.control && i.shift) win.webContents.toggleDevTools();
  });
  // If the page dies (out of memory, a driver crash), start it again. Saves are already on disk.
  // More than three times in five minutes means something is really wrong, so say so instead of looping.
  const falls = [];
  win.webContents.on('render-process-gone', (_e, d) => {
    if (d.reason === 'clean-exit' || !win || win.isDestroyed()) return;
    const t = Date.now();
    while (falls.length && t - falls[0] > 3e5) falls.shift();
    falls.push(t);
    if (falls.length <= 3) return win.loadURL('strayborn://game/index.html');
    dialog.showErrorBox('Strayborn', 'The game keeps stopping unexpectedly. Updating your graphics driver usually fixes this. Your save is safe.');
    app.quit();
  });
  win.on('closed', () => { win = null; });
  win.loadURL('strayborn://game/index.html');
}

ipcMain.on('quit', () => app.quit());

app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });

app.whenReady().then(() => {
  Menu.setApplicationMenu(null);
  const root = path.join(__dirname, 'app');
  protocol.handle('strayborn', req => {
    const p = decodeURIComponent(new URL(req.url).pathname).replace(/^\/+/, '') || 'index.html';
    const f = path.normalize(path.join(root, p));
    if (!f.startsWith(root)) return new Response('Not found', { status: 404 });
    return net.fetch(pathToFileURL(f).toString());
  });
  setup(session.defaultSession);
  createWindow();
});

app.on('window-all-closed', () => app.quit());
