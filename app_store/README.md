# Universal App Store

A lightweight, local-first App Store capability surface for Universal Engine Engineer. The web interface is mobile-responsive and uses only browser-native JavaScript; the service uses Python's standard library.

## Run

From the repository root:

```bash
python -m app_store.server
```

Open http://127.0.0.1:8765/store. The original root URL also works. No third-party Python packages are required. The service binds to localhost by default. Do not expose it to a network without adding authentication, TLS, CSRF protection and deployment hardening.

## Current functions

- Search and filter the asset catalogue by type and rights status.
- Register candidate assets with source URL, capability description, licence and transformation/attribution declarations.
- Persist candidate records in `app_store/data/assets.json`.
- Distinguish verified-free sources from free tiers, restricted sources and unknown rights.
- Display candidate/native states without claiming an unbuilt asset is installed.
- Talk panel with browser speech-to-text where supported and an HTTP assistant adapter.

## Assistant connection

Set `UNIVERSAL_ENGINE_CHAT_URL` to an authorised same-trust-domain Universal Engine chat endpoint that accepts JSON `{"message":"...","source":"universal-app-store"}` and returns JSON containing `reply` (or `message`). Without it, the talk panel explicitly reports that the assistant connection is not configured. The talk panel also offers a link to open ChatGPT in a separate tab. Messages typed in the store are never forwarded by that link.

## Universal Signature build contract

Every native implementation must be CLEAN, COMPATIBLE and SAFE by construction. Source eligibility, licence, attribution and transformation rights remain recorded because universalisation does not create rights. External source code is never downloaded or executed by the intake endpoint. A registered candidate is not a native build.

The present intake service records candidates and their rights evidence. Automated extraction, native code generation, build execution, test/verification, architecture registry integration and one-click installation require the corresponding trusted execution/build adapters and governance authorisation. The interface does not misrepresent those adapters as complete.

## Tests

```bash
python -m unittest -v app_store.tests.test_server asset_intake.tests.test_placement_engine
```

## Reference feeds

An administrator can point `UE_STORE_STARWIRE_SNAPSHOT` and
`UE_STORE_GITHUB_SNAPSHOT` at separate local JSON exports to add references
without changing the base catalogue. Each file is an array whose entries
contain `name`, `kind` and `source: {uri, version}`, with a full Git commit
SHA for `version`. For GitHub, the source URL must identify the same commit
on github.com. Identical URL/revision pairs are deduplicated; the base
catalogue takes precedence. The importer never fetches remote content or
reads credentials. Input data can never mark an item installable, free,
transformed, or signed off. Keep exports of private repositories on the
owner's machine or a properly access-controlled service. No feed is active
until the corresponding local path is set. A broken feed is reported
without preventing the base catalogue from opening.
