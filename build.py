#!/usr/bin/env python3
"""Generate lexicons.html, and the moved-address copies, from ./lexicons.

lexicons/ is the cultureblocs-string lexicons package, pinned in
lexicons.lock and written by scripts/sync_lexicons.py, so the page is built
from the same files the String validates against. To upgrade: change `ref`
and `version` in lexicons.lock, then

    python scripts/sync_lexicons.py
    python build.py

Until 11 Dec 2026 the files were served flat (/lexicons/bead.json). Those
addresses still answer, via rewrites in vercel.json, with copies written
here to lexicons-moved/: the current schema, plus a top-level description
saying where it now lives.
"""
import html
import json
import shutil
from pathlib import Path

PKG = Path("lexicons")
OURS = PKG / "com/cultureblocs"
MOVED = Path("lexicons-moved")
SITE = "https://cultureblocs.com"

ORDER = ["com.cultureblocs.bead", "com.cultureblocs.annotation",
         "com.cultureblocs.strand", "com.cultureblocs.creative.profile",
         "com.cultureblocs.creative.work", "com.cultureblocs.creative.connection",
         "com.cultureblocs.place.profile", "com.cultureblocs.place.lineup",
         "com.cultureblocs.offer",
         "com.cultureblocs.venue.profile", "com.cultureblocs.venue.lineup",
         "com.cultureblocs.venue.listing", "com.cultureblocs.defs"]
ESC = html.escape


def type_label(schema: dict) -> str:
    t = schema.get("type", "?")
    if t == "ref":
        return f'ref → {schema["ref"]}'
    if t == "union":
        return "union: " + " | ".join(schema.get("refs", []))
    if t == "array":
        inner = type_label(schema.get("items", {}))
        return f"array of {inner} (max {schema['maxLength']})" if "maxLength" in schema else f"array of {inner}"
    if t == "string":
        bits = ["string"]
        if schema.get("format"):
            bits.append(schema["format"])
        if schema.get("maxGraphemes"):
            bits.append(f"≤{schema['maxGraphemes']}")
        return " · ".join(bits)
    return t


def prop_rows(properties: dict, required: list[str]) -> str:
    rows = []
    for name, schema in properties.items():
        req = '<span class="req">✱</span> ' if name in required else ""
        note = ESC(schema.get("description", ""))
        kv = schema.get("knownValues")
        if kv:
            note = (note + " " if note else "") + "Known values: " + ", ".join(kv) + "."
        rows.append(
            f'<tr><td class="n">{req}{ESC(name)}</td>'
            f'<td class="t">{ESC(type_label(schema))}</td>'
            f"<td>{note}</td></tr>")
    return "".join(rows)


def render_def(name: str, d: dict) -> str:
    if d.get("type") == "record":
        rec = d["record"]
        head = f'<h4>record · key: {ESC(d.get("key", "tid"))}</h4>'
        props, req = rec.get("properties", {}), rec.get("required", [])
    else:
        head = f"<h4>object · #{ESC(name)}</h4>"
        props, req = d.get("properties", {}), d.get("required", [])
    desc = f'<p class="desc">{ESC(d.get("description", ""))}</p>' if d.get("description") else ""
    table = ("<table><thead><tr><th>field</th><th>type</th><th>notes</th></tr></thead>"
             f"<tbody>{prop_rows(props, req)}</tbody></table>") if props else ""
    return head + desc + table


def render_lexicon(doc: dict) -> str:
    out = [f'<div class="lex" id="{doc["id"].replace("com.cultureblocs.", "").replace(".", "-")}">',
           f'<h3>{ESC(doc["id"])}</h3>']
    main = doc["defs"].get("main")
    if main and main.get("description"):
        out.append(f'<p class="desc">{ESC(main["description"])}</p>')
    if main:
        out.append(render_def("main", main))
    for name, d in doc["defs"].items():
        if name != "main":
            out.append(render_def(name, d))
    out.append("</div>")
    return "\n".join(out)


