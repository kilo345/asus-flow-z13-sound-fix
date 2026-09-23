# Asus Flow Z13 sound fix — September 23, 2026

## Decisions

Preserved the user-confirmed fix for GZ302EA (AI Max+ 395): hardware mixer enabled for the internal codec, custom EQ disabled, saved app boosts reset. Existing model-specific firmware and gain left unchanged. Packaged in ~/Projects/asus-flow-z13-sound-fix as a local Git repository.

## Changed files

- README.md: environment, recipe, verification, rollback, and firmware prerequisite.
- reproduce.py: preview-first model-checked setup, timestamped backups, targeted configuration and state changes.
- .gitignore: exclude Python cache.

## Validation

Preview passed on the actual laptop. Checked volume normalization preserves lower volumes, mute state and microphone entries, and is repeatable. The live apply path was not rerun because the working audio had already been confirmed by the user. Original session verified hardware volume response and removal of the EQ.

## Unresolved / next steps

No remote Git repository was requested explicitly or configured. No Codex project-registration tool was available; the repository is in the user's Projects directory. A future reinstall can use the README and script from a normal desktop terminal. Do not reapply on this machine unless needed.
