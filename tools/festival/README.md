# Festival backdrop
`terrain.glsl` holds three ray-marched landscapes (1 canyon at dusk, 2 mountain lake under a full moon, 3 festival field above the city).
`python3 render.py SCENE W H out.jpg [AZ,EL0,EL1]` renders one as a panorama (angles in radians; default is the 130 degree view behind the stage).
In the game the sky pass (`PK` in gfx.js, venue kind 4) samples the panorama by view direction in place of the low-poly cliffs in `SETS[4]`.
Only samples so far: once a look is picked, render that scene all the way round (AZ = 6.2832, EL1 = 1.57) and wire it in.
