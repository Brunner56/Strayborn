# Cat skin (`cat_punk`, "Spike Alley")

The female black and white cat takes the hellhound's place. Same `/tmp/w` working folder as the others; scripts missing here are used unchanged from
`../wolf`, `../bear`, `../rabbit` and `../panther`.

Order: the wolf's start (`whi0.py`, `hiscene.py`), `ccut.py`, `cdup.py`, `cpit3.py` (arms cut free of the vest and lined), `crig.py`, `cbase.py` and `cclaw.py`
(chains, clean claws), `wlow.py`, `cchart.py`, the bakes, `ckind.py` (materials), `casm.py` (weights), then once each and in this order `ccrown.py`, `cround.py`, `cpaw.py`,
`cquiff.py` (shape of the head under the hair, and the toes), `cfin.py` (colours; `cpatch.py` sews the patches), `carm.py`, `cexport.py`, `hf1.py`, `hf2.py`,
`hf3.py 11000` (long hair) and `hput.py`. `go2.sh 1` does everything from the colours on; `remeas.sh` also measures the body again for the gear.
Run `remeas.sh` after any change of shape, or the hats and gloves no longer fit.

New here, and worth reusing:
- **`_KIND` 12 and 13**: bleached denim that takes the jacket colours, and the same in shade (`denim:1` in `GROOMS`).
- **`lip`, `brow`, `slit`** in `GROOMS`: a mouth line drawn as dark hairs, thin white eyebrows that keep their colour under every fur dye, and narrow cat pupils.
- **A dyed lock**: a strand whose light byte is negative takes the second pair of colours in `hc`. The strand's random number must stay even, or it stands up like the
  rabbit's mohawk.
- **Hair under hats**: the generator's sculpted tufts stand through hat bands. The strands do not need them, so `ccrown.py`, `cround.py` and `cquiff.py` sink them.
- **`NECKFILL`** in `headfit.py`: long hair hid the neck, so chains and collars floated beside the cheeks. It leaves the head out and puts a plain neck in for measuring.
- **Paws**: the generator made one slab of the back of the hand. `cpaw.py` presses grooves between the toes and `cfin.py` darkens them; `FING` gives the lines for the gloves.
- **Patches** (`cpatch.py`): claw slashes, a fishbone, 9 LIVES, a cat skull and stripes, all drawn by hand over the generator's smudges.
