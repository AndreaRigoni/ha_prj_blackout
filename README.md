# Home Assistant Blackout Guard

This project detects a likely blackout by checking whether every entity in a watched list becomes `unavailable`. When that condition stays true for 3 minutes, Home Assistant runs a shutdown action.

## Included

- `configuration.yaml`: enables package loading.
- `packages/blackout_guard.yaml`: blackout detection, helpers, scripts, and automation.
- `secrets.example.yaml`: example SSH shutdown commands.

## How It Works

1. Add the entities you want to monitor to `group.blackout_watch_devices`.
2. `binary_sensor.blackout_candidate` turns `on` only when all watched entities are `unavailable`.
3. After 3 minutes in that state, the automation runs.
4. The automation calls either the `pc` or `proxmox` shutdown script based on `input_select.blackout_shutdown_target`.

## Setup

1. Copy `secrets.example.yaml` to `secrets.yaml` and replace the SSH targets.
2. Edit `packages/blackout_guard.yaml` and replace the example entities in `group.blackout_watch_devices`.
3. Ensure Home Assistant can SSH to the target without an interactive password prompt.
4. Reload YAML configuration or restart Home Assistant.

## Recommended SSH Setup

Store a private key inside `/config/ssh/` and verify the command manually from the Home Assistant host or container.

Example PC shutdown command:

```yaml
blackout_shutdown_pc_command: >
  ssh -i /config/ssh/id_ed25519 user@192.168.1.50 "sudo /sbin/shutdown -h now"
```

Example Proxmox node shutdown command:

```yaml
blackout_shutdown_proxmox_command: >
  ssh -i /config/ssh/id_ed25519 root@192.168.1.20 "shutdown -h now"
```

## Notes

- The 3-minute delay avoids false positives during short Wi-Fi or router glitches.
- Glances is useful to monitor a Proxmox host, but for an actual shutdown action SSH is the more direct and reliable method from Home Assistant.
- If you want to shut down a specific VM on Proxmox instead of the whole node, change the command to something like `qm shutdown <vmid>`.
- If your entities sometimes go `unknown` instead of `unavailable`, adjust the template in `packages/blackout_guard.yaml`.
