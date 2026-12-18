// Builds the game from ../src and copies it into app/ (works on Windows and Linux)
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
execFileSync('bash', [path.join(__dirname, '..', 'src', 'build.sh')], { stdio: 'inherit' });
fs.mkdirSync(path.join(__dirname, 'app'), { recursive: true });
fs.copyFileSync(path.join(__dirname, '..', 'src', 'index.html'), path.join(__dirname, 'app', 'index.html'));
// Model characters (fox GLBs) load by relative fetch from models/<set>/<piece>.glb,
// which strayborn://game/ serves from app/models.
const src = path.join(__dirname, '..', 'src', 'models'), dst = path.join(__dirname, 'app', 'models');
fs.rmSync(dst, { recursive: true, force: true });
if (fs.existsSync(src)) fs.cpSync(src, dst, { recursive: true, filter: f => fs.statSync(f).isDirectory() || f.endsWith('.glb') });
console.log('Game and models copied to desktop/app/');
