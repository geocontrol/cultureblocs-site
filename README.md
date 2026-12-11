# cultureblocs.com

Static site for CultureBlocs: the com.cultureblocs.* schema commons, the
apps built on it, and the London meetup.

The `place.profile`, `place.lineup` and `offer` lexicons, `defs#areaRef`,
and CreativeID's `basedIn`/`activeIn` fields were added for
[Culture Catalogue](https://github.com/geocontrol/culture-catalogue), a
separately branded directory of creative people and places built on
CultureBlocs data. lexicons.html documents them, and lists
`venue.profile` and `venue.lineup` as deprecated.

    index.html / apps.html / howto.html /
      meetup.html                          hand-written pages
    lexicons.html                          GENERATED — do not edit by hand
    build.py + lexicons/ (synced package)  regenerate: python build.py
    lexicons.lock, scripts/sync_lexicons.py  pin and sync the lexicons package
    lexicons-moved/                        GENERATED — old flat addresses, with a moved note
    cultureblocs-strands.js                the strand embed component
    meetup/strands.json                    (future) published meetup strands
    wall/                                  one actor's published cultureblocs, newest
                                           first, one URL per strand (/wall/<handle>/
                                           and /wall/<handle>/<rkey>). Reads the actor's
                                           own PDS in the browser; needs the /wall/
                                           rewrites in vercel.json.
    events/                                event directories. events/index.html lists them;
                                           each directory is a folder (events/<name>/) with
                                           an index.html and an events.json listing which
                                           community.lexicon.calendar.event records belong
                                           to it. The page draws the listing at once, then
                                           redraws from the publisher's repo (data-actor).
    events/<dir>/<slug>/                   GENERATED per-event pages + og.png link cards
                                           (python3 tools/events/build_event_pages.py)
    went/                                  "I went": sign in with ATProto OAuth and write a
                                           visit bead (subject = the event's strongRef) to
                                           your own repo, optionally with a Bluesky post.
                                           Own client-metadata.json, so it must stay at
                                           https://www.cultureblocs.com/went/ (see pocket/README).
    events/who.js, events/lib/went.js      "who went": beads pointing at an event, found via
                                           Constellation's public backlink index and read
                                           from each author's own PDS. No server of ours.
    events/hidden.json                     beads, posts (at:// URIs) or DIDs the site and
                                           feeds won't show
    feeds/feeds.json                       Bluesky custom feeds served from this site — one
                                           entry per feed (Frieze Week first)
    api/xrpc/*.js                          the feed service: Vercel edge functions for
                                           getFeedSkeleton / describeFeedGenerator, reached
                                           at /xrpc/... via rewrites. Stateless: asks
                                           Constellation + Bluesky search, merges, pages.
    .well-known/did.json                   did:web:www.cultureblocs.com, the feed service's
                                           identity (must match feeds.json; a test checks)
    beads/                                 "My beads": sign in with ATProto OAuth and see, search,
                                           edit, delete and make your own beads, from any device.
                                           Not local-first: it works on the account directly.
                                           Edits lay only the form's changes over the stored
                                           record (fields it doesn't show survive) and are sent
                                           with swapRecord, so a bead changed elsewhere is never
                                           overwritten. Its own OAuth client
                                           (beads/client-metadata.json, store "beads") and an
                                           installable PWA shell (beads/sw.js — bump V on deploy).
                                           Logic in beads/lib/model.js, tested:
                                           node --test 'beads/test/*.test.mjs'
    persona/                               "My creative persona": sign in with ATProto OAuth and
                                           publish one com.cultureblocs.creative.profile (rkey self)
                                           to your own repo: name, about, disciplines, based in,
                                           website. The no-install version of CreativeID Studio's
                                           profile; anything the form doesn't show is kept. Own
                                           OAuth client (persona/client-metadata.json, store
                                           "persona"). Logic in persona/lib/profile.js, tested:
                                           node --test 'persona/test/*.test.mjs'
    week/                                  "My week": one person's beads for a directory
                                           (?dir=&who=), publishable as a strand. Its own
                                           OAuth client (week/client-metadata.json).
    events/<dir>/report/ + events/report.js live report: people, beads, per event/day,
                                           pairs, notes, + the how-it-was-built case study
    privacy.html                           the policy every OAuth client here points at
    start/                                 "Start": the onboarding journey for people invited to try
                                           CultureBlocs. Welcome → account (sign in, or pick
                                           Bluesky/Blacksky/Eurosky with suggested handles) → make
                                           (creative profile + works, a venue or gallery as a
                                           place.profile with its address, or an organisation
                                           without premises as its own CreativeID based in its
                                           town; calendar event, quick note bead) → bookmarkable
                                           tools. Hash-routed (#venue, #event, #note work as
                                           standalone tools). Own OAuth client
                                           (start/client-metadata.json, store "start"); on
                                           127.0.0.1 it signs in as a loopback client instead.
                                           start/invite.html builds personalised links
                                           (?i= base64url JSON: name, path, message, from — not
                                           secret, nothing stored). Record builders in
                                           start/lib/records.js: node --test 'start/test/*.test.mjs'
    start/creative-newham/                 Start, Creative Spaces Symposium edition (Creative Newham,
                                           3 Nov 2026). Guide → account → CreativeID → organisation
                                           (in its own account; offers to switch and back) → first bloc
                                           → "I was there" bead pointing at the symposium record, with
                                           session chips and an optional Bluesky post → Offers and Needs
                                           boards → tools. Own OAuth client (store "newham").
                                           The boards are Bluesky posts tagged #CreativeNewhamOffer /
                                           #CreativeNewhamNeed, collected by the cn-offers / cn-needs
                                           feeds in feeds/feeds.json and read back through our own
                                           getFeedSkeleton. The form warns on emails, phone numbers,
                                           postcodes and street addresses, and needs a "this is public"
                                           tick. Hide a post with events/hidden.json. Logic in
                                           start/creative-newham/lib/board.js:
                                           node --test 'start/creative-newham/test/*.test.mjs'
                                           Event record: python3 tools/events/build_newham_events.py,
                                           publish --file events/creative-newham-symposium/events.json,
                                           build_event_pages.py --dir creative-newham-symposium.
                                           Short link: cultureblocs.com/w/cn
    ns/creativeid.{html,ttl,jsonld}        GENERATED — the creativeid: Linked Data vocabulary
                                           (namespace https://www.cultureblocs.com/ns/creativeid#).
                                           Edit tools/ns/build_creativeid.py, then run it; --check
                                           fails if the files are stale. /ns/creativeid answers
                                           HTML, Turtle or JSON-LD by Accept header (vercel.json).
                                           Terms are only ever added, never removed or redefined.
    tools/events/                          build + publish scripts for the Frieze Week
                                           records (see "Event directories" below)

Deploy: push to GitHub, import into Vercel as a plain static project (no
framework, no build step needed — lexicons.html is committed). To update
schema docs: lexicons/ is the cultureblocs-string lexicons package, pinned
in lexicons.lock and never edited here. Change `ref` and `version` in the lock
to the new `lexicons-vX.Y.Z` tag (read its CHANGELOG), then:

    python scripts/sync_lexicons.py    # writes lexicons/, checked against its manifest
    python build.py                     # lexicons.html, and lexicons-moved/

CI runs `sync_lexicons.py --check` (.github/workflows/lexicons.yml).
`lexicons-moved/` serves the pre-11-Dec-2026 flat addresses
(`/lexicons/bead.json`) through rewrites in vercel.json, each with a note
on where the file moved; it is generated, so don't edit it.

The nav lives in several places — index.html, apps.html, experiments.html,
howto.html, meetup.html, privacy.html, went/index.html, build.py's page template,
events/index.html, each events/<name>/index.html, and the NAV string in
tools/events/build_event_pages.py. Adding a top-level page means editing all of
them. (experiments.html is not in the nav itself; it is linked from the homepage,
apps.html and howto.html.)

Publishing meetup beads later: from the cultureblocs-string repo,
    python scripts/export_public.py export <strand-id> --out <this-repo>/meetup
and the embed on meetup.html picks it up.

Tests (the wall's pure and injectable modules):

    node --test 'wall/test/*.test.mjs'

The wall's boot module (wall.js) is impure and not tested; verify it parses as an ES
module before deploy:

    node --input-type=module --check < wall/wall.js

Event directories:

    python3 tools/events/build_frieze_events.py      # regenerate the listing
    python3 tools/events/publish_frieze_events.py    # dry run against @cultureblocs.com
    python3 tools/events/publish_frieze_events.py --apply
    python3 tools/events/sync_from_repo.py           # pull DID URIs + CIDs from the live repo
    python3 tools/events/build_event_pages.py        # per-event pages and link-card images
    python3 tools/events/build_cards.py              # printable QR cards (pip install segno)
                                                     # -> /events/<dir>/cards/, 8 per A4 sheet

    python3 tools/events/build_paris_events.py       # Paris Art Week listing
    python3 tools/events/publish_frieze_events.py --file events/paris-art-week/events.json
    python3 tools/events/build_event_pages.py --dir paris-art-week

    python3 tools/events/build_lff_events.py         # London Film Festival listing
    python3 tools/events/publish_frieze_events.py --file events/london-film-festival/events.json
    python3 tools/events/build_event_pages.py --dir london-film-festival

    python3 tools/events/build_peckham_events.py     # Peckham Digital listing
    python3 tools/events/publish_frieze_events.py --file events/peckham-digital/events.json
    python3 tools/events/build_event_pages.py --dir peckham-digital

    python3 tools/events/build_games_transformed_events.py   # Games Transformed listing
    python3 tools/events/publish_frieze_events.py --file events/games-transformed/events.json
    python3 tools/events/build_event_pages.py --dir games-transformed

    python3 tools/events/build_meetup_events.py      # CultureBlocs meetups (unlisted; home /meetup.html)
    python3 tools/events/publish_frieze_events.py --file events/cultureblocs-meetups/events.json
    python3 tools/events/build_event_pages.py --dir cultureblocs-meetups
QR / short link for a meetup: cultureblocs.com/w/meetup/<slug> → the I went composer.

Peckham Digital is a week-shaped directory read from the festival's Ticket Tailor
box office. It adds a Workshops filter (categories workshop and office-hours),
alongside meetup (Talks & film) and tour (Exhibitions); the chip only appears
where a listing has such events, so the other directories are unchanged.

Games Transformed is a week-shaped directory read from the festival's Ticket
Tailor page (programme saved in tools/events/games_transformed_2026_source.txt).
It adds a Games & play filter (videogame, analogue-game, game-session, family)
and files panels under Talks & film. The festival publishes no session times,
so sessions are date-only records that show "Time tbc"; edit and republish them
when a timetable appears.

A film festival is a different shape from an art week: meta.layout "films"
draws one entry per film, A–Z or by day, from site-only `film` (credits) and
`screenings` kept beside each record in events.json. One record per film runs
from its first screening to the end of its last; a short carries its
programme's screenings. The festival's source facts are in
tools/events/lff_2026_source.txt — edit that, then rebuild.

A gallery is a third shape: meta.layout "gallery" draws On now / Opening soon /
Talks & events / Recently (events/lib/gallery.js) instead of day by day. The
Serpentine's page is unlisted at /gallery/london/serpentine/ (meta.home) — not in
the nav or on events/index.html — while its data and per-event pages stay in
events/serpentine-galleries/ so "I went", My week and publishing work unchanged;
/events/serpentine-galleries/ redirects to the gallery page.

    python3 tools/events/build_serpentine_events.py  # Serpentine listing
    python3 tools/events/publish_frieze_events.py --file events/serpentine-galleries/events.json
    python3 tools/events/build_event_pages.py --dir serpentine-galleries

Its listing also carries what a bead-minting app needs beside each record —
meta.venues (address, coordinates, hours), each entry's venue, beadKind, `about`
(the exhibition a talk belongs to) and people — plus meta.placeProfile, the
com.cultureblocs.place.profile a gallery could publish from its own account.

What a directory calls being there is meta.verb ({"button": "I saw",
"past": "saw"}); without it, "I went". The button, the composer, the default
post, the counts and the event pages all follow it (events/lib/verb.js).

Deleting records from an account (dry run unless --apply; app password):

    python3 tools/delete_records.py 'com.cultureblocs.*'
    python3 tools/delete_records.py community.lexicon.calendar.event --rkey <rkey> --apply

Deleting a published event breaks beads that point at it; to hide one from
the site instead, add it to events/hidden.json.

A directory's times are read in its own zone: meta.tz in events.json (an IANA
name, e.g. "Europe/Paris"); without it, Europe/London. The page, "I went" and
the per-event pages all follow it. Write each record's offset for its date —
Paris is +02:00 until 03:00 on 25 Oct 2026 and +01:00 after (the build checks).

Rebuilding the listing keeps DID URIs, and keeps CIDs for records that haven't
changed. After editing an event: build, publish --apply, build_event_pages, commit.

Publishing needs ATP_HANDLE and ATP_APP_PASSWORD (an app password) in the
environment, and writes DID-based URIs and CIDs back into the listing — commit
it afterwards. Edits to published records show on the page without a deploy;
adding or removing an event from a directory is a listing change and does.

A new directory: copy events/frieze-week-london/index.html to events/<name>/,
write its events.json (meta needs name, directory, tag, repo, collection), set
data-dir on the page, run build_event_pages.py --dir <name>, add a card to
events/index.html and a redirect for /events/<name> in vercel.json. "I went"
works for it with no further change.

    node --test 'events/test/*.test.mjs' 'went/test/*.test.mjs' 'week/test/*.test.mjs' 'feeds/test/*.test.mjs'
    node --input-type=module --check < events/events.js
    node --input-type=module --check < went/went.js

Bluesky feeds:

    # 1. deploy (merge to main), then check:
    curl https://www.cultureblocs.com/.well-known/did.json
    curl https://www.cultureblocs.com/xrpc/app.bsky.feed.describeFeedGenerator
    # 2. publish the feed record(s) to @cultureblocs.com (needs an app password):
    python3 tools/feeds/publish_feeds.py            # dry run
    python3 tools/feeds/publish_feeds.py --apply

A new feed: add an entry to feeds/feeds.json (rkey, displayName ≤24 chars,
description ≤300, avatar, and sources: directory / tags / queries), deploy,
publish. No code changes.

    node --test 'feeds/test/*.test.mjs'
