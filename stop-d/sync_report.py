import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ORIGIN = 'https://github.com/yezhouc66-crypto/yezhouc66-crypto.github.io.git'
BRANCH = 'main'


def git(*args, cwd=None):
    result = subprocess.run(
        ['git', *args], cwd=cwd, check=True, capture_output=True,
        timeout=120, encoding='utf-8', errors='replace',
    )
    return result.stdout.rstrip()


def sync(path):
    print(f'Homepage sync | {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC}')
    if not path.exists():
        git('clone', '--branch', BRANCH, '--single-branch', ORIGIN, str(path))
        print(f'Initialized mirror at {git("rev-parse", "HEAD", cwd=path)}')
        print(git('log', '-1', '--format=%h %s', cwd=path))
        return

    if not (path / '.git').is_dir():
        raise ValueError('Mirror must be a standalone Git checkout.')
    if git('remote', 'get-url', 'origin', cwd=path) != ORIGIN:
        raise ValueError('Mirror has an unexpected origin.')
    if git('branch', '--show-current', cwd=path) != BRANCH:
        raise ValueError('Mirror must be on main.')
    if git('status', '--porcelain', cwd=path):
        raise ValueError('Mirror has local changes.')

    before = git('rev-parse', 'HEAD', cwd=path)
    git('fetch', 'origin', BRANCH, cwd=path)
    upstream = git('rev-parse', 'FETCH_HEAD', cwd=path)
    try:
        git('merge-base', '--is-ancestor', before, upstream, cwd=path)
    except subprocess.CalledProcessError as error:
        if error.returncode == 1:
            raise ValueError('Mirror is ahead of or has diverged from upstream.') from error
        raise
    git('merge', '--ff-only', upstream, cwd=path)
    after = git('rev-parse', 'HEAD', cwd=path)
    print(f'Previous HEAD: {before}\nCurrent HEAD:  {after}')
    if before == after:
        print('No upstream changes.')
        return
    revision_range = f'{before}..{after}'
    print('\nNew commits:')
    print(git('log', '--oneline', revision_range, cwd=path))
    print('\nChanged paths:')
    print(git('diff', '--name-status', before, after, cwd=path))


def main():
    parser = argparse.ArgumentParser(description='Pull a dedicated homepage mirror and report changes.')
    parser.add_argument('mirror', type=Path, help='Path reserved for the automation checkout')
    args = parser.parse_args()
    try:
        sync(args.mirror.resolve())
    except subprocess.CalledProcessError as error:
        print(f'Git failed ({error.returncode}): {error.stderr.strip()}', file=sys.stderr)
        return 1
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f'Sync failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
