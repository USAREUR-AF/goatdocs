# Changelog, 5 December 2026: goatbuilder 0.16.0, a joining site uses its founder's identities, and a SPIRE agent that lost its identity gets a new one

goatbuilder 0.16.0 is published. The release to run is [0.18.6](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.18.6), the latest goatbuilder release, which carries everything here. A site that joins a goatnet now takes its shared secrets, its NetBird token and its certificate authority from its founder, and `join-node` refuses a joining site that would not end up as one of the goatnet's sites. A SPIRE agent whose stored identity can no longer be used is given a new join token on the next run, so it comes back by itself.

This entry covers all public [USAREUR-AF](https://github.com/USAREUR-AF) repositories, because a change in one usually lands with matching changes in others. It follows the entry for 3 to 5 December (goatbuilder 0.15.0) and starts where that entry stopped.

## In short

- **Run goatbuilder 0.18.6.** It carries 0.16.0, which holds everything merged since 0.15.0, including the joining-site changes the previous entry described as merged after 0.15.0 ([section 1](#1-goatbuilder-0160-carries-everything-merged-since-0150)).
- **A joining site no longer creates a NetBird admin of its own.** At phase 11 it uses its founder's NetBird token, and phase 13 gives its portal and id console the site's Postgres password ([section 2](#2-a-joining-site-uses-what-its-founder-already-has)).
- **A SPIRE agent that the server no longer accepts gets a new join token.** Before, a run treated any agent with stored data as attested, and the agent stayed down ([section 3](#3-a-spire-agent-recovers-by-itself)).
- **The postgres-spock image has room for a 16-site mesh of four databases.** The slot WAL cap is 4 GB, and a site without the disk for it is refused ([section 4](#4-room-for-a-larger-mesh)).
- **Offline installs and goatlite bundles work in more cases.** Docker installs offline with no bundle, and a bundle carries the apt files a server reads ([section 5](#5-offline-installs-and-bundles)).
- **A peering can stop trusting a CA of the partner's without waiting for the partner.** `goatbuilder federate rotate <partner> ca distrust` is built ([section 8](#8-a-peering-can-stop-trusting-a-partners-ca-without-waiting-for-the-partner)).

## What to do

| If you | Do this | Why |
|---|---|---|
| run goatbuilder | Install 0.18.6 and run it from a checkout of goatcore at the tag `goatbuilder/v0.18.6` | A release trusts a checkout at its own tag |
| run a postgres-spock site | Before deploying the new image, check that the site's disk holds the 4 GB slot WAL cap for each slot; the deploy refuses a site that does not (GB-585) | `max_slot_wal_keep_size` rose from 1 GB to 4 GB ([#2292](https://github.com/USAREUR-AF/goatcore/pull/2292)) |

## Who should read what

| If you | Read | Because |
|---|---|---|
| join a site to a goatnet | [2](#2-a-joining-site-uses-what-its-founder-already-has) | the joining site uses its founder's token and secrets |
| run a goatnet with SPIRE agents | [3](#3-a-spire-agent-recovers-by-itself) | agents that were off for a long time now come back on the next run |
| run postgres-spock | [4](#4-room-for-a-larger-mesh) | new replication limits and a disk check |
| stand up a site offline | [5](#5-offline-installs-and-bundles) | Docker and apt work offline in more cases |
| contribute code | [7](#7-gate-tests-and-tools) | a goatbuilder skill, and CI holds both CLI skills to their command trees |
| federate with a partner | [8](#8-a-peering-can-stop-trusting-a-partners-ca-without-waiting-for-the-partner) | a CA of the partner's can be distrusted without waiting for the partner |

Each pull request's page names its author and any co-authors.

---

## 1. goatbuilder 0.16.0 carries everything merged since 0.15.0

goatbuilder 0.16.0 carries every change merged since 0.15.0, and 0.18.6, the release to run, carries 0.16.0. Its release notes and `crates/goatbuilder/CHANGELOG.md` list each change.

| Change | What you see | PR |
|---|---|---|
| Our CA's rotation reads the term from the peering declaration | `announce` and `gap` read `term_days` from the declaration phase 3 reads | goatcore [#2274](https://github.com/USAREUR-AF/goatcore/pull/2274) |

The other changes in 0.16.0 merged after 0.15.0 and are described in the previous entry: `join-node`'s membership checks, a joining site's founder secrets and CA, bundles, `doctor`, and network taps on goatrope 0.4.1.

## 2. A joining site uses what its founder already has

A joining site shares one NetBird account with its founder. It no longer makes a first login, an admin and a service user of its own at phase 11; it uses the founder's NetBird token, as ADR 1274 requires.

| Change | What you see | PR |
|---|---|---|
| Phase 11 at a joining site | takes `<FOUNDER>_NB_API_TOKEN`; no `svc-<site>-netbird-infra` user is made | goatcore [#2287](https://github.com/USAREUR-AF/goatcore/pull/2287) |
| Phase 13 at a joining site | the portal and id console plays get the site's `postgres_superuser_password`, so their stores provision | goatcore [#2350](https://github.com/USAREUR-AF/goatcore/pull/2350) |
| A network-jump machine | needs its SPIRE trust domain (`site_dns_zone`), refused before any phase when missing (GB-589); its group carries its own pins | goatcore [#2321](https://github.com/USAREUR-AF/goatcore/pull/2321) |
| A joiner's cross-site rows | `generate-values.py` reads `inter_site_spock_peers` as a flow list too, so the rows get their peer | goatcore [#2353](https://github.com/USAREUR-AF/goatcore/pull/2353) |
| The VM harness | writes a joining site's `auth.<site>.<zone>` into the laptop's hosts file, where the site's Hydra sends a login | goatcore [#2354](https://github.com/USAREUR-AF/goatcore/pull/2354) |

## 3. A SPIRE agent recovers by itself

An agent that was off longer than its identity's lifetime, or that the server evicted, has stored data the server no longer accepts. A run of the spire role now checks the stored identity and gives such an agent a new join token, so it attests again.

| Change | What you see | PR |
|---|---|---|
| The agent's stored identity is checked | an unusable SVID gets a new join token on the next run | goatcore [#2325](https://github.com/USAREUR-AF/goatcore/pull/2325), [#2349](https://github.com/USAREUR-AF/goatcore/pull/2349) |
| An agent-only node's ledger row | is promoted, so `goatbuilder diff` and the acceptance row `deploy-ledgers-match-main` agree | goatcore [#2322](https://github.com/USAREUR-AF/goatcore/pull/2322) |

## 4. Room for a larger mesh

The postgres-spock image now fits a full mesh of 16 sites with four replicated databases. Each replication slot may hold up to 4 GB of WAL, and a deploy refuses a site whose disk cannot hold that.

| Change | What you see | PR |
|---|---|---|
| Replication limits | `max_replication_slots` and `max_wal_senders` 64, `max_worker_processes` 96, `max_slot_wal_keep_size` 4GB in `ops/postgres/spock/conf/postgresql.conf` | goatcore [#2292](https://github.com/USAREUR-AF/goatcore/pull/2292) |
| Reseeding a slot | a slot dropped after it was lost is rebuilt the way a lost slot is | goatcore [#2365](https://github.com/USAREUR-AF/goatcore/pull/2365) |

## 5. Offline installs and bundles

An offline run now installs what it needs in two cases that failed before. A goatlite's bundle also carries only what its run declares.

| Change | What you see | PR |
|---|---|---|
| Docker offline, no bundle | with `GOAT_DEPLOY_OFFLINE=1` and no site bundle, Docker comes from its internet source (GB-591) | goatcore [#2334](https://github.com/USAREUR-AF/goatcore/pull/2334) |
| The bundle's apt mirror | holds `Translation-en`, `cnf/Commands-<arch>` and `dep11/Components-<arch>.yml`, which a server's apt reads | goatcore [#2337](https://github.com/USAREUR-AF/goatcore/pull/2337) |
| A goatlite's bundle | carries only the downloads its run declares, read from the values its render writes | goatcore [#2338](https://github.com/USAREUR-AF/goatcore/pull/2338) |

## 6. Sites cut apart agree when they meet again

These changes are for a goatnet whose sites keep working while cut off from each other. Each makes two sites settle on the same records when the link returns.

| Change | What you see | PR |
|---|---|---|
| A hub's re-stamp of a slot | holds against an enrolment the owner made before it saw the re-stamp | goatcore [#2170](https://github.com/USAREUR-AF/goatcore/pull/2170) |
| Two orgs with one prefix | both kept at both sites; the prefix is one entry in each site's resolution queue | goatcore [#2300](https://github.com/USAREUR-AF/goatcore/pull/2300) |
| The portal away from the hub | accepts a write route only when every write class it names is open in `island_write_classes` | goatcore [#2331](https://github.com/USAREUR-AF/goatcore/pull/2331) |
| An API key whose org is gone | authenticates no one (test) | goatcore [#2316](https://github.com/USAREUR-AF/goatcore/pull/2316) |
| The partition drill | cuts, admits, enrols, heals and checks agreement, tested against stand-ins; its preflight requires only the write classes the drill names | goatcore [#2304](https://github.com/USAREUR-AF/goatcore/pull/2304), [#2326](https://github.com/USAREUR-AF/goatcore/pull/2326) |

## 7. Gate, tests and tools

| Change | What you see | PR |
|---|---|---|
| A goatbuilder skill | `.claude/skills/goatbuilder/`; CI holds it and the goat-cli skill to each binary's command tree | goatcore [#2348](https://github.com/USAREUR-AF/goatcore/pull/2348) |
| The goatbuilder gate page | freezes nothing at the closing 0.x release; rows I2, I6 and I7 are measured | goatcore [#2336](https://github.com/USAREUR-AF/goatcore/pull/2336), [#2369](https://github.com/USAREUR-AF/goatcore/pull/2369), [#2364](https://github.com/USAREUR-AF/goatcore/pull/2364), [#2363](https://github.com/USAREUR-AF/goatcore/pull/2363) |
| ADR 1296 | Accepted: the admin stores share one database, one schema each, and the ADR states each site's downtime for the move. No role uses it until a later change switches it on | goatcore [#2358](https://github.com/USAREUR-AF/goatcore/pull/2358), [#2360](https://github.com/USAREUR-AF/goatcore/pull/2360) |
| The portal store | an install that leaves a function's `search_path` unpinned is refused (test) | goatcore [#2324](https://github.com/USAREUR-AF/goatcore/pull/2324) |

## 8. A peering can stop trusting a partner's CA without waiting for the partner

When a CA of the partner's may be compromised, a peering can now stop trusting it without waiting for the partner. The command was refused as not built (GB-189) and now runs.

| Change | What you see | PR |
|---|---|---|
| Distrust | `goatbuilder federate rotate <partner> ca distrust --fingerprint <sha256>`; the fingerprint must be a CA the agreement on disk names for the partner | goatcore [#2329](https://github.com/USAREUR-AF/goatcore/pull/2329) |
| An edge that mounts the partner's CA file | distrust removes the CA from that file too, and the edge role refuses a mounted file that still holds a distrusted CA | goatcore [#2361](https://github.com/USAREUR-AF/goatcore/pull/2361) |
| The key-rotation scenario | rotates the signing key and runs the partner's step after it, our side carries on from phase 5, and it drives `ca distrust` on a CA the partner announced (gate row B3) | goatcore [#2352](https://github.com/USAREUR-AF/goatcore/pull/2352), [#2367](https://github.com/USAREUR-AF/goatcore/pull/2367), [#2332](https://github.com/USAREUR-AF/goatcore/pull/2332) |

## 9. Still in progress

These areas are moving now. Status words are the ones the repositories use.

| Area | State | Watch |
|---|---|---|
| The goatbuilder gate | **Open**: rows close on the 0.x release that closes the gate | goatcore `docs/design/goatbuilder-v1-gate.md` |

## About this entry

- **Window.** Pull requests merged from 5 December 2026, 11:25 UTC (where the previous entry stopped) to 5 December 2026, 15:10 UTC (the goatbuilder 0.16.0 release, [#2368](https://github.com/USAREUR-AF/goatcore/pull/2368)), in every public USAREUR-AF repository.
- **What "merged" means here.** A change is described as part of goat only when it merged into a repository's default branch. A pull request merged into any other branch is reported as in review.
- **The weekly listing.** [`weekly/`](weekly/INDEX.md) lists every merged pull request by kind, one page per ISO week, generated with no person or model in the loop. Written entries explain; the weekly listing is the complete record.
