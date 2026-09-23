# Gentle bass

## Decisions

Owner requested a little more bass after confirming the base fix sounds good. Added optional +1.5 dB peaking EQ at 180 Hz, Q 0.7, with -2 dB preamp. Preserved hardware mixing and firmware. Dedicated config and node names avoid restoring old EQ settings.

## Changed files

- gentle-bass.py: preview-first enable/disable helper; backs up existing preset files and restarts audio via session bus.
- presets/gentle-bass.txt: EQ curve.
- README.md: reproduce, disable, scope and verification.
- Live ~/.config/pipewire/pipewire.conf.d/z13-gentle-bass.conf and eq/z13-gentle-bass.txt.

## Validation and next steps

Applied optional preset and verified live Vivaldi routing through the EQ into internal analog output. Hardware mixer remains enabled. User listening confirmation pending. Internal headphone jack shares the target, so disable the preset for flat wired-headphone playback. No other outputs targeted. Commit and push this optional preset to the existing private GitHub repository.