def main() -> None:
    docs = {}
    for f in PKG.rglob("*.json"):
        doc = json.loads(f.read_text())
        if isinstance(doc, dict) and "id" in doc and "defs" in doc:   # not manifest.json or index.json
            docs[doc["id"]] = doc
    body = "\n".join(render_lexicon(docs[k]) for k in ORDER if k in docs)
    version = json.loads((PKG / "manifest.json").read_text())["version"]
    write_moved()
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The format — CultureBlocs</title>
<meta name="description" content="The com.cultureblocs.* lexicons: open schemas for cultural records, plus how they change.">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<nav>
  <a class="mark" href="/">Culture<span>Blocs</span></a>
  <a class="item" href="/lexicons.html" aria-current="page">Format</a>
  <a class="item" href="/apps.html">Tools</a>
  <a class="item" href="/howto.html">How to</a>
  <a class="item" href="/events/">Listings</a>
  <a class="item" href="/meetup.html">Meetup</a>
</nav>
<main>
  <div class="hero"><h1>The format.</h1>
  <p class="lede">Ten small <a href="https://atproto.com/guides/lexicon">ATProto
  lexicons</a> under <code>com.cultureblocs.*</code>: beads, strands and
  annotations; creative profiles, works and connections; place profiles,
  line-ups and offers. Events themselves use the shared community calendar format,
  <code>community.lexicon.calendar.event</code>, which we don't own and don't
  fork. These schemas are anchored to this domain, which is what makes them
  citable. The same shapes describe a record on a device, in a String, or
  published to the network; privacy depends on where a record lives, not on its
  schema.</p>
  <p class="narrow"><b>How these change.</b> This is version
  <b>{version}</b> of the package. Versions follow semver, read for schemas:</p>
  <ul class="narrow">
    <li>a new optional field or record type is a minor version;</li>
    <li>a change to descriptions only is a patch;</li>
    <li>anything that would make an existing record invalid is never done to a published name: it gets a new name.</li>
  </ul>
  <p class="narrow">Fields are added, not removed. A shape that has been replaced stays published, so records written with it still resolve. So far:</p>
  <ul class="narrow">
    <li><code>venue.listing</code>, replaced by the shared calendar event plus a line-up;</li>
    <li><code>venue.profile</code> and <code>venue.lineup</code>, replaced by <code>place.profile</code> and <code>place.lineup</code>, which cover rehearsal rooms, studios, suppliers and shops as well as venues;</li>
    <li><code>defs#workRef</code>, replaced by <code>defs#ref</code>.</li>
  </ul>
  <p class="narrow">Every change is in the <a href="https://github.com/geocontrol/cultureblocs-string/blob/main/lexicons/CHANGELOG.md">changelog</a>. The latest, 1.2.0, lets a source name the <a href="#sources">app a record was published with</a>.</p>
  <p class="narrow"><b>The files.</b> The schema files are the versioned package, served as they are in the source repository: <a href="/lexicons/com/cultureblocs/bead.json"><code>/lexicons/com/cultureblocs/bead.json</code></a> and so on. <a href="/lexicons/index.json"><code>/lexicons/index.json</code></a> lists them all, and <a href="/lexicons/manifest.json"><code>/lexicons/manifest.json</code></a> gives the version and each file's hash. Until 11 December 2026 they were served one level flatter (<code>/lexicons/bead.json</code>). Those addresses still work: each copy says where the file moved, and carries a <code>Link: rel="successor-version"</code> header. Please update any link to them. To use the schemas in code, pin a release instead (see the <a href="https://github.com/geocontrol/cultureblocs-string/tree/main/lexicons">package README</a>).</p>
  <p class="meetup-meta">resolve it yourself: <code>_lexicon.cultureblocs.com</code>
  → <code>did:plc:l3726um33xesakwqhjkkpoet</code> → e.g.
  <code>at://cultureblocs.com/com.atproto.lexicon.schema/com.cultureblocs.bead</code></p>
  <p class="meetup-meta">personal record:
    <a href="#bead">bead</a> · <a href="#annotation">annotation</a> ·
    <a href="#strand">strand</a><br>creative identity:
    <a href="#creative-profile">creative.profile</a> ·
    <a href="#creative-work">creative.work</a> ·
    <a href="#creative-connection">creative.connection</a> ·
    <a href="/ns/creativeid">Linked Data terms</a><br>places and offers:
    <a href="#place-profile">place.profile</a> ·
    <a href="#place-lineup">place.lineup</a> ·
    <a href="#offer">offer</a><br>deprecated:
    <a href="#venue-profile">venue.profile</a> ·
    <a href="#venue-lineup">venue.lineup</a> ·
    <a href="#venue-listing">venue.listing</a><br>
    <a href="#defs">shared defs</a> ·
    <a href="#sources">sources</a> —
    fields marked <span class="req">✱</span> are required</p></div>
{body}
  <section>
    <h2 class="sec">Design notes</h2>
    <p><b>Self-assertion is the normal state.</b> A creative's profile and
    work claims live in their own repository; that is the claim. A work
    record proves one narrow, honest thing — this claim was made on this
    date by the holder of this repository — which is enough to tag work as
    yours and to be referenced by everything further up the stack. Industry
    metadata, scene-specific layers and commercial registrations belong in
    other namespaces that <em>reference</em> these records rather than
    growing them. Attestation is an optional overlay: when two parties
    independently point at each other, a reader can compute a verified
    relationship; unattested records are ordinary, not deficient.</p>
    <p><b>Places stay small — and we do not own the event.</b> Nights are
    published as
    <a href="https://lexicon.community/lexicons/">community.lexicon.calendar.event</a>,
    the shared event record of the open social web, so a venue's programme
    appears in every calendar app that speaks it rather than only in ours.
    Our own <code>place.lineup</code> is a layer over that shared record,
    carrying only what it does not — who is on, works shown — and referencing
    it by strongRef. <code>venue.listing</code>, <code>venue.profile</code>
    and <code>venue.lineup</code> are deprecated and kept published so old
    records stay resolvable. An RSVP on an event says
    <em>I'm going</em>; a bead pointing at the same event says <em>I was
    here</em> — two tenses, one record, different apps.</p>
    <p><b>People have an area; places have an address.</b> A creative says
    where they are based the way a person would — Lewisham, Frome, Brighton —
    as a <code>defs#areaRef</code>, which carries a Wikidata identifier and
    national area codes but never coordinates. A street address belongs only
    in <code>place.profile</code>, and only for spaces the public can visit or
    book; someone working from a home studio is a person with an offer, not a
    place. Offers are their own records because they come and go: a status
    can be paused and reopened on the same record, and an expiry date lets
    stale offers drop out without anyone tidying up.</p>
    <p><b>What an entry is about is data, not prose.</b> A narrative can
    say that the book was Ben Pester’s <em>The Expansion Project</em>, that it
    rhymes with <em>Severance</em>, and that its ancestry runs back through the
    SF New Wave — all of it legible to a reader and invisible to everything
    else. Prose does not join: two people write two paragraphs about the same
    film and there is no common key in either record. <code>refs</code> is that
    key — a small array beside the text naming what the entry is about
    (<code>role: subject</code>) and what it reaches for
    (<code>role: mention</code>). The text is never rewritten: no wikilinks, no
    inline markup, and a reader that ignores refs renders the entry correctly.
    The anchor into the text is a UTF-8 byte range with the same field names as
    <a href="https://atproto.com/blog/create-post#rich-text-facets">app.bsky.richtext.facet</a>,
    because anyone who has implemented facets has implemented most of this.
    Subject versus mention is the whole relation vocabulary, deliberately:
    <code>influencedBy</code> and friends are where twenty years of semantic web
    effort went, and the cheap distinction captures nearly all of the value —
    a mention is not a watch, not a read, not an attendance.</p>
    <p><b>The work and the manifestation are different things.</b> Two people
    log the same film; the work ref is what connects them, and
    <code>presentation</code> — IMAX 70mm against a streaming rip, a
    Peckhamplex screening against a living room — is often why they
    disagree. Record at the level the person knew: “I read <em>The Left Hand
    of Darkness</em>” is a complete claim and nobody should be made to pick an
    edition, but capture the edition when they do know it, because an index can
    generalise upward and never downward. <code>presentation.venueRef</code> is a
    reference to a venue and carries no coordinates; <code>subject</code>’s
    place ref remains where-you-were, with geo, stripped to its name on the way
    out. The two can name the same building; only one can ever carry a
    coordinate.</p>
    <p>Records reference artworks by stable external identity (Wikidata QIDs,
    institution accession numbers, Linked Art URIs, ISBNs) with a descriptive
    fallback — works are referenced, never owned. A person ref publishes only
    when it already carries a DID or a public identifier, so no one is ever
    matched by name alone. Coordinate fuzzing is a schema concept
    (<code>geo.precision</code>), not an app afterthought. <code>knownValues</code>
    on <code>kind</code> is advisory, so the vocabulary can grow without breaking
    old records. <code>defs#workRef</code> is deprecated in favour of
    <code>defs#ref</code> and stays published so old records resolve. Event and
    calendar shapes are deliberately absent: for those we
    interoperate with the
    <a href="https://github.com/lexicon-community">Lexicon Community</a> calendar
    work rather than fork it.</p>
    <p id="sources"><b>Every fact can say where it came from.</b> Since 1.1.0, every current record type can carry <code>sources</code>: a short list of <code>defs#source</code> entries.</p>
    <ul>
      <li><b>Three roles.</b> A <code>source</code> is where the information originated: the venue's own website, a press release, a catalogue. A <code>via</code> is how it reached the author: a gallery's mailing list, a friend's post, an aggregator. A <code>client</code> (since 1.2.0) is the app the author used to write and publish the record.</li>
      <li><b>Apps can say they were there.</b> A musician who publishes a profile from a partner service, starting from the name and bio it pre-fills, gets two entries: the service's profile page as a <code>source</code>, and the service as the <code>client</code>. A fan's check-in made by tapping a card names the card's app as <code>client</code> only, because the fan was the one who was there. It's a claim made by the app, not proof: the record still belongs to the author's account.</li>
      <li><b>What it holds.</b> A source can point at a web page, or at another published record by strongRef, so a listing copied from someone else's bead credits it. It can also state the terms the information is under (an SPDX id such as <code>CC-BY-4.0</code>, or a link) and when it was read.</li>
      <li><b>Why it matters.</b> Arts information goes stale and gets copied. A reader who can see that a time came from the organiser's announcement last Tuesday knows how far to trust it. A tool that gathers listings can show its working instead of asking to be believed.</li>
      <li><b>People stay private.</b> A person is named as a source only by an account they chose to make public (a DID). "Via a friend" stays on the author's own String, and the publishing strip removes it on the way out.</li>
      <li><b>It's optional.</b> A record without sources is not deficient.</li>
    </ul>
    <p><b>Beyond AT Protocol.</b> Today these records live in AT Protocol
    accounts. Publishing the same records as linked data on an ordinary website,
    over ActivityPub, or in Solid pods is being looked into. Nothing ships
    yet.</p>
  </section>
