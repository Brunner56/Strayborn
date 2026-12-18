// Builds the game from ../src and copies it into app/ (works on Windows and Linux)
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
execFileSync('bash', [path.join(__dirname, '..', 'src', 'build.sh')], { stdio: 'inherit' });
fs.mkdirSync(path.join(__dirname, 'app'), { recursive: true });
fs.copyFileSync(path.join(__dirname, '..', 'src', 'index.html'), path.join(__dirname, 'app', 'index.html'));
console.log('Game copied to desktop/app/index.html');
