# Changelog

## 2026-12-13

- A 401 now says what arrived: `reason` (`no_header`, `empty_key`, `not_bearer`, `whitespace_in_key`, `wrong_format`,
  `unknown_key`, `blocked_key`), a `message` in plain words and `received` (scheme, length and at most the first 8
  characters of what stood where the key belongs). New `error` code **`malformed_authorization`** for a header that
  arrived but is not `Bearer` + one key (it answered `missing_api_key` before). Which keys are accepted is unchanged.
- `examples/python/check_key.py`: checks a key on its own and reads the specimen with it.

## 2026-12-12

- Android Passport SDK **`com.vendid:passport-sdk:0.3.2`** (https://vend-id.github.io/maven): the SDK lights the scan
  itself (torch on the back camera; full-brightness screen on the front camera and in the face step when the light is
  poor), optional `VendIdVerify.setLowLightListener { … }` for your own hint, a read always reaches the chip step, a
  hint when glasses reflect during the head turn. 0.3.1 (same day): switching the camera during a scan no longer
  crashes; `VendIdVerify.INVALID_API_KEY` for a key with a space inside or a control character. Upgrading is the
  version number; the sample app is on 0.3.2.

## 2026-12-03

- The API moved to **https://api.vend-id.com** (GPU) — `https://vend-id.com/v1/*` now answers 410 `moved`. Same keys,
  same paths, same answers. New: **https://api-cpu.vend-id.com**, the same API on CPU, always on (no cold start), free.
  All examples, `openapi.yaml` (both servers), the Postman collection, `llms.txt`, `AGENTS.md` and the MCP server use the
  new address.
- Images up to 8 MB (413 `image_too_large`). No `429 quota_exceeded` any more.

## 2026-11-28

- Free plan: past the 500 free scans a month the key keeps working; we contact you about a plan. `429 quota_exceeded` now only at the abuse cap (10,000 calls a month on one key); its `limit` and `used` count calls.

## 2026-11-27 (night)

- `POST /v1/warmup`: wakes the reading engine (free tier scales to zero when idle; the first read after a quiet spell takes ~7–10 s, then ~0.5 s). Same key, free. Cold-start warning in README, AGENTS.md, llms.txt, docs/api.md, OpenAPI, mcp/README.

## 2026-11-27 (evening)

- `POST /v1/mrz`: bytes that are not a JPEG, PNG or WebP image now answer 415 `unsupported_image` instead of 502 `engine_unavailable`, so clients do not retry them.

## 2026-11-27 (later)

- `AGENTS.md` and `llms.txt` for AI coding assistants; the full reference is https://vend-id.com/llms-full.txt.
- `mcp/`: MCP server (stdio) with `scan_mrz`, `get_pricing`, `get_docs`.
- Docs: 413 `body_too_large`; 502 also for bytes that are not an image; Starter now €29 incl. 5,000.

## 2026-11-27

- VendID MRZ API `POST /v1/mrz` with self-serve API keys, free plan of 500 successful reads a month.
- `mrz.js` browser drop-in: `VendIdMrz.open()`, `scanImage()`, `close()`.
- This repository: web check-in, curl, Node and Python examples; API reference and response JSON Schema.
