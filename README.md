# Home Assistant Blackout Guard

This repository gives you two ways to deploy blackout detection in Home Assistant:

- a package-based YAML project
- a manually installed custom integration plus an importable automation blueprint

The core idea is the same in both cases: when every entity in a watched list becomes `unavailable` for a grace period, Home Assistant triggers a remote shutdown action.

## Included

- `packages/blackout_guard.yaml`: package-based blackout detection with helper entities.
- `custom_components/blackout_guard/`: custom integration that exposes `blackout_guard.remote_shutdown`.
- `blueprints/automation/blackout_guard/blackout_remote_shutdown.yaml`: importable automation blueprint.
- `configuration.yaml`: example package loading setup.
- `secrets.example.yaml`: example SSH commands for the package-based variant.

## Installation Options

### Option 1: Manual Integration + Blueprint

Use this if you want the reusable service plus the Home Assistant import badge.

1. Copy `custom_components/blackout_guard/` into your Home Assistant `config/custom_components/` directory.
2. Add `blackout_guard:` to your `configuration.yaml`.
3. Restart Home Assistant.
4. Import the blueprint from this repository.
5. Create an automation from the blueprint and fill in the watched entities and SSH target details.

Minimal YAML to enable the integration:

```yaml
blackout_guard:
```

Blueprint import badge for this Gitea repository:

```md
[![Open your Home Assistant instance and import a blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://gitea.mildstone.org/andrea/ha_prj_blackout/raw/branch/main/blueprints/automation/blackout_guard/blackout_remote_shutdown.yaml)
```

### Option 2: Package-Based YAML Setup

Use this if you prefer to manage everything directly in YAML.

1. Copy `secrets.example.yaml` to `secrets.yaml` and replace the SSH targets.
2. Edit `packages/blackout_guard.yaml` and replace the example entities in `group.blackout_watch_devices`.
3. Ensure Home Assistant can SSH to the target without an interactive password prompt.
4. Reload YAML configuration or restart Home Assistant.

## Integration Service

The custom integration provides one service:

```yaml
action: blackout_guard.remote_shutdown
data:
  host: 192.168.1.20
  user: root
  command: shutdown -h now
  key_path: /config/ssh/id_ed25519
  port: 22
  connect_timeout: 10
```

You can use that in any automation, script, or the included blueprint.

## Gitea Notes

- The blueprint import works as long as Home Assistant can fetch the raw Gitea URL.
- HACS is not documented here because this repository is hosted on Gitea, not GitHub.
- If your Home Assistant cannot reach `gitea.mildstone.org`, import will fail and you should copy the blueprint file manually.

## Blueprint Behavior

The blueprint:

1. Watches a list of entities.
2. Waits until each one is `unavailable` for the configured duration.
3. Optionally checks an `input_boolean` enable helper.
4. Runs any extra actions you configure.
5. Calls `blackout_guard.remote_shutdown`.

## Package Behavior

The YAML package:

1. Defines `group.blackout_watch_devices`.
2. Exposes `binary_sensor.blackout_candidate`.
3. Uses `input_boolean.blackout_shutdown_enabled` and `input_select.blackout_shutdown_target` helpers.
4. Executes either the PC or Proxmox SSH command stored in `secrets.yaml`.

## Recommended SSH Setup

Store a private key inside `/config/ssh/` and verify SSH access manually from the Home Assistant host or container.

Example PC shutdown command:

```yaml
ssh -i /config/ssh/id_ed25519 user@192.168.1.50 "sudo /sbin/shutdown -h now"
```

Example Proxmox node shutdown command:

```yaml
ssh -i /config/ssh/id_ed25519 root@192.168.1.20 "shutdown -h now"
```

## Notes

- The grace period avoids false positives during short Wi-Fi or router glitches.
- SSH is more suitable than Glances for actually issuing a shutdown from Home Assistant.
- To shut down a specific Proxmox VM, use a command like `qm shutdown <vmid>`.
- If your entities sometimes become `unknown` instead of `unavailable`, adjust the package template or duplicate the blueprint and widen the condition.
