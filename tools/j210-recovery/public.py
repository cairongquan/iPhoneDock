"""Stage a single optional public key, never a private key or a comment."""
import base64
from pathlib import Path
import sys

def public(data):
    fields = data.strip().splitlines()
    if len(fields) != 1:
        raise ValueError("Expected one Ed25519 public key")
    pair = fields[0].split()
    if len(pair) < 2 or pair[0] != b'ssh-ed25519':
        raise ValueError("Only plain Ed25519 public keys are accepted")
    blob = base64.b64decode(pair[1], validate=True)
    if len(blob) != 51 or not blob.startswith(b'\0\0\0\x0bssh-ed25519\0\0\0\x20'):
        raise ValueError("Invalid Ed25519 public key")
    return b'ssh-ed25519 '+base64.b64encode(blob)+b'\n'

if __name__ == '__main__':
    source, target = sys.argv[1:]
    Path(target).unlink(missing_ok=True)
    if source:
        if not Path(source).is_absolute():
            raise ValueError("Use an absolute public key path")
        Path(target).write_bytes(public(Path(source).read_bytes()))
