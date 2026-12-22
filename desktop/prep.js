// Builds the game from ../src and copies it into app/ (works on Windows and Linux)
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
execFileSync('bash', [path.join(__dirname, '..', 'src', 'build.sh')], { stdio: 'inherit', env: { ...process.env, MUSIC_FILES: '1' } });
fs.mkdirSync(path.join(__dirname, 'app'), { recursive: true });
fs.copyFileSync(path.join(__dirname, '..', 'src', 'index.html'), path.join(__dirname, 'app', 'index.html'));
// Model characters (fox GLBs) load by relative fetch from models/<set>/<piece>.glb,
// which strayborn://game/ serves from app/models.
const src = path.join(__dirname, '..', 'src', 'models'), dst = path.join(__dirname, 'app', 'models');
fs.rmSync(dst, { recursive: true, force: true });
if (fs.existsSync(src)) fs.cpSync(src, dst, { recursive: true, filter: f => fs.statSync(f).isDirectory() || f.endsWith('.glb') });
// The menu music ships as plain MP3 files too, instead of being packed inside index.html
const mus = path.join(__dirname, '..', 'src', 'music'), mdst = path.join(__dirname, 'app', 'music');
fs.rmSync(mdst, { recursive: true, force: true });
if (fs.existsSync(mus)) fs.cpSync(mus, mdst, { recursive: true, filter: f => fs.statSync(f).isDirectory() || f.toLowerCase().endsWith('.mp3') });
// and so do the festival backdrops
const bd = path.join(__dirname, '..', 'src', 'backdrops'), bdst = path.join(__dirname, 'app', 'backdrops');
fs.rmSync(bdst, { recursive: true, force: true });
if (fs.existsSync(bd)) fs.cpSync(bd, bdst, { recursive: true });
console.log('Game, models, backdrops and music copied to desktop/app/');
