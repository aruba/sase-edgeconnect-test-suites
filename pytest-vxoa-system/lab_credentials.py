"""Load lab credentials from the git-ignored lab_credentials.json next to this file."""
import json
import os

_CREDENTIALS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab_credentials.json')
_cache = None


_IPS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab_ips.json')
_ips_cache = None


def _load_ips():
    global _ips_cache
    if _ips_cache is None:
        if not os.path.exists(_IPS_FILE):
            raise RuntimeError('Missing %s; copy lab_ips.example.json and fill it in' % _IPS_FILE)
        with open(_IPS_FILE) as f:
            _ips_cache = json.load(f)
    return _ips_cache


def get(key):
    global _cache
    if key.startswith(('ip_', 'ip6_')):
        ips = _load_ips()
        if key not in ips:
            raise KeyError('Address %r not defined in lab_ips.json' % key)
        return ips[key]
    if _cache is None:
        if not os.path.exists(_CREDENTIALS_FILE):
            raise RuntimeError('Missing %s; copy lab_credentials.example.json and fill it in' % _CREDENTIALS_FILE)
        with open(_CREDENTIALS_FILE) as f:
            _cache = json.load(f)
    if key not in _cache:
        raise KeyError('Credential %r not defined in lab_credentials.json' % key)
    return _cache[key]
