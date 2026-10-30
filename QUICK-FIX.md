# Sound too quiet? Quick fix

Omarchy updates can reset the audio config so the speakers use software volume only, which makes them very quiet. Re-apply the fix:

**Easiest:** open the app launcher (`Super + Space`), type **Fix Z13 Sound**, press Enter.

**Or in a terminal** (no sudo):

```sh
~/Projects/asus-flow-z13-sound-fix/reproduce.py --apply
```

(The launcher runs `fix-sound.sh` in this folder, which does the same and waits for Enter. Launcher file: `~/.local/share/applications/fix-z13-sound.desktop`.)

Audio cuts out for a second, then volume is set to 40%. Raise it from there.

## Check whether the fix is active

```sh
pactl -f json list sinks | grep -o '"api.alsa.soft-mixer": *"[a-z]*"'
```

- `"false"` on the internal speakers → fix is active.
- `"true"` → fix is missing; run it again.

The fix lives in `~/.config/wireplumber/wireplumber.conf.d/zz-z13-hardware-mixer.conf`. Each run backs up the previous settings in `~/.local/state/asus-flow-z13-sound-fix/`. See `README.md` for details and how to undo.
