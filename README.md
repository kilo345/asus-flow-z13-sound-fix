# ASUS ROG Flow Z13 sound fix

Reproduce the settings that fixed quiet speakers and distortion on a **2025 ASUS ROG Flow Z13 GZ302EA, Ryzen AI Max+ 395**, running Omarchy. I confirmed good sound on September 23, 2026.

## Why

After installing Linux, the speakers on my Flow Z13 were very quiet, and turning them up made them distort. Other people with this laptop pointed at missing firmware and kernel patches, but my firmware was already loading fine. I used an AI coding assistant to track it down to audio settings instead, tested each change by listening, and had it write a script so I could re-apply the fix safely after updates, with a backup and a way to undo it.

## What worked

1. Restore hardware volume control for the internal codec. A previous `api.alsa.soft-mixer = true` override left hardware volume low while the desktop adjusted software volume.
2. Disable the custom PipeWire EQ, which boosted bass and treble with a 0 dB preamp.
3. Reset saved boosts for Chromium, Vivaldi, YouTube Music and VLC to 100%.
4. Start at 40%, then raise the normal speaker volume as needed.

These changes were applied together. Listening confirmed improvement; individual causes were not isolated. This is a recipe for this machine's settings, not a universal driver fix.

## Reproduce

In a normal desktop terminal, without sudo:

```sh
./reproduce.py           # preview only
./reproduce.py --apply   # back up and apply
wpctl status
```

Requires Python 3, PipeWire, WirePlumber, `pactl` and systemd user services. Close audio playback first. Audio services briefly restart. The script checks the model, adds a device-specific hardware mixer rule, removes only the recognized custom `param-eq.conf`, and resets saved playback boosts above 100%. Lower app volumes and microphone state are preserved. Reset any independent in-app boost to 100% as well.

The EQ may be absent on a fresh installation; that is fine. Each run creates a separate backup under `~/.local/state/asus-flow-z13-sound-fix/` (or the XDG state directory). No kernel or firmware changes are made. The script is intended for a desktop terminal, not a sandboxed assistant terminal.

## Firmware prerequisite and working versions

Both Cirrus amplifiers already loaded the model-specific `10431fb3` firmware, with calibration and `Gain: 19`. I did not increase amplifier gain.

| Component | Version at confirmation |
| --- | --- |
| Omarchy | 4.0.4 |
| Running kernel | 7.2.5-3-omarchy |
| linux-firmware-cirrus | 20260810-2 |
| PipeWire | 1.6.8 |
| WirePlumber | 0.5.17 |

Check loading with:

```sh
journalctl -k -b | rg 'cs35l41|spk-prot|Calibration|Firmware Loaded'
```

If the firmware is missing or amplifier initialization fails, this settings recipe may not be sufficient. Avoid blindly adding old kernel patches or extra gain boosts.

## Verify

```sh
pactl -f json list sinks
wpctl status
```

The internal sink should report `api.alsa.soft-mixer` as `false`. The old Native Parametric EQ should be absent. When I first applied the fix, I also verified that changing desktop volume changed the hardware speaker volume. Test a familiar song starting at 40%, then raise volume gradually. No reboot is required; settings persist.

## Undo

Each backup has a `manifest.json` mapping original file paths to numbered backup files. Stop WirePlumber, restore backed-up files to their recorded paths, remove the newly created rule if its manifest entry has `backup: null`, then restart audio:

```sh
systemctl --user stop wireplumber.service
# Restore files using manifest.json before continuing.
systemctl --user restart pipewire.service
systemctl --user start wireplumber.service
```

Personal audio state is deliberately not committed here.

## Background

[Community firmware investigation](https://gist.github.com/sankao/5200b85af887b6b0fd45260d18c0241f). My laptop already had the firmware loading successfully; the improvement came from the settings above.

## Optional gentle bass

After confirming the flat fix sounded good, I wanted a little more bass. This optional preset uses **+1.5 dB at 180 Hz, Q 0.7, with a -2 dB preamp** to leave headroom. It avoids the previous multi-band boosts. It may sound slightly quieter overall; bass is lifted relative to the rest of the spectrum.

```sh
./gentle-bass.py                   # preview
./gentle-bass.py --apply           # enable, briefly restart audio
./gentle-bass.py --disable --apply # return to the clean flat sound
```

Requires `busctl` and the active desktop session bus. Previous copies of the optional preset are backed up under the PipeWire configuration directory. The original disabled equalizer is not reused.

The smart filter targets the internal analog output; USB, HDMI and Bluetooth outputs are not targeted. The internal headphone jack shares that analog output, so disable this optional preset for unprocessed wired-headphone playback. Normal hardware speaker volume control remains enabled.

Verified that Vivaldi audio passes through the filter to the internal output; final preference and distortion testing require listening. This optional preset is separate from the base fix above.

Implementation references: [PipeWire parametric equalizer](https://docs.pipewire.org/page_module_parametric_equalizer.html) and [WirePlumber smart filters](https://pipewire.pages.freedesktop.org/wireplumber/policies/smart_filters.html).

---

Built with help from an AI coding assistant.
