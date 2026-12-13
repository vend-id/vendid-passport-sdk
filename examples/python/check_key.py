"""Check that your VendID API key arrives at the API the way you copied it. Python 3.8+, standard library only.

    python3 check_key.py        # asks for the key, shows what will be sent, reads the ICAO specimen

It prints the key's length and first 4 characters (never the key), says what is off about it, sends one
request with the specimen passport (free, never counted) and prints the API's answer.

The key is asked with input(), not getpass: pasting into getpass often does nothing on Windows, and the
request then goes out with an empty key.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.vend-id.com/v1/mrz"
SPECIMEN_URL = "https://vend-id.com/sdk/specimen.jpg"
ALPHANUMERIC = set("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")


def problems(key):
    """What is off about a key: a list of sentences, empty when it is vid_ + 32 letters and digits."""
    found = []
    if key == "":
        return ["The key is empty: nothing was typed or pasted."]
    if key != key.strip():
        found.append("There is a space or line break before or after the key.")
    key = key.strip()
    if any(c.isspace() for c in key):
        found.append("There is a space inside the key: more than the key was pasted.")
    if any(not (32 <= ord(c) <= 126) for c in key):
        found.append("There is a character outside plain ASCII (a non-breaking space or typographic quote from an e-mail).")
    if not key.startswith("vid_"):
        found.append("It does not start with vid_.")
    if len(key) != 36:
        found.append(f"It is {len(key)} characters long instead of 36.")
    if key.startswith("vid_") and any(c not in ALPHANUMERIC for c in key[4:] if not c.isspace()):
        found.append("After vid_ there is a character that is not a letter or digit (a full stop, a quote).")
    return found


def specimen():
    local = Path(__file__).resolve().parent.parent / "specimen.jpg"
    if local.exists():
        return local.read_bytes()
    with urllib.request.urlopen(SPECIMEN_URL, timeout=60) as res:
        return res.read()


def main():
    raw = os.environ.get("VENDID_API_KEY")
    if raw is None:
        raw = input("Paste your API key and press Enter: ")
    else:
        print("Using the key in VENDID_API_KEY.")
    key = raw.strip()

    print(f"Key: {len(key)} characters, starts with {key[:4]!r}. Expected: 36 characters, starts with 'vid_'.")
    found = problems(raw)
    for line in found:
        print(f"  ! {line}")
    if not found:
        print("  The key has the right form.")
    if key == "":
        sys.exit(1)

    try:
        authorization = f"Bearer {key}".encode("latin-1")
    except UnicodeEncodeError:
        sys.exit("The key holds a character that cannot be sent in an HTTP header. Copy it again, only the key.")
    req = urllib.request.Request(
        API,
        data=specimen(),
        method="POST",
        headers={"Authorization": authorization.decode("latin-1"), "Content-Type": "image/jpeg", "User-Agent": "vendid-check-key/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            status, body = res.status, json.load(res)
    except urllib.error.HTTPError as err:
        status, body = err.code, json.load(err)

    print(f"\nHTTP {status}")
    print(json.dumps(body, indent=2))
    if status == 200:
        print(f"\nThe key works: the API read the specimen passport of {body['surname']}, {body['given_names']}.")
        return
    if status == 401:
        sys.exit(f"\nThe API refused the key: {body.get('message') or body.get('error')}")
    sys.exit(f"\nThe key was accepted, but the read failed ({body.get('error')}). Try again in a moment.")


if __name__ == "__main__":
    main()
