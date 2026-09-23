#!/usr/bin/env python3
"""Enable or disable the optional subtle Z13 bass preset. Preview by default."""
import argparse
import datetime
import os
from pathlib import Path
import shutil
import subprocess

MARKER = '# Managed by asus-flow-z13-sound-fix gentle-bass.py'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--disable', action='store_true')
    args = parser.parse_args()
    config = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'pipewire'
    module = config / 'pipewire.conf.d/z13-gentle-bass.conf'
    eq = config / 'eq/z13-gentle-bass.txt'
    if module.exists() and MARKER not in module.read_text():
        parser.error('An unrelated config already occupies ' + str(module))
    print(('Disable' if args.disable else 'Enable') + ' gentle bass (+1.5 dB at 180 Hz, -2 dB preamp).')
    if not args.apply:
        print('Preview only. Add --apply to change settings and restart audio.')
        return
    if os.geteuid() == 0:
        parser.error('Run as your desktop user, without sudo.')
    model = Path('/sys/class/dmi/id/product_name').read_text()
    if 'GZ302EA' not in model or 'GZ302EAC' in model:
        parser.error('This preset was prepared for the 2025 GZ302EA only.')
    if module.exists() or eq.exists():
        backup = config / 'z13-bass-backups' / datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        backup.mkdir(parents=True)
        for path in [module, eq]:
            if path.exists():
                shutil.copy2(path, backup / path.name)
        print('Previous preset saved in', backup)
    if args.disable:
        module.unlink(missing_ok=True)
    else:
        module.parent.mkdir(parents=True, exist_ok=True)
        eq.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(__file__).parent / 'presets/gentle-bass.txt', eq)
        import json
        module.write_text(MARKER + '\n' + '''context.modules = [
  { name = libpipewire-module-parametric-equalizer
    args = {
      equalizer.filepath = EQ_PATH
      equalizer.description = "Z13 Gentle Bass"
      audio.channels = 2
      audio.position = [ FL FR ]
      capture.props = {
        node.name = "effect_input.z13-gentle-bass"
        node.description = "Z13 Gentle Bass"
        media.class = "Audio/Sink"
        filter.smart = true
        filter.smart.name = "z13-gentle-bass"
        filter.smart.target = { node.name = "alsa_output.pci-0000_c4_00.6.analog-stereo" }
      }
      playback.props = {
        node.name = "effect_output.z13-gentle-bass"
        node.passive = true
      }
    }
  }
]
'''.replace('EQ_PATH', json.dumps(str(eq))))
    # Explicit session-bus address also works where systemctl's private socket does not.
    address = os.environ.get('DBUS_SESSION_BUS_ADDRESS', 'unix:path=/run/user/' + str(os.getuid()) + '/bus')
    subprocess.run(['busctl', '--address=' + address, 'call', 'org.freedesktop.systemd1',
                    '/org/freedesktop/systemd1', 'org.freedesktop.systemd1.Manager',
                    'RestartUnit', 'ss', 'pipewire.service', 'replace'], check=True)
    print('Audio restart requested. Verify routing with wpctl status, then listen.')


if __name__ == '__main__':
    main()
