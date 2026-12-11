# Desert wolf film: source

The source for `../wolf-desert.mp4`, made with the stickman skill (github.com/krishnagoswami52/stickman-skill).

- `film.js`: the story, shots, cameras and timing
- `sets/desert.js`: the desert set, the wolf and the cubs
- `audio_mix.py`: the sound mix (wind, footsteps, howl, paws)
- the other `.js` files: the skill's engine, unchanged

To rebuild, with the skill installed at `~/.claude/skills/stickman`:

```
python3 ~/.claude/skills/stickman/scripts/build.py stickman-out/film --out wolf-desert.mp4
```