</main>
<footer><div class="inner">
  cultureblocs.com maintains the <code>com.cultureblocs.*</code> schemas ·
  a <a href="https://geekyoto.com">geekyoto</a> project ·
  <a href="https://github.com/Geocontrol">source on GitHub</a> ·
  <a href="/privacy.html">privacy</a>
</div></footer>
</body>
</html>
"""
    Path("lexicons.html").write_text(page)
    print(f"lexicons.html written ({len(docs)} lexicons)")


def write_moved() -> int:
    """The old flat addresses: each com.cultureblocs file at its pre-move path
    under lexicons-moved/, with a top-level description (a standard Lexicon
    field, so the copy stays a valid lexicon) pointing at the new address."""
    if MOVED.exists():
        shutil.rmtree(MOVED)
    n = 0
    for f in sorted(OURS.rglob("*.json")):
        rel = f.relative_to(OURS).as_posix()
        doc = json.loads(f.read_text())
        note = (f"MOVED: this address ({SITE}/lexicons/{rel}) is kept so old links work. "
                f"The file now lives at {SITE}/lexicons/com/cultureblocs/{rel}, in the "
                f"versioned package; see {SITE}/lexicons.html. Please update your link.")
        moved = {"lexicon": doc["lexicon"], "id": doc["id"],
                 "description": note + (" " + doc["description"] if doc.get("description") else ""),
                 **{k: v for k, v in doc.items() if k not in ("lexicon", "id", "description")}}
        out = MOVED / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(moved, indent=2, ensure_ascii=False) + "\n")
        n += 1
    return n


if __name__ == "__main__":
    main()
