# Changelog, 3 to 5 December 2026: goatbuilder 0.15.0, only one person can change a goatnet at a time, and joining a site checks everything before touching a machine

goatbuilder 0.15.0 is published, and it is the release to run. A goatnet now has a lock: only the person who has taken it can change the goatnet, and every goatbuilder command that changes one checks the lock first. When you add a site, goatbuilder now checks in seconds, before it touches any machine, the problems that used to stop the run twenty to forty minutes in. A site with no internet connection can now be built from a folder prepared in advance that holds the site's container images, its operating-system packages and the programs it downloads. Our own certificate authority (CA) can be replaced on a link to a partner goatnet without a break in trust. And a security fix: when the main site cuts off another site, the cut now also stops that site's user accounts and logins from copying (GitHub security advisory GHSA-3cxf-qw62-4vw7).

This entry covers all public [USAREUR-AF](https://github.com/USAREUR-AF) repositories, because a change in one usually lands with matching changes in others. It covers everything since goatbuilder 0.11.0: releases 0.11.1, 0.12.0, 0.13.0, 0.14.0 and 0.15.0, and what merged after 0.15.0. It follows [the entry for 16 November to 4 December](2026-12-04-goatbuilder-0-12-checked-deploys-joining-sites.md), which also described 0.11.1 and 0.12.0; those two releases are repeated here so that one page covers the whole step from 0.11.0.

## In short

- **Run goatbuilder 0.15.0, from a checkout of goatcore at the tag `goatbuilder/v0.15.0`.** `goatbuilder update` installs it ([section 1](#1-releases)).
- **If your goatnet has more than one site, apply the security fix.** Cutting off a site now stops its user accounts, logins and sign-in tokens from copying to the other sites, not only its network data. It takes one command per site ([section 2](#2-security-fixes)).
- **Only one person at a time can change a goatnet: whoever has taken its lock.** Take it with `goatbuilder lock take`. While someone else has it, adding a site, building a site, deploying and running a playbook against that goatnet all refuse to start ([section 3](#3-only-one-person-at-a-time-can-change-a-goatnet)).
- **Upgrading from 0.11.x can stop five setups until you change one thing in each.** Each is listed with the change to make ([section 4](#4-what-stops-on-upgrade-and-what-to-do)).
- **Adding a site checks everything before touching a machine.** A new first step reads passwords, database state, disk space, the lock, the site's name and its certificates, and prints one line per problem with the fix ([section 5](#5-adding-a-site-to-a-goatnet)).
- **A site with no internet connection can be built from a prepared folder.** `goatbuilder bundle --ubuntu 24.04` gathers the site's images, packages and programs, and `standup --bundle` and `join-node --bundle` install from it ([section 6](#6-building-a-site-with-no-internet-connection)).
- **Our CA, and the key we sign with, can be replaced on a link to a partner goatnet.** `goatbuilder federate rotate <partner> ca` and `rotate <partner> signing --new-seed <file>` do it in steps the partner confirms ([section 8](#8-federation-with-partner-goatnets)).
- **goatbuilder 1.0 means the work is finished, not a version tag.** The tests that decide it will pass on a 0.x release, and there will be no 1.0 tag. The upgrade tests already pass on 0.15.0 on four platforms ([section 11](#11-when-goatbuilder-is-finished)).

## What to do

goatbuilder builds a site in numbered steps called phases (`goatbuilder standup` for a new goatnet's first site, `goatbuilder join-node` to add a site or a machine). When it refuses, it prints an error code such as GB-548; `goatbuilder explain <code>` prints what the code means and how to fix it, with no network.

| If you | Do this | Why |
|---|---|---|
| run goatbuilder 0.11.0 to 0.14.0 | `goatbuilder update`, or download [goatbuilder/v0.15.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.15.0). Check out goatcore at it: `git fetch origin tag goatbuilder/v0.15.0 && git checkout goatbuilder/v0.15.0` | A release refuses a goatcore checkout newer than itself (GB-374); at its own tag it runs |
| run more than one site that copy user accounts between them (`ory_spock_enabled: true`) | For each site: `ansible-playbook site-bootstrap.yml -e site_id=<site> --tags hub-directives`. Then check that `/usr/local/sbin/spock-hub-directives.sh` contains `node_name IN (` | Security fix GHSA-3cxf-qw62-4vw7, in 0.12.0 (goatcore [#2077](https://github.com/USAREUR-AF/goatcore/pull/2077)) |
| cut off a site before applying that fix | At every other site, in the `kratos` and `hydra` databases, stop copying from the cut-off site with the query in the [advisory](https://github.com/USAREUR-AF/goatcore/security/advisories/GHSA-3cxf-qw62-4vw7) | Before the fix, a cut-off site kept exchanging user accounts and logins |
| share a goatnet with other people who change it | `goatbuilder lock take <environment> --purpose "<what>" --for 4h` before you start, `goatbuilder lock release <environment>` when you finish | While someone else has the lock, the commands refuse with GB-510 (goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073), architecture decision record ADR 1294) |
| run PostgreSQL older than 16.4 at any site | Upgrade PostgreSQL to 16.4 or later | The database commands the deploy scripts run now need 16.4, and stop with GB-498 (goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060)) |
| copy the portal's registry of pods and machines between sites (`spock-mesh-peering`) | At every site, run a portal image built at or after [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056), set `goatnet_site` wherever `goatnet_hub_site` is set, and run the `goat-zenoh-portal-store` role | A portal at a site beside the main site needs version 13 of the registry's tables, and refuses to start without it (`ErrSiteNotInstalled`) |
| run a goatnet with the full set of services (the full preset, not a one-machine goatlite) | Say which release lanes the portal shows: list them as `portal_release_sets` in `group_vars/<site>_hosts/data-access.yml`, or set `portal_release_sets_use_example: true` to take the example list on purpose | The first phase now refuses without that choice (GB-573), where the portal's phase used to fail near the end (goatcore [#2202](https://github.com/USAREUR-AF/goatcore/pull/2202)) |
| add a site to a goatnet | Give the site a local DNS zone that resolves `oauth2.<site_id>.<zone>` to its machine, and a certificate list (`ca.root_cert`) that names the first site's CA | On `main` after 0.15.0, adding a site refuses otherwise, with GB-584 and GB-588 (goatcore [#2245](https://github.com/USAREUR-AF/goatcore/pull/2245), [#2310](https://github.com/USAREUR-AF/goatcore/pull/2310)) |

## Who should read what

| If you | Read | Because |
|---|---|---|
| run or deploy a goatnet | [1](#1-releases), [2](#2-security-fixes), [3](#3-only-one-person-at-a-time-can-change-a-goatnet), [4](#4-what-stops-on-upgrade-and-what-to-do) | the release to run, the fix to apply, the lock, and what stops on upgrade |
| add a site or a machine | [5](#5-adding-a-site-to-a-goatnet), [6](#6-building-a-site-with-no-internet-connection), [10](#10-machines) | the checks before a site is added, prepared folders for offline sites, traffic recorders and the Raspberry Pi image |
| build a first goatnet | [7](#7-a-first-goatnet) | an example site at each release, and what the first phase asks for |
| link your goatnet with a partner's | [8](#8-federation-with-partner-goatnets) | replacing our CA and signing key, a partner's new key, linking from a one-machine goatnet |
| run several sites that copy data | [9](#9-sites-that-copy-data-between-them) | rolling back the database image, catching up after days away, changes kept at the site that owns them |
| plan around goatbuilder 1.0 | [11](#11-when-goatbuilder-is-finished) | how the finishing tests close and which pass now |

Each pull request's page names its author and any co-authors.

---

## 1. Releases

goatbuilder 0.15.0 is the release to run, and it carries every change since 0.11.0. Run it from a checkout of goatcore at its tag `goatbuilder/v0.15.0`, because a release trusts a checkout at its own tag.

| Release | What it brought | PR |
|---|---|---|
| [0.11.1](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.11.1) | The checks before a site is added; more of a new site's services built for it (its key service as a standby, local DNS, documentation, log shipping and sign-in settings); a partner's current and next CA carried through federation; every download checked against a declared checksum; GB-374 names the release tag as a fix | [#2065](https://github.com/USAREUR-AF/goatcore/pull/2065) |
| [0.12.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.12.0) | The GHSA-3cxf-qw62-4vw7 fix (in the playbooks the checkout holds); an offline build checks its prepared folder before it starts (GB-548); federation from a one-machine goatnet; a partner's new signing key accepted; `federate` runs from the release tag; safer database commands | [#2131](https://github.com/USAREUR-AF/goatcore/pull/2131) |
| [0.13.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.13.0) | `bundle --ubuntu <release>` adds the site's packages to the prepared folder, and `--bundle` installs from them; `rotate <partner> signing --new-seed` | [#2171](https://github.com/USAREUR-AF/goatcore/pull/2171) |
| [0.14.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.14.0) | The goatnet lock; `goatbuilder rollback postgres-spock`; an example first site at each release; the prepared folder carries programs; a check marked as a warning no longer stops a run | [#2217](https://github.com/USAREUR-AF/goatcore/pull/2217) |
| [0.15.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.15.0) | `rotate <partner> ca` runs its steps; post-quantum `age` keys for the CA; the first phase asks which release lanes the portal shows; `doctor --env` checks only what one goatnet uses; `secrets init` keeps values you export; traffic recorders on goatrope 0.4.0 | [#2226](https://github.com/USAREUR-AF/goatcore/pull/2226) |

Each release's notes and `crates/goatbuilder/CHANGELOG.md` list every change. The stable line stays at `goatcore/v0.7.3`. Changes merged after 0.15.0 are on `main` and go out in the next release; this entry marks each one.

## 2. Security fixes

A goatnet with several sites copies some of its databases between them, so each site keeps working when the others are out of reach. The main site (the hub) can cut off a site it no longer trusts, such as a lost one; before 0.12.0, the cut stopped only the copying of the network database, and user accounts, logins and sign-in tokens kept flowing both ways.

**GHSA-3cxf-qw62-4vw7, medium.** The hub's instruction to cut off a site (`sever_site`) stopped the copying in the `netbird` database only. The tool that copies databases between sites (Spock) names a site `<node>_<db>` in the `kratos` and `hydra` databases, which hold accounts and logins, and the script looked only for `<node>`. It found nothing there and still recorded the cut as done. The instruction to reconnect a site (`restore_site`) had the same gap. The script now matches both names (goatcore [#2077](https://github.com/USAREUR-AF/goatcore/pull/2077), in 0.12.0). It affects a goatnet that copies accounts between sites (`ory_spock_enabled: true`) and uses the hub's cut-off instructions (ADR 1205). The steps are the second and third rows of [What to do](#what-to-do).

**GHSA-gcm3-xj25-hjmq, high, continued.** When a deploy script runs a database command as the PostgreSQL administrator inside a service's database, a service with a hostile table could trick it into running that service's code with administrator rights. Every such command now starts with `search_path=pg_catalog,pg_temp`, `restrict_nonsystem_relation_kind=view,foreign-table`, `standard_conforming_strings=on` and `role=none`, and reads a service's tables only with `COPY ... TO STDOUT` (goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060), in 0.12.0). The advisory names no patched version yet.

| Change | What you see | PR |
|---|---|---|
| Hub-only tools refuse elsewhere | The account and login tools that only the hub may run refuse at any other site, and so do the tools that change the whole goatnet | goatcore [#2216](https://github.com/USAREUR-AF/goatcore/pull/2216), [#2258](https://github.com/USAREUR-AF/goatcore/pull/2258) (after 0.15.0) |
| No calls out from bundled services | Traefik turns off its release check and usage report, the Ory sign-in pages stop asking the npm registry for updates, and NetBird management starts with geolocation off | goatcore [#1980](https://github.com/USAREUR-AF/goatcore/pull/1980), [#1981](https://github.com/USAREUR-AF/goatcore/pull/1981), [#1986](https://github.com/USAREUR-AF/goatcore/pull/1986) |
| A prepared folder cannot place a file elsewhere | A file whose destination is a directory takes only the declared download's file name; `../` or `/` in a name is refused with GB-571 | goatcore [#2231](https://github.com/USAREUR-AF/goatcore/pull/2231) |
| Settings files never print | Every task that writes or edits a file of environment settings sets `diff: false`, so its contents never appear in output, and a check holds it | goatcore [#2152](https://github.com/USAREUR-AF/goatcore/pull/2152) |
| Security releases follow one order | A security fix ships as one release: fix, deploy, then disclose | goatcore [#2046](https://github.com/USAREUR-AF/goatcore/pull/2046) |

## 3. Only one person at a time can change a goatnet

Two people changing the same goatnet at once can leave it in a state neither of them intended. A goatnet now has a lock: one person takes it, and every goatbuilder command that changes the goatnet refuses to start while someone else has it.

![You take the goatnet's lock with goatbuilder lock take, which saves one lock file per goatnet in the overlay repository's goatnet-locks branch, so of two people taking it at once exactly one succeeds; adding a site, building a site, deploying and running a playbook read the lock before they change anything, and refuse with GB-510 when someone else has it or GB-517 when the lock cannot be read.](figures/2026-12-05/lock.svg)

| Change | What you see | PR |
|---|---|---|
| The commands | `goatbuilder lock take <environment> --purpose TEXT --for 4h`, `lock release`, `lock status [<environment>]` to see who has it and until when, and `lock break <environment> --reason TEXT`, which removes someone else's lock and records why. A lock ends by itself after the time you gave, at most seven days | goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073) |
| Where the lock is kept | One JSON file per goatnet in the branch `goatnet-locks` of your overlay repository (the repository that holds your goatnet's settings). Taking the lock is a git push without force, so of two people taking it at once exactly one succeeds. No new service and no new secret | goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073) |
| What checks it | Adding a site (`join-node`, its first step), building a site (`standup`, its first phase), `deploy` before it starts, and `ops/scripts/ansible-preflight.sh` before a playbook. Someone else's lock that has not ended is GB-510; a lock file that cannot be read is GB-517. A playbook that must run now and touches no locked goatnet can pass with `GOAT_LOCK_SKIP_REASON='<why>'`, which the run prints | goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073) |

The decision record ADR 1294 is proposed, and the lock is built. A goatnet whose lock nobody has taken runs as before. A run that checked the lock before someone else took it is not stopped partway; the ADR states that window.

## 4. What stops on upgrade, and what to do

Each setup below worked on 0.11.0 and stops on a later release until you make the change in its row. Nothing else needs an action, and no setting, flag or error code was removed.

| If you | What you see | What to do | PR |
|---|---|---|---|
| run PostgreSQL older than 16.4 at any site | The deploy scripts' database commands stop with GB-498, because the safer options they now set need 16.4 | Upgrade PostgreSQL to 16.4 or later | goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| have a service database with a stored role setting (`ALTER DATABASE ... SET role`) | GB-511, which prints the `RESET` command for each setting | Find out who set it, then run the printed command | goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| copy the portal's registry between sites | A portal at a site beside the hub refuses to start (`ErrSiteNotInstalled`) until version 13 of the registry's tables is installed | At every site: a portal image at or after #2056, `goatnet_site` set wherever `goatnet_hub_site` is, and the `goat-zenoh-portal-store` role run | goatcore [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056), [#2098](https://github.com/USAREUR-AF/goatcore/pull/2098) |
| compare two sites' copies of a database with `spock-drift-watch`, or rebuild one site's copy from another with `spock-reseed.py` | The way rows are compared changed, so both sites of a pair must run the same version. A comparison that logs in as a database administrator is skipped with GB-544, and the metric `spock_ace_drift_readable` reads 0 | Upgrade both sites of a pair together, and give each comparison a database login that is not an administrator | goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| run the full set of services | The first phase refuses with GB-573 until the goatnet says which release lanes the portal shows | List them as `portal_release_sets`, or set `portal_release_sets_use_example: true`, in the site's `group_vars` | goatcore [#2202](https://github.com/USAREUR-AF/goatcore/pull/2202) |

These change what you see, with no action needed:

- **Scripts that read goatbuilder's error output.** Under `-o json` or `-o yaml`, a refused command also writes `(GB-NNN — goatbuilder explain GB-NNN)` to stderr; stdout is unchanged (goatcore [#2071](https://github.com/USAREUR-AF/goatcore/pull/2071)).
- **Checks marked as warnings.** At the end of a run, a failing check marked `severity: warn` is recorded as WARN and no longer stops the run (goatcore [#2187](https://github.com/USAREUR-AF/goatcore/pull/2187)).
- **`doctor --env`.** It skips the checks only a release build needs and the secrets of services the site turns off, and says why on each line (goatcore [#2198](https://github.com/USAREUR-AF/goatcore/pull/2198), [#2284](https://github.com/USAREUR-AF/goatcore/pull/2284)).
- **Disk for the `postgres-spock` database image.** Its next build keeps up to 4 GB of changes for a site that is out of reach, so keep 8 GB free on each site's Docker data volume. Such a site can then catch up after about 2.7 days away at a quiet site, not one hour (goatcore [#2012](https://github.com/USAREUR-AF/goatcore/pull/2012)).

## 5. Adding a site to a goatnet

`goatbuilder join-node` adds a site, or a machine, to a goatnet that already runs. It now checks the goatnet and the new site's files before it changes anything, so a problem that used to stop the run at phase 13, twenty to forty minutes in, shows in seconds with its fix.

![Before it changes anything, adding a site now runs a read-only first step (phase 0) that checks the passwords the run needs, the database pair's names, the router certificate, room for copying data and leftover copying state at every site, that every site's database can be read, disk space, router addresses and the goatnet's lock; on main after 0.15.0 it also refuses a site that is not part of its goatnet, a local DNS zone that does not resolve the site's own sign-in name, and certificates not from the first site's CA; each problem prints one line with its error code and fix.](figures/2026-12-05/phase0.svg)

| Change | What you see | PR |
|---|---|---|
| A checking step before anything changes | A read-only phase 0 runs before phase 1, with codes GB-501 to GB-509. At the other sites it reads only PostgreSQL's own status views, never a table of user data. `--from 1` skips it | goatcore [#1975](https://github.com/USAREUR-AF/goatcore/pull/1975) (0.11.1) |
| The site must be part of the goatnet | A site that is not listed under `members` for the same goatnet as its first site (the founder site, which the others join), or a list of pinned image versions that cannot be read, is refused with GB-582. Before, such a site joined with no health reports running, and nothing said so | goatcore [#2242](https://github.com/USAREUR-AF/goatcore/pull/2242), [#2252](https://github.com/USAREUR-AF/goatcore/pull/2252), [#2257](https://github.com/USAREUR-AF/goatcore/pull/2257) (after 0.15.0) |
| The site signs users in under its own name | A new site serves sign-in at `oauth2.<site_id>.<zone>`. A local DNS zone that does not resolve that name to the site's machine is refused with GB-584, which names the line to add | goatcore [#2245](https://github.com/USAREUR-AF/goatcore/pull/2245) (after 0.15.0) |
| One CA per goatnet | A new site's certificates are signed by the founder site's CA. A certificate list that names another CA, or asks for a new one, is refused with GB-588 | goatcore [#2310](https://github.com/USAREUR-AF/goatcore/pull/2310) (after 0.15.0) |
| Shared secrets come from the founder site | `goatbuilder standup` at a joining site (`goatnet_founder: false`) takes the secrets every site must share from the founder site, compares each by checksum, and creates only the site's own, as `join-node` does | goatcore [#2294](https://github.com/USAREUR-AF/goatcore/pull/2294), [#2299](https://github.com/USAREUR-AF/goatcore/pull/2299) (after 0.15.0) |
| More of a new site's services built for it | The key service (`grant-keyd`) as a standby (ADR 1287, proposed); local DNS, which needs its zone file (GB-520); documentation, log shipping, sign-in settings written at the hub, the isitup status page, the consistency console, relay health and the compliance proxy | goatcore [#1943](https://github.com/USAREUR-AF/goatcore/pull/1943), [#1978](https://github.com/USAREUR-AF/goatcore/pull/1978), [#2034](https://github.com/USAREUR-AF/goatcore/pull/2034), [#2042](https://github.com/USAREUR-AF/goatcore/pull/2042) (0.11.1) |
| A machine that reaches network gear (network-jump) | Gets the agent of SPIRE, the service that gives each machine its identity, on a declared path (GB-490), and needs the goatnet's SPIRE images before any phase | goatcore [#1970](https://github.com/USAREUR-AF/goatcore/pull/1970), [#2293](https://github.com/USAREUR-AF/goatcore/pull/2293) |
| Fixes found on added sites | Phase 13 no longer stops on four login-service tables with the wrong owner; `goatbuilder status` no longer shows `mgmt-host-bootstrap` as pending; a missing Go toolchain stops with GB-551, naming the version needed; monitoring starts on an amd64 machine on a site's local network; a new site's mesh DNS copy runs on port 5353 beside its local DNS; account setup waits, for a bounded time, for the new site's management server | goatcore [#2126](https://github.com/USAREUR-AF/goatcore/pull/2126), [#2103](https://github.com/USAREUR-AF/goatcore/pull/2103), [#2069](https://github.com/USAREUR-AF/goatcore/pull/2069), [#2220](https://github.com/USAREUR-AF/goatcore/pull/2220), [#2211](https://github.com/USAREUR-AF/goatcore/pull/2211), [#2268](https://github.com/USAREUR-AF/goatcore/pull/2268) |

## 6. Building a site with no internet connection

A site with no internet connection needs everything a build downloads to be on hand before the visit. goatbuilder prepares that as a site bundle, a folder you build at your desk while you have a network; it now holds the site's container images, its operating-system packages and the programs it downloads.

| Change | What you see | PR |
|---|---|---|
| The check before anything starts | `goatbuilder --offline standup --bundle <dir>` compares the folder with what the build needs and refuses with GB-548, listing each missing item, before any machine is touched | goatcore [#2070](https://github.com/USAREUR-AF/goatcore/pull/2070) (0.12.0) |
| Packages | `goatbuilder bundle <env> --site <site> --ubuntu 24.04` copies every package a build of that site can install, with what each needs, into `apt/`. A run with `--bundle` installs from it first; with `--offline` it installs from nothing else. Each machine still checks the Ubuntu archive's signature and each package's checksum | goatcore [#2087](https://github.com/USAREUR-AF/goatcore/pull/2087), [#2115](https://github.com/USAREUR-AF/goatcore/pull/2115) (0.13.0) |
| Programs | The bundle downloads each declared program once, checks its checksum, and stores it as `bin/<sha256>`; a run puts each where the playbooks expect it, so none is downloaded. A program the bundle cannot carry is listed under `not_in_bundle` in its `manifest.json` | goatcore [#2155](https://github.com/USAREUR-AF/goatcore/pull/2155), [#2144](https://github.com/USAREUR-AF/goatcore/pull/2144) (0.14.0) |
| Packages from other sources | Docker's packages are copied and checked against the key the playbook pins (GB-583); only packages the site's settings turn on are included, so a site that does not install Tailscale does not need it | goatcore [#2239](https://github.com/USAREUR-AF/goatcore/pull/2239) (after 0.15.0) |
| A one-machine goatnet (goatlite) | An offline goatlite no longer asks for downloads it never makes, and its image list holds every image it runs | goatcore [#2142](https://github.com/USAREUR-AF/goatcore/pull/2142), [#2063](https://github.com/USAREUR-AF/goatcore/pull/2063) |
| The test lab with no internet services | `ops/vm-image/zero-saas/` builds a bundle while it has network, then builds its goatlite from it with `--offline` | goatcore [#2141](https://github.com/USAREUR-AF/goatcore/pull/2141) (after 0.15.0) |

Signing the bundle and checking it item by item against the checkout (ADR 1277, ADR 1279) are not built.

## 7. A first goatnet

A new goatnet with the full set of services used to stop in its first phase on settings a newcomer had no way to know. goatcore now carries an example first site at each release, and each command that asks for a value says where it comes from.

| Change | What you see | PR |
|---|---|---|
| An example site at each release | `standup-config-preflight.py --scaffold-from _examples/zagros_hosts` starts a first site from `ops/ansible/group_vars/_examples/zagros_hosts/`: one machine on a local network, from the same goatcore. The first phase refuses a test probe that lacks its data-reading and access-rule checks | goatcore [#2200](https://github.com/USAREUR-AF/goatcore/pull/2200) |
| What the first phase asks for | `goatbuilder secrets init` writes `OWNER_EMAIL` and `PLATFORM_ADMIN_SSH_PUBKEYS` into the settings file and says what each is; GB-071's fix ends with `--mint-ca-if-missing` when the goatnet has no CA yet. `secrets init` and `exec` never blank a value you exported | goatcore [#2196](https://github.com/USAREUR-AF/goatcore/pull/2196), [#2224](https://github.com/USAREUR-AF/goatcore/pull/2224) |
| Post-quantum `age` keys | `ca-init`, which creates the goatnet's CA, takes `age1pq1…` keys, the kind `age-keygen` 1.4 makes by default, as well as classic `age1…` keys | goatcore [#2204](https://github.com/USAREUR-AF/goatcore/pull/2204) |
| One-machine goatnets | `lite.time_sources` and `lite.nts_sources` are accepted; the first build passes phase 12 the management name phase 1 writes; a goatlite grown to the full set of services reads its pinned versions from the combined list | goatcore [#2026](https://github.com/USAREUR-AF/goatcore/pull/2026), [#2128](https://github.com/USAREUR-AF/goatcore/pull/2128), [#2221](https://github.com/USAREUR-AF/goatcore/pull/2221) |
| Tutorials | Tutorials 0 and 1 clone at the newest release tag and check the release; tutorial 1 installs cosign and lists what a reader with no shared password store needs; tutorial 2 says where a new site starts and what the first site sets first | goatcore [#2015](https://github.com/USAREUR-AF/goatcore/pull/2015), [#2235](https://github.com/USAREUR-AF/goatcore/pull/2235), [#2283](https://github.com/USAREUR-AF/goatcore/pull/2283), [#2285](https://github.com/USAREUR-AF/goatcore/pull/2285) |

## 8. Federation with partner goatnets

Federation links two goatnets so that each shares chosen data with the other; the link with one partner is called a peering. Each side's certificates come from its own CA, and each side signs a package, the file that describes it to the partner; both the CA and the signing key can now be replaced on a running link.

![goatbuilder federate rotate <partner> ca replaces our CA in steps: announce publishes our next CA beside the current one; once the partner confirms it and the link is checked, switch reissues our certificates from the next CA and keeps the old ones so switch --back can restore them; once the link is checked again, retire confirms every running certificate is from the next CA; the gap step, for an older link format or a CA that may be compromised, replaces it with a break in trust; the distrust step is not built.](figures/2026-12-05/ca-rotation.svg)

| Change | What you see | PR |
|---|---|---|
| Replacing our CA | `goatbuilder federate rotate <partner> ca` with no step named prints where the replacement stands. The steps `announce`, `switch` (and `switch --back`), `retire` and `gap` run; each checks first and refuses with GB-318 when it cannot run yet, and `--dry-run` prints what it would do. `distrust` is not built (ADR 1242) | goatcore [#2086](https://github.com/USAREUR-AF/goatcore/pull/2086) (0.12.0), [#2203](https://github.com/USAREUR-AF/goatcore/pull/2203) (0.15.0) |
| Replacing the key we sign with | `goatbuilder federate rotate <partner> signing --new-seed <file>` keeps the previous key beside the file, records the change, and runs phases 3 to 5. A key also used for another partner is refused (GB-495); goatbuilder never creates a key (ADR 1289, accepted) | goatcore [#2134](https://github.com/USAREUR-AF/goatcore/pull/2134) (0.13.0) |
| A partner's new signing key | A package signed with a partner's new key is held. `goatbuilder federate <partner>` accepts it only when you give `--partner-key` and `--accept-partner-package`, both read aloud on a call with the partner | goatcore [#2084](https://github.com/USAREUR-AF/goatcore/pull/2084), [#2104](https://github.com/USAREUR-AF/goatcore/pull/2104) (0.12.0) |
| A partner's next CA | Phase 5 confirms a partner's announced next CA by its fingerprint and installs the new set once confirmed; a CA file placed by hand must name exactly the CAs both sides agreed | goatcore [#2027](https://github.com/USAREUR-AF/goatcore/pull/2027) (0.11.1) |
| The directory where partners publish packages | saltlick hosts a `federation-package/v2` package, the version that can carry a next CA | saltlick [#14](https://github.com/USAREUR-AF/saltlick/pull/14) |
| Federation from a one-machine goatnet | Phase 10 admits a partner, and `federate backout <partner>` removes one, on a goatlite's data router | goatcore [#2083](https://github.com/USAREUR-AF/goatcore/pull/2083), [#2119](https://github.com/USAREUR-AF/goatcore/pull/2119) (0.12.0) |
| Two people per side | When no one machine reaches both the machine facing the partner and the goatnet's core, phases 11 to 14 are split between two people. This is measured: both sides pass phases 1 to 14 in the federation test environment | goatcore [#2107](https://github.com/USAREUR-AF/goatcore/pull/2107), [#2207](https://github.com/USAREUR-AF/goatcore/pull/2207), [#2227](https://github.com/USAREUR-AF/goatcore/pull/2227) |
| Release tag | `goatbuilder federate` runs from a checkout at the release tag, checks it once and uses that commit for every playbook | goatcore [#2125](https://github.com/USAREUR-AF/goatcore/pull/2125) |

## 9. Sites that copy data between them

A goatnet with several sites copies its user accounts, network data and admin records between them, and each site keeps working when cut off from the others. This window makes the database image roll back safely, lets a site that was away catch up after days, and keeps each change that only one site may make at that site.

| Change | What you see | PR |
|---|---|---|
| Roll back the database image | `goatbuilder rollback postgres-spock --site <goatnet>` puts each machine's previous database image back through `postgres-spock-deploy.yml`, standby databases before the primary, checking each machine's copying and limits. Machines that would go back to different images are refused with GB-554 | goatcore [#2122](https://github.com/USAREUR-AF/goatcore/pull/2122), [#2160](https://github.com/USAREUR-AF/goatcore/pull/2160); goatstuff [#182](https://github.com/USAREUR-AF/goatstuff/pull/182) |
| Catching up after days away | Each site keeps the changes another site has not read yet (its replication slot) for about 2.7 days at a quiet site, not an hour: up to 4 GB, with backups slowing to every 15 minutes while a site is behind | goatcore [#2012](https://github.com/USAREUR-AF/goatcore/pull/2012) |
| Changes kept at the site that owns them | The portal changes an organization, its budget or its probation only at the site that owns it; the id console keeps each offboarding claim and SSH key report at the site that took it, and takes one release action per hold; NetBird access rules are written only at the hub while copying is running | goatcore [#2129](https://github.com/USAREUR-AF/goatcore/pull/2129), [#2147](https://github.com/USAREUR-AF/goatcore/pull/2147), [#2149](https://github.com/USAREUR-AF/goatcore/pull/2149), [#2213](https://github.com/USAREUR-AF/goatcore/pull/2213), [#2289](https://github.com/USAREUR-AF/goatcore/pull/2289), [#2290](https://github.com/USAREUR-AF/goatcore/pull/2290) |
| Revoking access at every site | Revoking a sign-in consent ends that person's consents and tokens at every site; revoking a machine in the portal records it in NetBird's ledger; a narrow database role can deactivate an account and do nothing else | goatcore [#2092](https://github.com/USAREUR-AF/goatcore/pull/2092), [#2165](https://github.com/USAREUR-AF/goatcore/pull/2165), [#2108](https://github.com/USAREUR-AF/goatcore/pull/2108) |
| After sites reconnect | NetBird machines get a current network map; the site that owns an account writes it again | goatcore [#2234](https://github.com/USAREUR-AF/goatcore/pull/2234), [#2023](https://github.com/USAREUR-AF/goatcore/pull/2023) |

Two proposed decisions come with prototypes that no goatnet runs: ADR 1290, a compact log of changes from which a site can catch up after any length of time away (`ops/postgres/change-journal/`, goatcore [#2014](https://github.com/USAREUR-AF/goatcore/pull/2014)), and ADR 1296, which moves the three admin databases into one database, `goat_admin`, one schema each (goatcore [#2135](https://github.com/USAREUR-AF/goatcore/pull/2135)).

## 10. Machines

A network tap is a small machine that records the traffic on a sensor's network link, either in the line or from a copy of it. Its recording now survives a power cut, and the Raspberry Pi image builder takes its SSH keys from a list and runs without a terminal.

| Change | What you see | PR |
|---|---|---|
| Recordings survive a power cut | goatrope 0.4.0 writes its own set of files, never overwrites an earlier run's file, and saves each batch to disk; 0.4.1 runs tcpdump in immediate mode, so each frame reaches the recorder as it is captured. Network taps run 0.4.1 | goatrope [#83](https://github.com/USAREUR-AF/goatrope/pull/83), [#85](https://github.com/USAREUR-AF/goatrope/pull/85); goatcore [#2219](https://github.com/USAREUR-AF/goatcore/pull/2219), [#2248](https://github.com/USAREUR-AF/goatcore/pull/2248) |
| `goatbuilder image rpi5` | Writes every key of a key list (`GOATBUILDER_AUTHORIZED_KEYS` or `--authorized-key`) and refuses without one (GB-515); asks for the administrator password once per card; reads a card on macOS; takes the Ubuntu release with `--ubuntu`; `--step flash --yes` erases the named card with no terminal | goatcore [#2049](https://github.com/USAREUR-AF/goatcore/pull/2049), [#2020](https://github.com/USAREUR-AF/goatcore/pull/2020), [#2028](https://github.com/USAREUR-AF/goatcore/pull/2028), [#2184](https://github.com/USAREUR-AF/goatcore/pull/2184) |
| What a run prints | `image` and `grow` print their steps the way the other commands print phases; a skipped or stopped step says why; `--progress json` gives a program the run's plan as one event | goatcore [#1997](https://github.com/USAREUR-AF/goatcore/pull/1997), [#1977](https://github.com/USAREUR-AF/goatcore/pull/1977), [#1994](https://github.com/USAREUR-AF/goatcore/pull/1994) |
| Downloads checked | Every file a playbook downloads is checked against a checksum goatcore declares, and `goat-get` and `goat-docs` serve only release files that match | goatcore [#1971](https://github.com/USAREUR-AF/goatcore/pull/1971), [#1974](https://github.com/USAREUR-AF/goatcore/pull/1974) |

## 11. When goatbuilder is finished

`docs/design/goatbuilder-v1-gate.md` lists the tests, one per row (A1 to J28), that decide when goatbuilder's work is finished. Those tests will pass on a 0.x release, with no release candidate and no 1.0 tag: "1.0" names the finished work.

![goatbuilder 0.11.0 to 0.15.0 are released and the upgrade tests pass on 0.15.0; further 0.x releases build every remaining feature the gate needs, including sites that work while cut off (group I) and every machine type (group J); the closing 0.x release is made only when all of them are built, and on it the interfaces are frozen and the final tests, hardware runs and a reading by someone outside the team are done; 1.0 then means every test has passed, not a tag.](figures/2026-12-05/gate.svg)

| Rows | Status now | PR |
|---|---|---|
| A4, A5, E1, E2, E3 | Measured on 0.15.0, the last 0.x release: the documented outputs and error codes still hold, and `goatbuilder update` moves an earlier install to 0.15.0 and back on linux-amd64, linux-arm64, darwin-arm64 and darwin-amd64. Each closes when the same run passes on the closing release | goatcore [#2298](https://github.com/USAREUR-AF/goatcore/pull/2298) |
| B10 | Measured: two people per side pass phases 1 to 14 of federation | goatcore [#2227](https://github.com/USAREUR-AF/goatcore/pull/2227) |
| C3, C5, J16 | Measured: `status` reads real machines with the 0.11.0 release; every refusal met in the outside-reader rehearsals has its error code; a machine that reaches network gear, on bench hardware | goatcore [#1962](https://github.com/USAREUR-AF/goatcore/pull/1962), [#2102](https://github.com/USAREUR-AF/goatcore/pull/2102), [#1993](https://github.com/USAREUR-AF/goatcore/pull/1993) |
| J9, J12, J14, J22 | Measured in virtual machines in CI; each part that needs real hardware is a later row in the closing release | goatcore [#2313](https://github.com/USAREUR-AF/goatcore/pull/2313), [#2228](https://github.com/USAREUR-AF/goatcore/pull/2228), [#2277](https://github.com/USAREUR-AF/goatcore/pull/2277) |
| I1, C2, I3 | I1 measured for the portal's registry; C2 measured in part; I3 built in part, with a full-preset added site run through phase 15 | goatcore [#2269](https://github.com/USAREUR-AF/goatcore/pull/2269), [#2279](https://github.com/USAREUR-AF/goatcore/pull/2279), [#2111](https://github.com/USAREUR-AF/goatcore/pull/2111) |
| B3 | Built: replacing our CA and our signing key; the row is not yet measured | goatcore [#2203](https://github.com/USAREUR-AF/goatcore/pull/2203), [#2192](https://github.com/USAREUR-AF/goatcore/pull/2192) |

`docs/operations/gate-program-practices.md` states how several people working on these rows at once coordinate (goatcore [#2303](https://github.com/USAREUR-AF/goatcore/pull/2303)).

## 12. Still in progress

These areas are moving now. Status words are the ones the repositories use.

| Area | State | Watch |
|---|---|---|
| Sites that accept changes while cut off, one kind of change at a time | **Built in part** (row I4); the rehearsal on a running two-site goatnet is **not measured** (row I5) | goatcore [#2304](https://github.com/USAREUR-AF/goatcore/pull/2304), [#2319](https://github.com/USAREUR-AF/goatcore/pull/2319) |
| A new site takes the founder site's NetBird token at phase 11 | **In review** | goatcore [#2287](https://github.com/USAREUR-AF/goatcore/pull/2287) |
| Room for 16 sites copying four databases | **In review** | goatcore [#2292](https://github.com/USAREUR-AF/goatcore/pull/2292) |
| Every site name derived one way (ADR 1293) | **In review**: the decision, the derivation and the tool that renames a goatnet's sites | goatcore [#2059](https://github.com/USAREUR-AF/goatcore/pull/2059), [#2066](https://github.com/USAREUR-AF/goatcore/pull/2066), [#2067](https://github.com/USAREUR-AF/goatcore/pull/2067) |
| The `distrust` step of replacing a CA | **Not built**: refused with GB-189 | `docs/design/federation-key-rotation.md` |
| A signed site bundle, checked item by item | **Not built** (ADR 1277, ADR 1279, accepted) | `docs/design/site-bundle.md` |
| Federation between two running goatnets, and a first goatnet built by someone outside the team from the documents alone | **Not measured** (rows B9, C4) | `docs/design/goatbuilder-v1-gate.md` |
| Kratos, Hydra and the consent pages at 26.2.0 | **In review** | goatcore [#1307](https://github.com/USAREUR-AF/goatcore/pull/1307) |

## About this entry

- **Window.** Pull requests merged from 3 December 2026, 23:22 UTC (the goatbuilder 0.11.0 release) to 5 December 2026, 11:25 UTC, in every public USAREUR-AF repository.
- **What "merged" means here.** A change is described as part of goat only when it merged into a repository's default branch. A pull request merged into any other branch is reported as in review.
- **The weekly listing.** [`weekly/`](weekly/INDEX.md) lists every merged pull request by kind, one page per ISO week, generated with no person or model in the loop. Written entries explain; the weekly listing is the complete record.
