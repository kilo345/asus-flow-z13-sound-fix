#!/usr/bin/env python3
"""Preview or reproduce the verified 2025 GZ302EA audio settings."""
import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess

SINK = 'alsa_output.pci-0000_c4_00.6.analog-stereo'
RULE = '''# Z13 internal codec: restore hardware volume control.
monitor.alsa.rules = [
  {
    matches = [ { device.name = "alsa_card.pci-0000_c4_00.6" } ]
    actions = { update-props = { api.alsa.soft-mixer = false } }
  }
]
'''


def normalize_streams(text):
    lines, count = [], 0
    for line in text.splitlines():
        if line.startswith('Output/Audio:') and '=' in line:
            key, raw = line.split('=', 1)
            data = json.loads(raw)
            volumes = data.get('channelVolumes', [])
            if any(v > 1 for v in volumes):
                data['channelVolumes'] = [min(v, 1.0) for v in volumes]
                line = key + '=' + json.dumps(data)
                count += 1
        lines.append(line)
    return '\n'.join(lines) + '\n', count


def run(*args):
    return subprocess.check_output(args, text=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    model = Path('/sys/class/dmi/id/product_name').read_text().strip()
    if 'GZ302EA' not in model or 'GZ302EAC' in model:
        parser.error('Verified only for GZ302EA; detected ' + model)
    home = Path.home()
    config = Path(os.environ.get('XDG_CONFIG_HOME', home / '.config'))
    state = Path(os.environ.get('XDG_STATE_HOME', home / '.local/state'))
    rule = config / 'wireplumber/wireplumber.conf.d/zz-z13-hardware-mixer.conf'
    eq = config / 'pipewire/pipewire.conf.d/param-eq.conf'
    streams = state / 'wireplumber/stream-properties'
    routes = state / 'wireplumber/default-routes'
    if eq.exists() and 'effect_input.eq.fl-fr' not in eq.read_text():
        parser.error('Unfamiliar param-eq.conf; inspect manually before applying.')
    if streams.exists():
        normalize_streams(streams.read_text())
    print('Model:', model)
    print('Plan: restore hardware volume control, disable known custom EQ,')
    print('reset saved app boosts above 100%, and leave speakers at 40%.')
    if not args.apply:
        print('Preview only. Run ./reproduce.py --apply to apply.')
        return
    if os.geteuid() == 0:
        parser.error('Run as the desktop user, without sudo.')
    run('systemctl', '--user', 'is-active', 'wireplumber.service')
    sinks = json.loads(run('pactl', '-f', 'json', 'list', 'sinks'))
    if not any(s['name'] == SINK for s in sinks):
        parser.error('Expected internal output not found.')
    backup = state / 'asus-flow-z13-sound-fix' / datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True)
    manifest = []
    for index, path in enumerate([rule, eq, streams, routes]):
        entry = {'path': str(path), 'backup': str(index) if path.exists() else None}
        if path.exists():
            shutil.copy2(path, backup / str(index))
        manifest.append(entry)
    (backup / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Backup:', backup)
    run('pactl', 'set-sink-volume', SINK, '40%')
    run('systemctl', '--user', 'stop', 'wireplumber.service')
    try:
        # Read again after WirePlumber flushes its saved state.
        if streams.exists():
            shutil.copy2(streams, backup / '2')
            manifest[2]['backup'] = '2'
            (backup / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
            text, count = normalize_streams(streams.read_text())
            streams.write_text(text)
            print('Reset app boosts:', count)
        rule.parent.mkdir(parents=True, exist_ok=True)
        rule.write_text(RULE)
        if eq.exists():
            eq.unlink()  # Original is retained in the numbered backup.
        run('systemctl', '--user', 'restart', 'pipewire.service')
    finally:
        run('systemctl', '--user', 'start', 'wireplumber.service')
    print('Applied. Wait a few seconds, check wpctl status, then test music at 40%.')


if __name__ == '__main__':
    main()
