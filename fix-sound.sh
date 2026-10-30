#!/bin/bash
# Re-apply the Z13 speaker volume fix and keep the window open to read the result.
# Used by the "Fix Z13 Sound" launcher (~/.local/share/applications/fix-z13-sound.desktop).

"$(dirname "$(readlink -f "$0")")/reproduce.py" --apply
echo
read -rp "Press Enter to close"
