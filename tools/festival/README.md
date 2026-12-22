# Festival backdrops
`terrain.glsl` holds three ray-marched landscapes (1 canyon at dusk, 2 mountain lake under a full moon, 3 festival field above the city).

The game's pictures in `src/backdrops/` were made with

    python3 render.py SCENE 8192 1776 out.png 6.2831853,-.36,1.0

(all the way round, from 21 degrees below the horizon to 57 above; about 10 minutes each without a graphics card), then saved as JPEG at quality 88.
`E0`, `E1` in `land()` (src/gfx.js) must match the last two numbers. `src/fest.js` picks which one a show gets and tints the stage light to suit.
For a quick look use a small size and a narrower view, such as `1400 500 out.jpg 1.6,-.36,.2`.
