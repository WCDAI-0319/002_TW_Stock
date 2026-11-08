"""Resolve existing Jev keys in memory; only an authorized local config selects a file."""
import json
import os
import re
import shlex
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
NAMES=('TYPESAFE_API_KEY','JEV_API_KEY')


def resolve_credentials(*,environment=None,repo_root=ROOT,read_text=None):
    """Return private key mapping, safe error code, and non-sensitive source label."""
    environment=os.environ if environment is None else environment
    keys={name:environment[name] for name in NAMES if environment.get(name)}
    if keys:
        return keys,None,'process'
    reader=read_text or (lambda path:path.read_text(encoding='utf-8-sig'))
    config=Path(repo_root)/'DATA/local/jev.json'
    try:
        settings=json.loads(reader(config))
        path=settings.get('credentials_file')
        if not isinstance(path,str) or not path.strip():
            return {},'CREDENTIALS_CONFIG_INVALID',None
    except FileNotFoundError:
        return {},'CREDENTIALS_UNAVAILABLE',None
    except PermissionError:
        return {},'CREDENTIALS_PERMISSION_DENIED',None
    except (ValueError,TypeError,AttributeError,UnicodeError,OSError):
        return {},'CREDENTIALS_CONFIG_INVALID',None
    source=Path(path).expanduser()
    if not source.is_absolute():
        source=Path(repo_root)/source
    try:
        text=reader(source)
        for line in text.splitlines():
            match=re.match(r'^\s*(?:export\s+)?(TYPESAFE_API_KEY|JEV_API_KEY)\s*=\s*(.*)$',line)
            if not match:
                continue
            parser=shlex.shlex(match.group(2),posix=True)
            parser.whitespace_split=True;parser.commenters='#'
            value=' '.join(parser)
            if value and not value.startswith(('${','$env:')):
                keys[match.group(1)]=value
    except FileNotFoundError:
        return {},'CREDENTIALS_FILE_MISSING',None
    except PermissionError:
        return {},'CREDENTIALS_PERMISSION_DENIED',None
    except (ValueError,UnicodeError,OSError):
        return {},'CREDENTIALS_FILE_INVALID',None
    return (keys,None,'local_file') if keys else ({},'CREDENTIALS_UNAVAILABLE',None)
