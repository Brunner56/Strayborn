/* ---------- where the festival is tonight: three rendered landscapes (backdrops/*.jpg, made by tools/festival) take turns ----------
   A career night keeps its place for the whole gig, a restart keeps it too, and every other festival show moves on to the next one.
   The picture is a panorama all the way round; gfx2.js puts it on the sky by view direction, so it holds up from every camera. */
const FEST={places:['a canyon at dusk','a mountain lake under a full moon','a hillside above the city'],
 // how each place colours the stage's fill light: warm dust, cold moonlight, city glow
 light:[{am:'#7a5f96',gd:'#4a2622',key:'#ffcfa6'},{am:'#4f6cb0',gd:'#1a2636',key:'#dfe8ff'},{am:'#5d66b0',gd:'#33203a',key:'#ffd2b0'}],
 get now(){return(S.fest||0)%FEST.places.length},of:c=>(c.gigs||0)%FEST.places.length,
 pick(o){if(o.back==null)o.back=(FEST.now+1)%FEST.places.length;if(S.fest!==o.back){S.fest=o.back;save()}return o.back}};
