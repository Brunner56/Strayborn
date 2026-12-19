/* ---------- touch play: phones and tablets only, so new work can be previewed away from the PC.
   Nothing here runs on a PC with a mouse, and nothing changes how the game looks or renders. ---------- */
const TOUCH=matchMedia('(pointer:coarse)').matches&&navigator.maxTouchPoints>0;
if(TOUCH){document.documentElement.classList.add('touch');
 try{if(navigator.audioSession)navigator.audioSession.type='playback'}catch(e){} // play through the iPhone silent switch
 // iOS only lets sound start inside a finished tap, so open the audio and the menu music on the first one
 const unlock=()=>{removeEventListener('touchend',unlock,true);if(!G)try{audio()}catch(e){}MENU.prime?.()};addEventListener('touchend',unlock,true);
 // a long press on the stage shouldn't pop up the copy menu, and a double tap shouldn't zoom
 const st=document.createElement('style');st.textContent='html.touch #play{touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}html.touch{-webkit-tap-highlight-color:transparent}html.touch button{touch-action:manipulation}@media(hover:none){button:not(:disabled):hover{transform:none}}';document.head.append(st);
 $('play').addEventListener('contextmenu',e=>e.preventDefault())}
