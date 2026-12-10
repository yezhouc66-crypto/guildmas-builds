# Homepage Sync Report

Syncs a public homepage mirror with its upstream repository.

## Requirements

- Python 3
- Git

## Usage

```sh
python sync_report.py mirror
```

Creates the mirror if it does not exist, or performs a fast-forward-only update of the public homepage `main` branch. Never force-pushes or rewrites history. The script reports the previous HEAD, the current HEAD, and the changed paths.

## Scheduling

Example daily cron at 09:00:

```cron
0 9 * * * cd /path/to/stop-d && python3 sync_report.py mirror >> sync.log 2>&1
```
