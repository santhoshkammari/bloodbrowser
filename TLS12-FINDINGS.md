# TLS 1.2 — findings

Date: 2026-12-28. Branch `gap/tls12`, base `layout`. Question: can bloodbrowser
open sites that serve only TLS 1.2?

**Answer: no, not from this repo.** The TLS stack lives in Blood's pinned
`tls` package, and that package is TLS 1.3 only, by design. Adding TLS 1.2
means changing the upstream package, not this repo. This is a findings-only
PR: no code changed, so no test was needed and none was written.

## What the repo uses

`package.blood` depends on Blood's own `http`, `tls` and `tls.io` packages
(the user's yes is on record in STATE.md, "Choices made on the way"). The
lock pins them to Blood tag `v0.0.22`, commit `0d07ddcf89721ce27cff19f8a346029fc0f28937`
from `https://github.com/anomalyco/blood.git`:

```
LockedDep { name: "tls"    ... hash: "blake3:db457f8da8459849adaf68b9cf0b01a1ccba421094795c0dd6b8e22b614e0be9" }
LockedDep { name: "tls.io" ... hash: "blake3:5b889cde0120ac9d0461bdd60bffd7ac3787cf22d3fb78521d266d775a959403" }
```

The browser itself has no TLS code of its own (`grep -rn tls src/` finds
nothing): `src/web/get` goes through `http`, which goes through `tls.io` ->
`tls`. The package is an external, content-hashed dependency; this repo cannot
edit it without forking Blood, which is out of scope here.

## What the pinned `tls` package supports

Read from the package source at the pinned commit (cache:
`~/.cache/blood/pkgs/db457f8d.../`):

- `README.md`: "Sans-I/O **TLS 1.3** and X.509 path validation in Blood." and,
  in the limitations line: "**TLS 1.3 only**; NewSessionTicket is parsed and
  discarded."
- `tls-audit-onboarding.md` §2.4 "Explicit Non-Goals": the first bullet is
  "**TLS 1.2 and earlier protocol versions.**"
- `handshake/client.blood`: a ServerHello without `supported_versions` is
  `VersionDowngrade` ("a hello without it is TLS 1.2 or older, whatever else
  it holds"), and a `supported_versions` that does not say `0x0304` is
  `IllegalParameter` ("a version never offered").
- `handshake/wire.blood`: same check on the wire — a hello "that selects
  anything but TLS 1.3 names a version that was not offered (§4.2.1)".
- Cipher suites are the three TLS 1.3 ones
  (`TLS_AES_128_GCM_SHA256`, `TLS_AES_256_GCM_SHA384`,
  `TLS_CHACHA20_POLY1305_SHA256`); key exchange X25519 and P-256 only. None
  of these can negotiate a TLS 1.2 session.

So the client refuses, on purpose and loudly, any server that does not speak
TLS 1.3. That is the correct behaviour for an unaudited stack and must not be
weakened ("Do not weaken TLS checks", and STATE.md: the TLS code is unaudited,
nothing here may ask anyone to sign in).

## What TLS 1.2 support would actually take

A TLS 1.2 client is a different state machine, not a flag on the 1.3 one:

- ClientHello offering TLS 1.2 cipher suites (RSA, ECDHE-RSA, ECDHE-ECDSA with
  AES-GCM/CBC and SHA-256/384), extension set of its own (supported_versions
  with 0x0303, signature_algorithms, etc.)
- Key exchange: RSA encryption of the premaster secret, or ECDHE with
  ServerKeyExchange and its own signature verification
- Master-secret derivation via the TLS 1.2 PRF (HMAC-SHA256 based), not the
  TLS 1.3 key schedule / HKDF tree
- ChangeCipherSpec messages, finished message under the new keys, and CBC/EAX
  record handling the 1.3 record layer does not have
- All of it in the pinned upstream package, under the same audit bar

That is weeks of crypto work in `anomalyco/blood`, and it must ship with the
audit that package is already waiting for (its README: "early pre-alpha and
unaudited"). It is not a 300-line slice.

## Options, in order of preference

1. **Wait / ask upstream.** Blood's `tls` package is pre-1.3-audit; when the
   upstream maintainers add TLS 1.2 (or when a site list shows it matters),
   bump the pin and the browser gets it for free. This is the honest next
   step; nothing in this repo can shortcut it.
2. **A separate, clearly-labelled compatibility path.** Not recommended, and
   not done here: any TLS 1.2 code written in this repo would be unaudited
   crypto doing exactly the thing STATE.md warns about. Do not.
3. **Fallback to plain HTTP.** Already the browser's behaviour for unreachable
   HTTPS is simply to fail; silently downgrading would be a security regression
   and is against the rules above.

## Test evidence

No code changed, so `./check.sh` (fast set) was run unchanged and passes:
nothing new to break. The finding is reproducible by reading the pinned
package: `blood pkg fetch` then grep the cache for "TLS 1.3 only" and
"TLS 1.2 and earlier protocol versions".