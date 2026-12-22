# Charts for the menu tracks

`src/charts/<Track_Name>.json` holds the playable chart for `src/music/<Track_Name>.mp3`
(same file name). The build turns each one into a song in the House band list; the audio is the
menu MP3 itself.

They were transcribed from the recordings, not written by hand:

1. Split the MP3 into drums, bass, other (guitars) and vocals with Spleeter 4-stems.
2. `extract.py <name>`: beat grid from the drum stem (steady tempo for Rush to Victory, beat by beat
   for Menu Screen Rock, which drifts between 117 and 119 BPM), with kick on 1 and 3 and snare on 2 and 4 to find the bar line.
3. Basic Pitch on the bass, other and vocal stems for pitches.
4. `transcribe.py <name>`: drums classified per 16th from three bands of the drum stem; rhythm guitar picked
   per bar from the guitar stem's attacks (steadied across the riff's repeats); bass from the pitch tracker's
   notes; lead guitar from melody notes well above the chord, or the chord's top note in riff sections.
   Both tracks are instrumentals, so pack.py leaves the vocal line empty (no lyrics, no mic).
5. `pack.py`: section names and the file the build reads.

The game's own `chart()` makes Easy to HERO (and six-fret) from these events, as it does for the house songs.

Scripts expect the stems in /tmp/ms/out/<name>/ and Basic Pitch CSVs in /tmp/ms/bpout/; edit the paths to taste.

Python 3.10 venv: `spleeter librosa basic-pitch matplotlib "setuptools<70"`.
