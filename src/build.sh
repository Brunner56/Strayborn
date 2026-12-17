#!/bin/bash
# Builds index.html (the game) and test.html (same game with a window.T hook for the tests)
cd "$(dirname "$0")"
python3 build.py && node --check t.js && python3 - <<'P'
s=open('index.html',encoding='utf8').read()
i=s.rindex("show('home');")
open('test.html','w',encoding='utf8').write(s[:i]+"window.T={get G(){return G},get S(){return S},get ctls(){return ctls},ev:x=>eval(x)};"+s[i:])
P
