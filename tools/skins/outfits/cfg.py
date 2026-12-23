# per outfit: how the generated model is trimmed. Heights and depths are metres in the generated model's own frame before the depth shift (game axes, y up, +z front)
#  top: line of the collar's upper edge (depths, heights), everything above it is head    col: throat kept up to this height inside this radius
#  chin: depth and height where the jaw starts    cuff_y: height the sleeve ends at, moved up to the skin's own wrist    plane: cut the hand there, else by its dark glove
#  metal: boxes (y from, y to, |x| from, |x| to, least brightness)    furl: least brightness of throat fur    vee: where the throat fur starts
CFG={
'fs':dict(animal='fox',set='fox_santa',top=([-.20,-.11,-.04,0],[1.478,1.487,1.462,1.447]),col=(1.447,.088),chin=(.065,1.385),tuft='orange',fleece=1,metal=[(.55,.945,0,.27,.24)],gold=(.55,.975),cuff_y=.892,furl=.3),
'ws':dict(animal='wolf',set='wolf_santa',top=([-.19,-.146,-.064,-.01,.02],[1.617,1.626,1.62,1.592,1.567]),col=(1.560,.118),chin=(.085,1.50),tuft='dark',fleece=1,metal=[(.62,1.03,0,.27,.24)],gold=(.62,1.06),cuff_y=.962,furl=.09),
'fv':dict(animal='fox',set='fox_vest',top=([-.139,-.10,-.054,-.01,0],[1.483,1.48,1.458,1.44,1.44]),col=(1.445,.092),chin=(.075,1.385),tuft='orange',metal=[(.875,.965,0,.27,.33),(.705,.875,0,.27,.42),(1.36,1.55,.10,.30,.30),(.0,.26,0,.4,.36)],gold=(.88,.96),cuff_y=.915,plane=1,furl=.5,vee=1.352,crew=.085),
'wv':dict(animal='wolf',set='wolf_vest',top=([-.16,-.09,-.054,0,.02],[1.605,1.60,1.578,1.56,1.56]),col=(1.560,.118),chin=(.09,1.50),tuft='',metal=[(.72,1.06,0,.27,.36),(1.46,1.62,.10,.32,.30),(.0,.29,0,.4,.36),(1.42,1.48,0,.075,.45)],gold=(.97,1.07),cuff_y=.963,plane=1,furl=.35,vee=1.452,crew=.095),
'ft':dict(animal='fox',set='fox_trench',top=([-.13,-.072,-.018,0],[1.483,1.477,1.445,1.44]),col=(1.445,.092),chin=(.105,1.385),tuft='orange',metal=[(.90,.99,0,.075,.5),(1.24,1.31,0,.05,.5),(.88,1.0,.27,.5,.42),(.0,.27,0,.4,.42),(1.24,1.30,.12,.18,.5)],gold=(9,9),cuff_y=.862,plane=1,furl=.55,vee=1.345,crew=.09,coat=(.30,.93)),
'wt':dict(animal='wolf',set='wolf_trench',top=([-.105,-.036,.018,.072],[1.645,1.606,1.575,1.56]),col=(1.560,.122),chin=(.13,1.50),tuft='',metal=[(.98,1.07,0,.075,.5),(1.22,1.30,0,.05,.5),(.95,1.07,.27,.5,.42),(.0,.29,0,.4,.42),(1.38,1.44,.14,.2,.5)],gold=(9,9),cuff_y=.937,plane=1,furl=.45,vee=1.44,crew=.10,coat=(.31,1.0)),
}
