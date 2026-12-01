# Electronic music: EDM, techno, future bass, synthwave and chiptune

Read this when the request is a dance track (house, techno, trance, festival EDM), future bass, synthwave or retrowave, chiptune or NES-style game music, or any cue built from synthesizers and drum machines. These styles are made in the studio rather than played: the sound of each part, how the parts duck and echo around each other, and a loud, controlled master are as much a part of the piece as its notes. Pair this playbook with **`edm-drop-and-section-craft`** for Intro/Instrumental design, Build-up mechanics, subgenre Drop blueprints, and the `soundfont-music` Python toolkit's `engine.synth`, `engine.fx` (`Track.duck`, `filter_sweep`, `gate_pattern`, `delay_fx`, `saturate`, `mono_below`), and `engine.edm` (`snare_roll`, `build_riser`, `pre_drop_cut`, `drop_stack`); for hip-hop and lo-fi beats see [beats.md](beats.md).

Its sub-styles, house to IDM, each on the seven axes with its sources and what `review` asks there, are in [style-map-electronic.md](../style-maps/style-map-electronic.md).

Contents: [Brief](#brief) · [Form: breakdown, build-up, drop](#form-breakdown-build-up-drop) · [Drums](#drums) · [Production](#production) · [Techno](#techno) · [Future bass](#future-bass) · [Synthwave](#synthwave) · [Chiptune](#chiptune) · [Symptoms and causes](#symptoms-and-causes) · [Sources](#sources)

**Numbers here.** A number given with no source beside it is one of two things: a fact of the skill's own banks and tools, measured here or read from their files, or a setting that is this skill's starting value, to be judged by ear and with `analyze`. The sources named give the sound and the practice; a starting value is no norm of the style.

## Brief

Settle these from the request, deciding what it leaves open and saying so:

- **Style and tempo.** From the Wikipedia article on each style (read 7 November 2026), Ableton's Learning Music lesson on tempo and genre (read 9 November 2026) and the sources named; take the brief's tempo when it gives one. The maps say what each range rests on ([style-map-electronic.md](../style-maps/style-map-electronic.md)).

  | Style | Tempo (BPM) | Pulse | Traits |
  |---|---|---|---|
  | House | 120–130 | four on the floor, off-beat hi-hats | a clap or snare on 2 and 4, synthesizer riffs, deep basslines; gospel piano riffs in garage house |
  | Techno | 120–140 (Wikipedia's 120–150 cites no source) | common time, built for a continuous DJ set | repeated sequences more than harmonic motion; a loop that changes by process (Garcia 2005; Smith 2021) |
  | Dub techno | 110–125 | 4/4, deep repetitive basslines | sparse chords; delay and reverb on percussion and melody |
  | Trance | 120–150 | — | repeating melodic phrases; a mid-track breakdown without beats, then a build to a peak or drop |
  | Festival EDM (big room house) | 126–132 | a four-on-the-floor kick | long build-ups and an electro-style drop; simple melodies, often a supersaw |
  | Future bass | 130–175 | 4/4 | wobble by automation or LFO on filter cutoff or amplitude; risers; arpeggiated chords, vocal chops, vocoders |
  | Synthwave | 80–118 (upbeat tracks 128–140) | — | 1980s film and synth-pop sources; gated reverb snares, the LM-1 and TR-808, an arpeggiated bass (Merlini 2023) |
  | Chiptune | from the game | from the game | two pulses, a triangle bass, noise drums (NESdev) |

- **Use.** A club or DJ track opens and closes sparsely so a DJ can mix it (Wikipedia, Trance music); a game or video cue starts on the music and may loop ([game-music.md](game-music.md)).
- **Length.** Count bars against seconds: at 128 BPM a 4/4 bar lasts 1.875 s, so 64 bars take 2 minutes.
- **Loudness.** For a club master, `Song.render(..., loudness="club")` (~−9 LUFS); for streaming, `loudness="streaming"` (~−14 LUFS, the level Spotify plays tracks at, turning louder masters down; [pop-and-ballad.md](pop-and-ballad.md)).

## Form: breakdown, build-up, drop

Dance music is phrased in groups of two bars at several levels, and new sounds enter at the downbeats of those phrases (Smith 2021, citing Snoman 2019). The central device is the break routine, a breakdown, a build-up and a drop. Solberg and Dibben (2019) measured listeners' skin conductance across break routines: the drop drew the strongest response of the routine, and listeners described the experience as energising and bodily even when they listened without dancing, away from a club. Plan the drop as the track's high point.

Solberg (2014) analysed how producers build the tension a drop releases and named five techniques. Each maps to a tool here:

| Technique | How to write it in `soundfont-music` |
|---|---|
| Uplifters | `noise_riser` via `edm.build_riser(...)` (`svf_filter` BP sweep across the build) and `reverse_cymbal` ending right at the pre-drop breath before Beat 1 |
| The drum roll | `edm.snare_roll(...)` doubling rate (`1/4 -> 1/8 -> 1/16 -> 1/32`), velocity ramping upward with optional pitch-rise `bend` |
| Large frequency changes | `Track.filter_sweep(mode="hp", ...)` rising from ~80 Hz to 1–2 kHz over the build, or `mode="lp"` opening on the lead/pluck through an intro or breakdown |
| Removing and returning bass and kick | keep kick and `sub_bass` out during the breakdown and build, run `edm.pre_drop_cut(...)` for 1–2 beats of silence before Beat 1, and bring both back via `edm.drop_stack(...)` |
| A contrasting breakdown | chords on pads, a piano or the lead alone, no drums: the drop then arrives against something |

Big room house typically has two build-ups with breaks, two drops and one or two breakdowns (Wikipedia, Big room house). An example layout for a 3-minute track at 128 BPM (96 bars): intro 16, breakdown 16, build 8, drop 16, break 8, build 8, drop 16, outro 8. A cue for video or games can shorten it to one routine: intro 8, build 8, drop 16, outro 4.

The built-in PolyBLEP EDM synths, transition FX, electronic drums, and SoundFont pairing guidance are in [electronic-sounds.md](../../../mixing-timbre-mastering/references/electronic-sounds.md).

## Drums

Use either the user's `.sf2` Bank 128 electronic/808 kits (`drums_electronic` program 24, `drums_808` program 25 via `list_presets.py`) or the built-in synthesized voices (`kick_909`, `kick_808`, `snare_edm`, `clap_edm`, `hat_edm`). House and techno were made on two Roland drum machines, the TR-808 and the TR-909 (Wikipedia, House music; Techno), synthwave revives the LM-1 and the TR-808 (Merlini 2023), and trap is built on the 808 ([beats.md](beats.md)).

- **Four on the floor**: kick (36) on every beat, off-beat hi-hats, a clap (39) or snare (38) on 2 and 4 (Wikipedia, House music; the "poumtchak", Zeiner-Henriksen 2010). The open hat (46) is cut by the next closed hat (42) via SF2 `exclusiveClass` choke.
- **Half time**: the backbeat at half the felt tempo, so the snare or clap falls on beat 3 of each bar (Open Music Theory, Drumbeats); trap's hats and rolls are in [beats.md](beats.md).
- **Synthwave**: snare on 2 and 4 with generous hall/plate `reverb` (`0.35–0.5`, `song.room ~1.6`) and tight `release=0.25–0.4` to evoke the 1980s gated snare character (Merlini 2023); toms (41–50) for fills.
- Velocities vary with intent, and ghost notes are quiet hits between the main ones (Dow 2010).

## Production

The production tools work directly on any `Track` via `engine/fx.py` (preserved across both full mixes and centered `multi_track/` stems); `analyze_audio.py` and `analysis.analyze_sections()` measure what they did.

- **Pumping.** `Track.duck(by="drums", depth_db=8..12, release_ms=30000/bpm)` on pads, `supersaw` chords, and `sub_bass` clears room for each kick and gives the style its breathing (at 128 BPM an eighth note lasts 234 ms). Producers treat this as part of the groove, not only of the mix: how deep and how slow the ducking is changes where listeners feel the beat (Brøvig-Hanssen, Sandvik and Aareskjold-Drecker 2020), so set it with the drums playing.
- **Delay.** `Track.delay_fx(beats=0.75, feedback=0.35, mix=0.25, ping_pong=True, hp_hz=350.0)` gives dotted-eighth stereo bounces on plucks and leads while high-passing echoes out of the bass (White 2009 rolls a delay off below about 200 Hz).
- **Sweeps.** `Track.filter_sweep(mode="hp"|"lp"|"bp", start_beat=..., end_beat=..., start_hz=..., end_hz=..., resonance=0.3..0.5)` drives VA filter sweeps on builds and intros.
- **Saturation.** `Track.saturate(drive=0.2..0.4)` adds harmonics above a bass's fundamental; a partial an octave up gives a bass more presence where the ear is more sensitive (Flint 2007).
- **Gate.** `Track.gate_pattern("x.x.xx.x", step=0.25, depth=0.9)` chops a pad into a tempo-synced trance gate.
- **Low end.** `Track.mono_below(120.0)` keeps the bass and kick centered below 100–150 Hz: the position of frequencies below about 100 Hz cannot be heard, and a centred mono bass is more focused (Flint 2007).
- **Loudness.** `Song.render(..., loudness="club")` rounds peaks in a soft clipper before a lookahead limiter (~−9 LUFS, `ceiling_db=-1.0`), while `loudness="streaming"` targets ~−14 LUFS. Verify Build-to-Drop contrast via `analysis.analyze_sections()`.

## Techno

Techno came out of Detroit in the middle of the 1980s, from synth-pop, electro, funk and house. Its tools are drum machines (the TR-808 and the TR-909 above all), sequencers and synthesizers, and it favours repeated sequences over the harmonic motion of other styles (Wikipedia, Techno). What changes is mostly the sound of the loop, not its notes.

- **The pulse.**
  - The kick on every beat and an open hat on every off-beat eighth: the "poumtchak" pattern, a continuous alternation of bass drum and hi-hat. Zeiner-Henriksen (2010) linked it to the vertical movements of club dancing: head nodding, bouncing, foot tapping.
  - Closed hats or a shaker in sixteenths over it.
  - A clap or snare on 2 and 4 if the track wants it, as in house (Wikipedia, House music).
- **Repetition with process.** A loop of one to four bars runs for minutes while its sound moves.
  - Garcia (2005) reads the pleasure of repetitive dance music as "process pleasure": pleasure in the unfolding of its processes.
  - Smith (2021), analysing 2010s trance and house, shows how continuous processes, filter sweeps, crescendos and pitch slides, work as ornament, as orientation (they tell dancers where a section is going) and, in breakdowns, as disorientation.
  - In `soundfont-music`:
    - `Track.filter_sweep(...)` on the loop across a phrase or two;
    - a growing delay: double the line on a second track with `Track.delay_fx(beats=0.75, feedback=0.5, mix=0.35, ping_pong=True)` and fade it in via `Track.automate_gain(...)`;
    - `Track.automate_gain(...)` across phrase ramps;
    - a new percussion layer at a phrase downbeat (Smith 2021).
- **The rumble.** A low, swelling tail under the kick, made in the studio by sending the kick to a long reverb, low-passing it at 250–300 Hz, distorting it and ducking it by the kick so it swells between hits (Attack Magazine; MusicRadar). In `soundfont-music`:
  - duplicate the kick notes onto a rumble layer (`kick_808` or `.sf2` kick with `reverb=0.8`, `song.room >= 1.8`);
  - `Track.filter("lp", cutoff_hz=250.0)` and `Track.saturate(0.35)`;
  - `Track.duck(by="drums", depth_db=10.0)` so it pumps cleanly between the main kicks.
- **The acid line.** Acid house's squelch comes from the TB-303 with its filter resonance raised and its cutoff lowered, and from the accents, slides and octave jumps written into its pattern (Wikipedia, Acid house; Roland 2019).
  - Use the built-in `acid_bass` (PolyBLEP sawtooth through resonant LP envelope where higher velocity opens the filter) or a verified `.sf2` synth-bass preset.
  - Write sixteenths with rests, octave jumps, accents (`@120`), and slides (`C3>C4`), and turn the cutoff over a section with `Track.filter_sweep(...)`.
- **Chords and stabs.**
  - Dub techno sets sparse chords in heavy delay and reverb: a chord on an off-beat with `Track.delay_fx(beats=0.75, feedback=0.5, ping_pong=True, hp_hz=350.0)`.
  - Pads under breakdowns: `.sf2` warm pad (`list_presets.py`) or `supersaw` filtered gently via `Track.filter("lp", 1800.0)`.
- **Polymeter.** A sequence of three or five sixteenths looped against the 4/4 bar shifts its accents bar by bar and returns after three or five bars.
- **Arrangement.**
  - Sparse openings and closings for DJ mixing (Use, above).
  - Parts enter and leave at phrase downbeats (Smith 2021).
- **The mix.**
  - Keep kick, `sub_bass`, and rumble centered via `Track.mono_below(120.0)`.
  - Duck bass and pads by the kick via `Track.duck(...)`.
  - Use `Song.render(..., loudness="club")` for club masters or `loudness="streaming"` for −14 LUFS (Brief, above).

## Future bass

Future bass draws on dubstep and on EDM trap, with warmer rhythms, in 4/4 at 130–175 BPM (145–160 BPM typical). Its sounds wobble under automation or an LFO on a filter's cutoff or the amplitude, and it uses risers, arpeggiated chords, vocal chops and vocoders (Wikipedia, Future bass). In `soundfont-music`: use `future_bass_chord` (or layered `supersaw`), high-passed above `200 Hz` and ducked hard by kick and snare (`Track.duck(...)`), paired with mono `sub_bass`/`bass_808` and `noise_riser` + `edm.snare_roll(...)` builds.

## Synthwave

Synthwave revives the sound of 1980s film scores and pop (Merlini 2023):

- 80–118 BPM, upbeat tracks 128–140 (Wikipedia, Synthwave);
- driving 8th/16th octave bass on `reese_bass` / `edm_pluck` (low-passed) or verified `.sf2` synthbass;
- string-machine pads (`.sf2` `synthstrings` / `warmpad`), arpeggios on `edm_pluck` with `Track.delay_fx(...)`, and `supersaw_lead` with `vibrato` and glide (`B4>E5`);
- four-chord loops such as i–VI–III–VII, the singer/songwriter schema read in its relative minor (Open Music Theory, Four-Chord Schemas).

## Chiptune

The NES's sound chip has five monophonic channels: two pulse waves, a triangle, a noise channel and a sample channel (Collins 2007; Cook 2023), mapped directly to the toolkit's built-in chip voices:

- **Pulses** (`nes_pulse12`, `nes_pulse25`, `nes_pulse50`, `nes_pulse6`) carry melody and harmony (12.5%, 25%, 50%, 6.25% duty cycles).
- **The triangle** (`nes_triangle`, 16-step staircase) plays the bass with steady velocities.
- **Noise** (`nes_noise`) plays crisp chip drums.
- **Chords** come from rapid arpeggiation (`Track.arpeggio(..., step=0.0625..0.125)`).
- **Echo and depth**: copy the line onto the second pulse an eighth or sixteenth late and softer (Cook 2023, after Hopkins 2015).

Keep to one note at a time per part and four or five parts, dry (`reverb=0.0..0.05`, `room=0.2`).

## Symptoms and causes

Sources for the table: Solberg (2014) for the drop, Flint (2007) and Senior (2010) for the low end, Brøvig-Hanssen et al. (2020) for pumping, Senior (2018) and `edm-drop-and-section-craft` for drop contrast; parameter values are starting points.

| Symptom | Likely causes | What to check or change |
|---|---|---|
| The drop does not hit | the build kept the kick and bass, or had no pre-drop breath / register lift | strip kick and sub in the build, run `edm.pre_drop_cut(...)` (`1–2` beats), sweep HPF upward (`Track.filter_sweep`), enter via `edm.drop_stack(...)` |
| Muddy low end | bass and wide chords overlap below 150–200 Hz, pads are not ducked, wide low frequencies | `Track.duck(...)` on chords/sub, `Track.filter("hp", 200)` on chords, `Track.mono_below(120)` on bass |
| No pumping | ducking too shallow or too slow/fast | `depth_db=8..12`, `release_ms=30000/bpm` (near an eighth note) |
| The lead disappears in the drop | supersaw chords in the same octave as the lead, too much reverb | shift chords below lead (`C4–C5` vs lead `>= C5`), trim lead `reverb`, check `lead_minus_accompaniment_db` via `analyze_audio.py` |
| Harsh highs | bright lead with high resonance, open hats too loud, excessive saturation | lower `Track.filter("lp", ...)` or `resonance`, pull back hat volume / `saturate` drive |
| Chiptune sounds like a synth demo | block chords, heavy reverb, too many parts | use `nes_pulse12/25/50` + `nes_triangle` + `nes_noise`, `Track.arpeggio`, dry `reverb=0.0` |

## Sources

- Solberg, R. T. (2014). ["Waiting for the Bass to Drop": Correlations between Intense Emotional Experiences and Production Techniques in Build-up and Drop Sections of Electronic Dance Music](https://dj.dancecult.net/index.php/dancecult/article/view/451). *Dancecult* 6(1).
- Solberg, R. T. and Dibben, N. (2019). [Peak Experiences with Electronic Dance Music: Subjective Experiences, Physiological Responses, and Musical Characteristics of the Break Routine](https://doi.org/10.1525/mp.2019.36.4.371). *Music Perception* 36(4), 371–389.
- Dow, R. (2010). [Programming Realistic Drum Parts](https://www.soundonsound.com/techniques/programming-realistic-drum-parts). *Sound On Sound*, September 2010.
- Flint, T. (2005). [Q. Should I always pan my vocals to the centre of the mix?](https://www.soundonsound.com/sound-advice/q-should-always-pan-my-vocals-centre-mix) *Sound On Sound*, February 2005.
- Flint, T. (2007). [Q. How can I get more effective synth bass in my mixes?](https://www.soundonsound.com/sound-advice/q-how-can-get-more-effective-synth-bass-my-mixes) *Sound On Sound*, January 2007.
- Gotham, M. et al. *Open Music Theory*, version 2: Hughes, B. and Lavengood, M., [Four-Chord Schemas](https://viva.pressbooks.pub/openmusictheory/chapter/4-chord-schemas/); Hanenberg, S., [Drumbeats](https://viva.pressbooks.pub/openmusictheory/chapter/drumbeats/).
- Senior, M. (2010). [Creating & Using Synth Pad Sounds](https://www.soundonsound.com/techniques/creating-using-synth-pad-sounds). *Sound On Sound*, May 2010.
- Senior, M. (2018). [Q. How can I locate the masking problems in my mix?](https://www.soundonsound.com/sound-advice/q-how-can-locate-masking-problems-my-mix) *Sound On Sound*, March 2018.
- White, P. (2009). [Creating A Sense Of Depth In Your Mix](https://www.soundonsound.com/techniques/creating-sense-depth-your-mix). *Sound On Sound*, February 2009.
- Ableton. *Learning Music*, [Tempo and genre](https://learningmusic.ableton.com/make-beats/tempo-and-genre.html), read 9 November 2026: typical tempo ranges, techno and trance 120–140 among them.
- Wikipedia, read 7 November 2026, for each style's tempo and traits and the sources they cite: [House music](https://en.wikipedia.org/wiki/House_music), [Trance music](https://en.wikipedia.org/wiki/Trance_music), [Big room house](https://en.wikipedia.org/wiki/Big_room_house), [Dub techno](https://en.wikipedia.org/wiki/Dub_techno), [Future bass](https://en.wikipedia.org/wiki/Future_bass), [Synthwave](https://en.wikipedia.org/wiki/Synthwave).
- White, P. (2003). [Maximising The Loudness Of Your Masters](https://www.soundonsound.com/techniques/maximising-loudness-your-masters). *Sound On Sound*, March 2003; with White, P., Inglis, S. et al. (2003), [Using Your DAW's Compressors & Limiters](https://www.soundonsound.com/techniques/using-your-daws-compressors-limiters).
- Brøvig-Hanssen, R., Sandvik, B. and Aareskjold-Drecker, J. M. (2020). [Dynamic Range Processing and Its Influence on Perceived Timing in Electronic Dance Music](https://doi.org/10.30535/mto.26.2.3). *Music Theory Online* 26(2).
- Danielsen, A., Johansson, M., Brøvig, R., Sandvik, B. and Bøhler, K. K. (2023). [Shaping rhythm: timing and sound in five groove-based genres](https://doi.org/10.1017/S0261143023000041). *Popular Music* 42(1). Producers' and musicians' own accounts of timing and sound in EDM, hip-hop, jazz and other styles.
- Zeiner-Henriksen, H. T. (2010). [The "PoumTchak" Pattern: Correspondences Between Rhythm, Sound, and Movement in Electronic Dance Music](https://www.duo.uio.no/handle/10852/56756). PhD thesis, University of Oslo.
- Garcia, L.-M. (2005). [On and On: Repetition as Process and Pleasure in Electronic Dance Music](https://mtosmt.org/issues/mto.05.11.4/mto.05.11.4.garcia.php). *Music Theory Online* 11(4).
- Smith, J. W. (2021). [The Functions of Continuous Processes in Contemporary Electronic Dance Music](https://mtosmt.org/ojs/index.php/mto/article/view/466). *Music Theory Online* 27(2).
- [Techno](https://en.wikipedia.org/wiki/Techno). Wikipedia, read 6 November 2026: origins, drum machines, repeated sequences.
- Attack Magazine, [Adding reverb to a techno kick](https://www.attackmagazine.com/technique/tutorials/adding-reverb-techno-kick/) and [Dark techno rumble](https://www.attackmagazine.com/technique/beat-dissected/dark-techno-rumble/); MusicRadar, [How to create rumbling techno kick drums with reverb](https://musicradar.com/how-to/how-to-create-rumbling-techno-kick-drums-with-reverb). Practitioners' accounts of the rumble.
- Merlini, M. (2023). [More 1980s than the 1980s: Hauntological and Hyperreal Meanings of Synthwave Soundtracks](https://riviste.unimi.it/index.php/sss/article/view/14136). *Sound Stage Screen*.
- Collins, K. (2007). In the Loop: Creativity and Constraint in 8-bit Video Game Audio. *Twentieth-Century Music* 4(2), 209–227.
- Cook, K. M. (2023). [8-Bit Affordances: Jun Chikuma's Soundtrack to Faxanadu](https://mtosmt.org/issues/mto.23.29.3/mto.23.29.3.cook.php). *Music Theory Online* 29(3).
- [NESdev wiki: APU](https://www.nesdev.org/wiki/APU), on the pulse duty cycles, the triangle's 32-step sequence and the noise channel.
- [Acid house](https://en.wikipedia.org/wiki/Acid_house). Wikipedia, read 9 November 2026: the TB-303's squelch from raised resonance and lowered cutoff, with accent, slide and octave programmed per step.
- Roland Corporation (2019). [Software Bass Line TB-303 Owner's Manual](https://rolandcloud.com/getmedia/b3e2da28-1951-467e-bd79-7aae34481570/TB-303-Manual-E.pdf?ext=.pdf): cutoff, resonance, envelope modulation and decay, and accent and slide set per step.
- Hopkins, C. J. (2015). *Chiptune Music: An Exploration of Compositional Techniques in Sunsoft Games for the Nintendo Entertainment System and Famicom from 1988–1992*. PhD dissertation, Five Towns College.
