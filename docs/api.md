# VendID MRZ API reference

Full docs: [vend-id.com/sdk/docs](https://vend-id.com/sdk/docs). This page is the short version, kept next to the
examples.

> [!WARNING]
> **Free / development tier: the first request takes ~7–10 s (warm-up).** The reading engine scales to zero when
> idle. The first request after a quiet spell takes ~7–10 s; after that ~0.5 s per scan. It stays warm ~15 minutes
> after the last request.
>
> - Call `POST https://api.vend-id.com/v1/warmup` with your key when your page or app opens (fire and forget; free,
>   never counted): `fetch('https://api.vend-id.com/v1/warmup', { method: 'POST', headers: { Authorization: 'Bearer ' + key } })`
> - Set client timeouts to **30 s or more**. `mrz.js` waits 25 s per request and shows „Starting the reader…" meanwhile.
> - Paid and volume plans: always-warm engine, no cold start.

## Request

```
POST https://api.vend-id.com/v1/mrz        (GPU, fastest)
POST https://api-cpu.vend-id.com/v1/mrz    (CPU, always on: no cold start; same key)
Authorization: Bearer vid_...
```

| Body | How |
|---|---|
| multipart/form-data | the image in field `image` |
| raw | the image bytes, `Content-Type: image/jpeg`, `image/png` or `image/webp` |

- Max 8 MB. A photo of the data page or a whole camera frame both work: the document is found in the image.
- Passports (TD3), ID cards (TD1) and TD2 documents.
- CORS is open (`Access-Control-Allow-Origin: *`), so a browser page on any origin can call it.
- A key is `vid_` followed by 32 letters and digits. We keep only its hash: a lost key cannot be shown again, request a new one.
- The image is read in memory on our servers in the EU (Belgium) and dropped. Nothing is stored.

## Response 200

```json
{
  "format": "TD3",
  "document_type": "P",
  "issuing_state": "UTO",
  "surname": "ERIKSSON",
  "given_names": "ANNA MARIA",
  "document_number": "L898902C3",
  "nationality": "UTO",
  "birth_date": "1974-08-12",
  "sex": "F",
  "expiry_date": "2012-04-15",
  "optional_data": "ZE184226B",
  "check_digits": { "document_number": true, "birth_date": true, "expiry_date": true, "composite": true },
  "mrz": [
    "P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<",
    "L898902C36UTO7408122F1204159ZE184226B<<<<<10"
  ],
  "ms": 612,
  "specimen": true
}
```

| Field | Meaning |
|---|---|
| `format` | `TD3` passport (2 × 44), `TD1` ID card (3 × 30), `TD2` (2 × 36) |
| `document_type` | `P` passport, `I` / `ID` / `A` / `C` identity documents, as printed |
| `issuing_state` | ICAO three-letter code of the issuing state, e.g. `AUT`, `D` (Germany), `UTO` (the ICAO specimen state) |
| `surname`, `given_names` | names with the `<` fillers turned into spaces |
| `document_number` | without fillers |
| `nationality` | ICAO three-letter code |
| `birth_date`, `expiry_date` | `YYYY-MM-DD`, or `null` when the MRZ date does not exist (some documents write an unknown day as `<<`) |
| `sex` | `F`, `M`, `X`, or empty when unspecified |
| `optional_data` | the optional data field(s), e.g. a personal number |
| `check_digits` | the ICAO 9303 check digits, recomputed. **A 200 always has all four `true`**: no answer is better than a wrong one |
| `mrz` | the raw lines as read |
| `ms` | time on our side in milliseconds (about 0.55 s warm; free tier: the first call after a quiet spell ~7–10 s) |
| `specimen` | only present, `true`, when the ICAO specimen was read. Specimen reads are free and never count |

JSON Schema: [response.schema.json](response.schema.json).

## Errors

Every error is JSON with an `error` code.

| Status | `error` | Meaning | Other fields |
|---|---|---|---|
| 422 | `no_document` | No passport or ID card found in the image | `reason`, `ms` |
| 422 | `no_mrz` | Document found, but not the MRZ lines (the `<<<` lines) | `reason`, `ms` |
| 422 | `blurry` | MRZ too blurry to read | `reason`, `ms` |
| 422 | `check_digits` | Read, but the check digits do not match | `reason`, `ms` |
| 400 | `bad_request` | No image in the request | `message` |
| 401 | `missing_api_key` | No key arrived: no `Authorization` header, or `Bearer` with nothing after it | `reason`, `message`, `received`, `get_key` |
| 401 | `malformed_authorization` | A header arrived, but not as `Bearer` + one key: another scheme, the bare key, or text with a space after `Bearer` | `reason`, `message`, `received`, `get_key` |
| 401 | `invalid_api_key` | One key arrived, and it is not valid: wrong form, not known to us, or switched off | `reason`, `message`, `received`, `get_key` |
| 413 | `image_too_large` | Image over 8 MB | `message` |
| 415 | `unsupported_image` | Not a JPEG, PNG or WebP image the reader can decode. Check the file; do not retry | `message` |
| 502 | `engine_unavailable` | The reader did not answer. Retry | `message` |

Failed reads (422) are free. Only reads with valid check digits count.

### A 401 says what arrived

Every 401 tells you what the API received in the `Authorization` header and what to send:

```json
{
  "error": "missing_api_key",
  "reason": "empty_key",
  "message": "The Authorization header arrived as \"Bearer\" with no key after it: the variable that holds your key was empty when the request was sent.",
  "received": { "authorization_header": true, "scheme": "Bearer", "key_length": 0, "key_start": "", "whitespace_inside": false, "non_ascii": false },
  "get_key": "https://vend-id.com/sdk#get-key"
}
```

| `error` | `reason` | What arrived |
|---|---|---|
| `missing_api_key` | `no_header` | No `Authorization` header |
| `missing_api_key` | `empty_key` | `Bearer` with no key after it: the variable holding your key was empty |
| `malformed_authorization` | `not_bearer` | A header that does not start with `Bearer` (`Basic …`, `Token …`, or the key alone) |
| `malformed_authorization` | `whitespace_in_key` | `Bearer` and more than the key: a space, a label or a second word |
| `invalid_api_key` | `wrong_format` | One token that is not `vid_` + 32 letters and digits; `message` says what is off (length, a full stop, a placeholder such as `undefined`) |
| `invalid_api_key` | `unknown_key` | A well-formed key we do not have |
| `invalid_api_key` | `blocked_key` | A key that is switched off |

`received` describes the header without repeating it: `scheme` (`Bearer`, `Basic`, `Digest`, `Token`, `ApiKey`, `other`
or `null`), `key_length` (characters after the scheme; a non-ASCII character sent as UTF-8 counts once per byte),
`key_start` (the first 8 characters at most, `?` for anything outside printable ASCII; shown only after `Bearer` or when the value visibly starts with `vid_` or `Bearer`),
`whitespace_inside` and `non_ascii`. A valid key is 36 characters and starts with `vid_`.

To check a key on its own: [`examples/python/check_key.py`](../examples/python/check_key.py).

## Limits

| | |
|---|---|
| Image size | 8 MB per request |
| Free plan | 500 successful reads per calendar month (UTC), no card. Past 500 the key keeps working; we contact you about a plan |
| Key requests | 5 per minute per IP |
| Client timeout | 30 s or more (free-tier cold start ~7–10 s) |
| Cold start | free / development tier: engine scales to zero when idle, warm ~15 min after the last request; `POST /v1/warmup` wakes it (free). Paid and volume plans: always warm |

Pay as you go (€0.01 per successful read) and Starter (€29 a month incl. 5,000): [vend-id.com/sdk](https://vend-id.com/sdk).

## POST /v1/warmup

Wakes the engine so the next read is fast. Same Bearer key, no body, free, CORS open.

| Status | Body |
|---|---|
| 202 | `{"state":"warming","eta_ms":7000}`: starting, ready in about `eta_ms` |
| 200 | `{"state":"ready","eta_ms":0}`: already warm |
| 401 / 502 | as for `/v1/mrz`; on 502 just scan, a read wakes the engine too |

## mrz.js (browser drop-in)

```html
<script src="https://vend-id.com/sdk/mrz.js"></script>
```

| Call | What it does |
|---|---|
| `VendIdMrz.open({ key, onResult?, onError? })` | Full-screen camera overlay; sends frames to `/v1/mrz` until one reads with valid check digits. The promise resolves with the answer above. It rejects on a key or quota error, and with `code: 'closed'` when the user closes the overlay |
| `VendIdMrz.scanImage({ key, image })` | One `File` or `Blob` → the same answer. Rejects with `err.code` = one of the error codes above |
| `VendIdMrz.close()` | Closes an open overlay |

Camera access needs HTTPS (or `localhost`). Example: [examples/web-checkin](../examples/web-checkin/).
