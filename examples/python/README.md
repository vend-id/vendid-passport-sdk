# Python

Python 3.8 or newer, standard library only.

```sh
export VENDID_API_KEY=vid_...            # free key: https://vend-id.com/sdk#get-key
python3 scan.py                          # the ICAO specimen in ../specimen.jpg
python3 scan.py ~/Desktop/passport.jpg   # your own image
```

The JSON answer goes to stdout, a one-line summary to stderr. A failed read exits with code 1.

With [`requests`](https://pypi.org/project/requests/) the same call is:

```python
import os, requests

r = requests.post(
    "https://api.vend-id.com/v1/mrz",
    headers={"Authorization": f"Bearer {os.environ['VENDID_API_KEY']}"},
    files={"image": open("passport.jpg", "rb")},
)
print(r.status_code, r.json())
```

## A 401? Check the key

```sh
python3 check_key.py
```

It asks for the key, shows its length and first 4 characters (never the key), says what is off about it (a space, a
full stop, a cut-off end), sends one request with the ICAO specimen (free) and prints the API's answer. If you read
the key with `getpass` in your own code and get `missing_api_key`, the key was empty: pasting into `getpass` often does
nothing on Windows.

Answer and error codes: [docs/api.md](../../docs/api.md).
