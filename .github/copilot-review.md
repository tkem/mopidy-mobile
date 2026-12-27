# Code Review — Mopidy-Mobile 2.0.0

**Date:** 2026-12-27
**Reviewed:** `develop` at `8d8cbe2` ("Prepare v2.0.0.", not yet tagged) plus the
`IndexHandler` fix, its tests and this review commit; `__version__` 2.0.0.

**CI status:** All default `tox` environments pass locally on CPython 3.13.18 (`py`:
11 passed, also on 3.14.6) with Mopidy 4.0.5 and Tornado 6.6.2; not run locally on
3.15. `npm run lint` passes. GitHub Actions is green for `8d8cbe2` on the
`tkem-ai/mopidy-mobile` fork (pytest on 3.13, 3.14 and 3.15, ruff, package build,
Android app); runs on `tkem/mopidy-mobile` were not checked, and CI has not run yet
for the commits on top of it. `tox -e pyright` fails with 2 errors (Code #11). Bower,
`npm run dist` and the Cordova build were not run locally, and the client was not run
in a browser or on a device. **Coverage:** 92 % with branches; `web.py` is at 90 %.

## Code — Potential Issues

| # | Priority | Location | Finding |
|---|----------|----------|---------|
| 1 | Medium | `locale/sk.js` | Placeholder names are translated (`{názov}`, `{počet, plural, ...}`). With messageformat 0.3.1, "Search {name}" renders "Hľadaj undefined", and "{count} seconds" and "{count} tracks" throw "'undefined' isn't a number", so the tracklist title and the timeout setting break in Slovak. |
| 2 | Medium | `coverart/lastfm.js`, `archive.js`, `mopidy.js` | Cover art is requested via `http://`, and absolute image paths are resolved to `http://` even for `wss://` servers. Browsers block this as mixed content when the client is served via HTTPS (by reading; upstream PR #245 addresses it). |
| 3 | Low | `playback/playback.js` | A `tracklistChanged` event looks up the current track asynchronously; if the answer arrives after a newer `trackPlaybackStarted` event, it overwrites the track shown (by reading; reproduced against a mock server with the same logic on `dev/modernize`). |
| 4 | Low | `services/servers.js` `watch` | Discovered servers are broadcast as `servers:resolved`, but `ServersController` only listens for `servers:added` and `servers:removed`, so Zeroconf servers show up only after a refresh (by reading). |
| 5 | Low | `servers/view.html` | `ng-switch="settings.servers.length"` reads a scope variable that is never set, so the "add" button is never shown and an empty list offers "edit" instead; `orderBy: name` has no effect for the same reason (by reading). |
| 6 | Low | `web.py`, `www/manifest.json` | Templates are HTML-escaped, also in `manifest.json`: a `title` of `Rock & Roll` yields the name `Rock &amp; Roll`, and a backslash in the title yields invalid JSON. |
| 7 | Low | `services/router.js` | Issue #246: any deep link such as `#/library/...` is redirected to the default view on load (by reading; upstream PR #252 addresses it). |
| 8 | Low | `playback/playback.js` `previous` | The Mopidy call is not returned to `connection()`, so the request gets no timeout and its errors are not reported, unlike `next()` (by reading). |
| 9 | Low | `playback/playback.js` `MixerCtrl` | Issue #249: with `mixer = none` the volume slider is still shown and does nothing; `getVolume()` returning `null` is not handled (by reading). |
| 10 | Low | `pyproject.toml`, `MANIFEST.in` | Building the package without `npm run dist` succeeds and yields a wheel without the bundle and stylesheets (20 files); nothing checks that the client is present. |
| 11 | Low | `__init__.py`, `web.py` | pyright `standard` reports 2 errors: `config.read()` is passed a `str` instead of a `Path`, and `IndexHandler.static_url` overrides `RequestHandler.static_url` incompatibly. Blocks adding `pyright` to the envlist. |
| 12 | Info | `services/connection.js` `request` | The request timeout's `$timeout` is never cancelled, so every request triggers one more digest after the timeout, 15 s later by default (by reading). |
| 13 | Info | `web.py` `get_title` | `$port` falls back to `80` when the `Host` header has no port, also behind an HTTPS proxy. |
| 14 | Info | `package.json`, `bower.json` | `npm audit` reports 55 advisories (3 critical) in build and Cordova tooling. The shipped AngularJS 1.5 and Ionic 1.3.5 are end of life and not covered by it. |
| 15 | Info | `ui/menu.js` | Upstream PR #255 reports the app not responding after a menu entry opens a popup; not reproduced here, since the client was not run. |

## Tests — Gaps

| # | Priority | Finding |
|---|----------|---------|
| 1 | Medium | The client has no tests, and CI does not run `npm run lint`; the locale files are not checked for matching keys and placeholders (Code #1). |
| 2 | Low | Titles that need escaping (Code #6), IPv6 `Host` headers and the `?v=` version parameter of static files are untested, as is `Extension.setup()`. |
| 3 | Info | Two `DeprecationWarning`s ("Use ReleaseDate instead") come from `mopidy.types` at import time, not from this package. |

## Docs — Issues

| # | Priority | Location | Finding |
|---|----------|----------|---------|
| 1 | Low | `README.rst` | "create and edit playlists (requires Mopidy server v1.x)" predates the requirement of Mopidy 4 or later for the Web client. |
| 2 | Info | `www/app/settings/about.html` | The copyright reads 2015-2021, `README.rst` reads 2015-2025. |
| 3 | Info | `www/app/locale/*.js` | The keys "Consume mode", "Restart application" and "ServerError" are not referenced by any template or script; "ServerError" may be looked up by error name at run time. |

## Open Issues

Feature requests #237 (volume buttons) and #247 (theme option), and #243 (scrolling
while reordering in mobile browsers), were not examined. #248 (Google Play refuses to
install the app) and #253 (`play()` got an unexpected keyword argument `tl_track`)
concern released apps: every Mopidy call in this tree matches the signatures of
Mopidy 4.0.5, but the app was not run against a server.
