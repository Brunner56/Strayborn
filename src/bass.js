// the house band's bass lines, four bars to a cycle, one letter a 16th. o root, 3 third, 4 fourth, 5 fifth, 6 sixth or flat seventh
// (whichever suits the chord), 8 octave, a: a step into the next bar's chord. The root holds the start of every bar, so the song stays put.
// A section played again can have its own line: 'Chorus 2'
Object.assign(B,{
s1:{Intro:['o-------o---5-8-','o-------o---5-a-','o-------o---3-5-','o-------8-6-5-a-'], // garage: chugs with the guitar, walks in the solo
 Verse:['o--oo-o-o--oo-5-','o--oo-o-o-3-4-a-','o--oo-o-o--oo-5-','o--oo-o-8-6-5-3-'],Chorus:['o-o-8-o-o-o-5-a-','o-o-8-o-o-3-4-a-','o-o-8-o-o-o-5-a-','o-o-8-8-6-5-3-a-'],
 Solo:['o-3-5-6-8-6-5-3-','o-3-5-6-8-6-5-a-'],'Chorus 2':['o-8-o-8-o-8-5-a-','o-8-o-8-3-4-5-a-','o-8-o-8-o-8-5-a-','o-8-8-6-5-4-3-a-']},
s2:{Intro:['o---o---5---6---','o---o---5-4-3-a-'], // power pop: bouncy, singing under the chorus pushes
 Verse:['o-o-o-5-o-o-6-5-','o-o-o-5-o-5-6-a-','o-o-o-3-o-o-6-5-','o-o-8-6-5-4-3-a-'],Chorus:['o--o--8-o-5-6-8-','o--o--8-o-5-4-a-','o--o--8-o-3-5-6-','o--o--8-6-5-3-a-'],
 'Verse 2':['o--o--o-5-6-8-5-','o--o--o-5-6-5-a-','o--o--o-3-5-6-5-','o--o--8-6-5-4-a-'],Solo:['o-3-5-6-8-6-5-3-','o-o-5-o-6-o-5-a-'],'Chorus 2':['o--o--8-o-8-6-8-','o--o--8-8-5-4-a-','o--o--8-o-8-6-5-','o-8-6-8-5-4-3-a-']},
s3:{Intro:['o---3-4-5-----3-','o---3-4-5---a---'], // slow blues: a lazy walk with room in it
 Verse:['o---3---5-6-5-3-','o---3-4-5---8-5-','o---3---5-6-8-6-','o--o3-4-5-3-a---'],Turn:['o---8-6-5---3-a-','o---3-4-5---6-a-','o---8-6-5-3-4-a-','o--oo-3-4-5-8---'],
 Solo:['o-o-3-3-5-5-6-5-','o-o-3-4-5-6-8-a-','o-o-3-3-5-5-6-5-','8-6-5-4-3-4-5-a-'],Out:['o---8-6-5---3-a-','o---3-4-5---6-a-','o--o3-4-5---3---','o---3-4-5---8---']},
s4:{Intro:['o-8-o-8-o-8-5-8-','o-8-o-8-o-8-5-a-'], // dance punk: disco octaves that keep slipping sideways, and the break is the bass's own
 Verse:['o-8-o-8-o-8-5-8-','o-8-o-8-6-8-5-a-','o-8-o-8-o-8-5-8-','o-8-o-8-3-4-5-a-'],Chorus:['o-8-o-8-5-8-6-8-','o-8-o-8-5-8-6-a-','o-8-o-8-5-8-6-8-','o-8-o-8-6-5-3-a-'],
 Break:['o--o--8-6-5-3---','o--o--8-6-8-5-3-','o--o--8-6-5-3---','o--o3-4-5-6-8-6-'],Solo:['o-8-5-8-o-8-6-5-','o-8-5-8-3-4-5-a-'],'Chorus 2':['o-8-o-8-5-8-6-8-','o-8-o-8-5-6-8-a-','o-8-o-8-5-8-6-8-','o-8-8-6-6-5-3-a-']},
s5:{Intro:['o-----------3-5-','o-----------3-a-'], // doom: heavy and slow, dropping in between the guitar's chords
 Verse:['o--oo-ooo-----3-','o--oo-ooo---3-a-','o--oo-ooo-----5-','o--oo-oo8-6-5-a-'],Chorus:['o-------5---8---','o-------5-4-3-a-','o-------5---8-6-','o---5---8-6-5-a-'],
 Riff:['o-ooo-ooo-oo3-5-','o-ooo-ooo-oo3-a-','o-ooo-ooo-oo3-5-','o-ooo-oo8-6-5-3-'],Solo:['o-o-5-o-6-5-3-a-','o-o-5-o-8-6-5-a-']},
s6:{Intro:['o-o-o-o-5-5-6-5-','o-o-o-o-5-5-3-a-'], // street punk: flat out, running up to every change
 Verse:['o-o-o-o-5-5-6-5-','o-o-o-o-o-3-4-a-','o-o-o-o-5-5-6-5-','o-o-8-8-6-5-3-a-'],Chorus:['o-o-8-8-6-6-5-a-','o-o-8-8-5-4-3-a-'],
 Solo:['o-3-5-6-8-6-5-3-','o-3-5-6-8-6-5-a-'],'Chorus 2':['o-8-o-8-6-6-5-a-','o-8-o-8-5-4-3-a-','o-8-o-8-6-8-5-a-','o-8-8-6-6-5-3-a-']},
s7:{Intro:['o-------5---8---','o-------5-6-8---','o-------5---8---','o-------5-4-3-a-'], // ballad: a second melody under the voice
 Verse:['o---5---8---5---','o---3---5---8-a-','o---5---8---6-5-','o---5---4-3-a---'],Chorus:['o-o-5-o-8-o-5-a-','o-o-5-o-3-4-5-a-','o-o-5-o-8-o-5-3-','o-o-5-8-6-5-3-a-'],
 Solo:['o---5-8-3---5-a-','o---5-8-6---5-a-'],'Chorus 2':['o-8-o-8-5-8-6-a-','o-8-o-8-3-4-5-a-','o-8-o-8-5-8-6-5-','o-8-8-6-5-4-3-a-']},
s8:{Intro:['o-ooo-ooo-ooo-5-','o-ooo-ooo-oo5-a-'], // speed metal: gallops with the guitar, then breaks upward
 Verse:['o-ooo-ooo-oo8-5-','o-ooo-ooo-oo5-a-','o-ooo-ooo-oo8-6-','o-ooo-8-6-5-3-a-'],Chorus:['o-ooo-8-o-6-5-a-','o-ooo-8-o-5-4-a-','o-ooo-8-o-6-8-5-','o-ooo-8-8-6-5-3-'],
 Solo:['o-o-8-o-6-o-5-a-','o-o-8-o-3-4-5-a-'],Riff:['o-ooo-ooo-oo8-5-','o-ooo-ooo-oo5-a-','o-ooo-ooo-oo8-6-','o-ooo-8-6-5-3-a-'],'Chorus 2':['o-8-o-8-6-8-5-a-','o-8-o-8-5-4-3-a-','o-8-o-8-6-8-5-6-','o-8-8-6-5-4-3-a-']}});
