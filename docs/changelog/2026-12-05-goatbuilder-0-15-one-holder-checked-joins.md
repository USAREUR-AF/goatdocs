# Changelog, 3 to 5 December 2026: goatbuilder 0.15.0, one holder changes a goatnet at a time, and a joining site is checked before anything changes

goatbuilder 0.15.0 is published, and it is the release to run. Every tool that changes a goatnet now checks a lock first, so two people cannot change the same goatnet at once. `goatbuilder join-node` checks, in seconds and before it touches a host, what used to stop a join twenty to forty minutes in. A site bundle now carries the packages and program files a stand-up downloads, not only its images. Our own CA can be replaced on a peering in stages, with no gap in trust. A hub that cuts off a site now cuts its identity data too (advisory GHSA-3cxf-qw62-4vw7).

This entry covers all public [USAREUR-AF](https://github.com/USAREUR-AF) repositories, because a change in one usually lands with matching changes in others. It covers everything since goatbuilder 0.11.0: releases 0.11.1, 0.12.0, 0.13.0, 0.14.0 and 0.15.0, and what merged after 0.15.0. It follows [the entry for 16 November to 4 December](2026-12-04-goatbuilder-0-12-checked-deploys-joining-sites.md), which also described 0.11.1 and 0.12.0; those two releases are repeated here so that one page covers the whole step from 0.11.0.

## In short

- **Run goatbuilder 0.15.0, from a checkout of its tag `goatbuilder/v0.15.0`.** `goatbuilder update` installs it ([section 1](#1-releases)).
- **If your goatnet has more than one site, apply the security fix.** Cutting a site off now stops its user accounts, logins and sign-in tokens from copying, not only its mesh data. Run one play per site ([section 2](#2-security-fixes)).
- **One holder changes a goatnet at a time.** Take the lock with `goatbuilder lock take`; join-node, standup, deploy and every live play refuse while someone else holds it ([section 3](#3-one-holder-changes-a-goatnet-at-a-time)).
- **Upgrading from 0.11.x can stop five setups until you act.** PostgreSQL older than 16.4, a stored database role setting, sites that copy the portal registry, drift checks between sites, and the portal's release-set decision each have one fix ([section 4](#4-what-stops-on-upgrade-and-what-to-do)).
- **join-node checks the goatnet before it changes anything.** A new read-only first step reads secrets, replication state, disk, the lock, membership, the site's sign-in name and its CA, and prints one line per problem with its fix ([section 5](#5-joining-a-site)).
- **A site bundle carries images, packages and program files.** `goatbuilder bundle --ubuntu 24.04` builds it, and `standup --bundle` and `join-node --bundle` install from it ([section 6](#6-standing-up-with-no-route-out)).
- **Our CA, and our signing key, can be replaced on a peering.** `goatbuilder federate rotate <partner> ca` runs announce, switch and retire; `rotate <partner> signing --new-seed <file>` replaces our signing key ([section 8](#8-federation)).
- **goatbuilder's 1.0 gate closes on a 0.x release, with no 1.0 tag.** 1.0 names the finished work. The upgrade tests already pass on 0.15.0 on four platforms ([section 11](#11-the-goatbuilder-10-gate)).

## What to do

A phase is one numbered step of `goatbuilder standup` or `join-node`. An error code such as GB-548 names one refusal; `goatbuilder explain <code>` prints what it means and how to fix it, with no network.

| If you | Do this | Why |
|---|---|---|
| run goatbuilder 0.11.0 to 0.14.0 | `goatbuilder update`, or download [goatbuilder/v0.15.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.15.0). Check out goatcore at it: `git fetch origin tag goatbuilder/v0.15.0 && git checkout goatbuilder/v0.15.0` | A release refuses a checkout newer than itself with GB-374; at its own tag it runs |
| run more than one site with `ory_spock_enabled: true` | For each site: `ansible-playbook site-bootstrap.yml -e site_id=<site> --tags hub-directives`. Then check that `/usr/local/sbin/spock-hub-directives.sh` contains `node_name IN (` | GHSA-3cxf-qw62-4vw7, fixed in 0.12.0 (goatcore [#2077](https://github.com/USAREUR-AF/goatcore/pull/2077)) |
| cut a site off before applying that fix | At every other site, in the `kratos` and `hydra` databases, disable the cut site's subscriptions with the query in the [advisory](https://github.com/USAREUR-AF/goatcore/security/advisories/GHSA-3cxf-qw62-4vw7) | Before the fix, a cut-off site kept exchanging identity data |
| change a goatnet that more than one person works on | `goatbuilder lock take <environment> --purpose "<what>" --for 4h` before, `goatbuilder lock release <environment>` after | A run another holder's lock covers is refused with GB-510 (goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073), ADR 1294) |
| run PostgreSQL older than 16.4 at any site | Upgrade PostgreSQL to 16.4 or later | The store sessions stop with GB-498 (goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060)) |
| copy the portal registry between sites (`spock-mesh-peering`) | At every site, run a portal image built at or after [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056), set `goatnet_site` wherever `goatnet_hub_site` is set, and run the `goat-zenoh-portal-store` role | A portal start beside a hub needs registry schema version 13, and is refused without it (`ErrSiteNotInstalled`) |
| run a full-preset goatnet | Declare the portal's release sets as `portal_release_sets` in `group_vars/<site>_hosts/data-access.yml`, or set `portal_release_sets_use_example: true` to take the example on purpose | The first phase of a stand-up now refuses without that decision (GB-573), where the portal's phase used to fail near the end (goatcore [#2202](https://github.com/USAREUR-AF/goatcore/pull/2202)) |
| join a site | Give the site a LAN zone that resolves `oauth2.<site_id>.<zone>` to its node, and a certificate manifest whose `ca.root_cert` is the founder's root | On `main` after 0.15.0, join-node refuses otherwise with GB-584 and GB-588 (goatcore [#2245](https://github.com/USAREUR-AF/goatcore/pull/2245), [#2310](https://github.com/USAREUR-AF/goatcore/pull/2310)) |

## Who should read what

| If you | Read | Because |
|---|---|---|
| run or deploy a goatnet | [1](#1-releases), [2](#2-security-fixes), [3](#3-one-holder-changes-a-goatnet-at-a-time), [4](#4-what-stops-on-upgrade-and-what-to-do) | the release to run, the fix to apply, the lock, and what stops on upgrade |
| add a site or a machine | [5](#5-joining-a-site), [6](#6-standing-up-with-no-route-out), [10](#10-machines) | phase 0, the founder's secrets and CA, bundles, network taps and the Pi image |
| stand up a first goatnet | [7](#7-a-first-goatnet) | an example site at the release, and what phase 1 asks for |
| federate with another goatnet | [8](#8-federation) | replacing our CA and our signing key, a partner's new key, goatlite federation |
| run several sites that copy data | [9](#9-sites-that-copy-data-between-them) | rollback of the database image, longer catch-up, one-site-only writes |
| plan around goatbuilder 1.0 | [11](#11-the-goatbuilder-10-gate) | how the gate closes and which rows are measured now |

Each pull request's page names its author and any co-authors.

---

## 1. Releases

goatbuilder 0.15.0 is the release to run, and it carries every change since 0.11.0. Run it from a checkout of its tag `goatbuilder/v0.15.0`, because a release judges a checkout at its own tag as fresh.

| Release | What it brought | PR |
|---|---|---|
| [0.11.1](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.11.1) | join-node phase 0; a joining site's key service in standby, its LAN DNS, docs, log shipper and sign-in clients; a partner's current and next CA carried through federation; every download checked against a declared digest; GB-374 names the release tag as a fix | [#2065](https://github.com/USAREUR-AF/goatcore/pull/2065) |
| [0.12.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.12.0) | the GHSA-3cxf-qw62-4vw7 fix (in the plays the checkout holds); an offline stand-up checks its bundle before phase 1 (GB-548); federation on a goatlite; a partner's new signing key accepted; `federate` runs from the release tag; store sessions with fixed options | [#2131](https://github.com/USAREUR-AF/goatcore/pull/2131) |
| [0.13.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.13.0) | `bundle --ubuntu <release>` adds the site's packages, and `--bundle` runs install from them; `rotate <partner> signing --new-seed` | [#2171](https://github.com/USAREUR-AF/goatcore/pull/2171) |
| [0.14.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.14.0) | the goatnet lock; `goatbuilder rollback postgres-spock`; an example first site at the release; bundles carry program files; a `severity: warn` acceptance row no longer stops a run | [#2217](https://github.com/USAREUR-AF/goatcore/pull/2217) |
| [0.15.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.15.0) | `rotate <partner> ca` runs its stages; post-quantum age keys for the CA; phase 1 asks for the portal's release-set decision; `doctor --env` checks only what one environment reads; `secrets init` keeps values you export; network taps on goatrope 0.4.0 | [#2226](https://github.com/USAREUR-AF/goatcore/pull/2226) |

Each release's notes and `crates/goatbuilder/CHANGELOG.md` list every change. The stable line stays at `goatcore/v0.7.3`. Changes merged after 0.15.0 are on `main` and go out in the next release; this entry marks each one.

## 2. Security fixes

A goatnet with several sites copies some of its databases between them, so each site keeps working when the others are out of reach. The hub can cut a site it no longer trusts out of that copying; before 0.12.0, the cut stopped only the mesh database, and accounts, logins and sign-in tokens kept flowing.

**GHSA-3cxf-qw62-4vw7, medium.** A hub's `sever_site` directive disabled the cut site's Spock subscriptions in the `netbird` database only. In `kratos` and `hydra` a site's node is named `<node>_<db>`, and the script matched `<node>` alone, so it found nothing there and still recorded the cut as applied. `restore_site` had the same gap. The script now matches both names (goatcore [#2077](https://github.com/USAREUR-AF/goatcore/pull/2077), in 0.12.0). It affects a goatnet with `ory_spock_enabled: true` that uses hub directives (ADR 1205). The steps are the second and third rows of [What to do](#what-to-do).

**GHSA-gcm3-xj25-hjmq, high, continued.** Every `psql` session a store role, playbook or script runs as `postgres` in a store database now starts with `search_path=pg_catalog,pg_temp`, `restrict_nonsystem_relation_kind=view,foreign-table`, `standard_conforming_strings=on` and `role=none`. Tables a service login owns are read with `COPY ... TO STDOUT`, never through a superuser query that runs the login's objects (goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060), in 0.12.0). The advisory names no patched version yet.

| Change | What you see | PR |
|---|---|---|
| Hub-only tools refuse elsewhere | The Kratos and Hydra tools that only the hub may run refuse at any other site; class 5 tools, which act for the whole goatnet, refuse anywhere but the hub | goatcore [#2216](https://github.com/USAREUR-AF/goatcore/pull/2216), [#2258](https://github.com/USAREUR-AF/goatcore/pull/2258) (after 0.15.0) |
| No outside calls from bundled services | Traefik turns off its release check and usage report, the Ory self-service UI stops asking the npm registry for updates, and NetBird management starts with geolocation off | goatcore [#1980](https://github.com/USAREUR-AF/goatcore/pull/1980), [#1981](https://github.com/USAREUR-AF/goatcore/pull/1981), [#1986](https://github.com/USAREUR-AF/goatcore/pull/1986) |
| A bundle file cannot land outside its directory | A bundle item whose destination is a directory takes only the declared download's file name; `../` or `/` in a name is refused with GB-571 | goatcore [#2231](https://github.com/USAREUR-AF/goatcore/pull/2231) |
| Env files never print | Every task that writes or edits an env file sets `diff: false`, and a check holds it | goatcore [#2152](https://github.com/USAREUR-AF/goatcore/pull/2152) |
| Security releases follow one order | A security fix ships as one release: fix, deploy, then disclose | goatcore [#2046](https://github.com/USAREUR-AF/goatcore/pull/2046) |

## 3. One holder changes a goatnet at a time

Two people changing the same goatnet at once can leave it in a state neither of them intended. A goatnet now has a lock: one person takes it, and every tool that changes the goatnet checks it first.

![A person takes the goatnet's lock with goatbuilder lock take, which commits one record per environment to the goatnet-locks branch of the overlay's origin without force, so of two people taking it at once exactly one succeeds; join-node phase 0, standup phase 1, deploy's preflight and ansible-preflight read that record before they change anything, and refuse with GB-510 when another holder's lock has not expired or GB-517 when the record cannot be read.](figures/2026-12-05/lock.svg)

| Change | What you see | PR |
|---|---|---|
| The commands | `goatbuilder lock take <environment> --purpose TEXT --for 4h`, `lock release`, `lock status [<environment>]`, and `lock break <environment> --reason TEXT`, which removes another holder's lock and records why. A lock expires by itself after its span, at most seven days | goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073) |
| Where the record lives | One JSON file per goatbuilder environment on the branch `goatnet-locks` of the overlay checkout's origin. A take commits on the head it read and pushes without force, so of two people taking it at once exactly one succeeds. No new service and no new secret | goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073) |
| Who checks it | join-node phase 0, the first gate of standup phase 1, deploy's preflight and `ops/scripts/ansible-preflight.sh`. Another holder's unexpired lock is GB-510; a record that cannot be read is GB-517. A play that must run now and touches no locked goatnet can pass with `GOAT_LOCK_SKIP_REASON='<why>'`, which the run prints | goatcore [#2073](https://github.com/USAREUR-AF/goatcore/pull/2073) |

ADR 1294 is proposed, and the lock is built. A goatnet that has never taken a lock runs as before. A run whose check passed before someone else took the lock is not stopped partway; the ADR states that window.

## 4. What stops on upgrade, and what to do

Each setup below worked on 0.11.0 and stops on a later release until you act. Nothing else needs an action, and no setting, flag or error code was removed.

| If you | What you see | What to do | PR |
|---|---|---|---|
| run PostgreSQL older than 16.4 at any site | The store sessions stop with GB-498, because the new session options need 16.4 | Upgrade PostgreSQL to 16.4 or later | goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| have a store database with a stored role setting (`ALTER DATABASE ... SET role`) | GB-511, which prints the `RESET` for each setting | Find out who set it, then run the printed command | goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| copy the portal registry between sites | A portal start beside the hub is refused (`ErrSiteNotInstalled`) until the installer's site reader of registry schema version 13 is in place | At every site: a portal image at or after #2056, `goatnet_site` set wherever `goatnet_hub_site` is, and the `goat-zenoh-portal-store` role run | goatcore [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056), [#2098](https://github.com/USAREUR-AF/goatcore/pull/2098) |
| compare two sites with `spock-drift-watch`, or rebuild one from the other with `spock-reseed.py` | The row hashes changed, so both sites of a pair must run the same version. An entry whose peer user is a superuser is skipped with GB-544, and `spock_ace_drift_readable` reads 0 | Upgrade both sites of a pair together, and give each entry a login that is not a superuser | goatcore [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| run the full preset | Phase 1 refuses with GB-573 until the goatnet declares `portal_release_sets` or sets `portal_release_sets_use_example: true` | Declare one of the two in the site's group_vars | goatcore [#2202](https://github.com/USAREUR-AF/goatcore/pull/2202) |

These change what you see, with no action needed:

- **Scripts that read stderr.** Under `-o json` or `-o yaml`, a refused command also writes `(GB-NNN — goatbuilder explain GB-NNN)` to stderr; stdout is unchanged (goatcore [#2071](https://github.com/USAREUR-AF/goatcore/pull/2071)).
- **Acceptance warnings.** A failing row marked `severity: warn` is recorded as WARN and no longer stops the run (goatcore [#2187](https://github.com/USAREUR-AF/goatcore/pull/2187)).
- **`doctor --env`.** It skips the rows only a release reads and the secrets of components the site turns off, and says why in the row (goatcore [#2198](https://github.com/USAREUR-AF/goatcore/pull/2198), [#2284](https://github.com/USAREUR-AF/goatcore/pull/2284)).
- **Disk for the `postgres-spock` image.** The next build of the image keeps up to 4 GB of change history, so keep 8 GB free on each site's Docker data volume. A site out of reach can then catch up after about 2.7 days at an idle site, not one hour (goatcore [#2012](https://github.com/USAREUR-AF/goatcore/pull/2012)).

## 5. Joining a site

`goatbuilder join-node` adds a site, or a machine, to a goatnet that already runs. It now checks the goatnet and the site's files before phase 1 changes anything, so a problem that stopped a join at phase 13 shows in seconds, with its fix.

![Before phase 1 changes anything, join-node's read-only phase 0 checks the secrets the run will look up, the core pair's names, the router certificate's mesh address, free and dead replication state and readable Postgres at every existing site, 2 GiB of free disk, the router endpoints and the goatnet's lock; on main after 0.15.0, join-node also refuses a site that is not a member of its founder's goatnet, a LAN zone that does not resolve the site's own sign-in name, and a certificate manifest that names a CA other than the founder's; each finding prints one line with its code and fix.](figures/2026-12-05/phase0.svg)

| Change | What you see | PR |
|---|---|---|
| Phase 0 | A read-only phase before phase 1, GB-501 to GB-509. It reads catalog views and Spock functions at the existing sites, never a user table. `--from 1` skips it | goatcore [#1975](https://github.com/USAREUR-AF/goatcore/pull/1975) (0.11.1) |
| The site must be in its founder's goatnet | A site whose group is not in the founder's goatnet's `members`, or a pin table that cannot be read, is refused with GB-582. Before, such a site joined with no health publisher, and nothing said so | goatcore [#2242](https://github.com/USAREUR-AF/goatcore/pull/2242), [#2252](https://github.com/USAREUR-AF/goatcore/pull/2252), [#2257](https://github.com/USAREUR-AF/goatcore/pull/2257) (after 0.15.0) |
| The site signs in under its own name | A joining site serves sign-in at `oauth2.<site_id>.<zone>`. A LAN zone that does not resolve that name to the site's node is refused with GB-584, which names the line to add | goatcore [#2245](https://github.com/USAREUR-AF/goatcore/pull/2245) (after 0.15.0) |
| One CA per goatnet | A joining site's certificates are signed by its founder's CA. A manifest that names another root, or asks for a CA to be made, is refused with GB-588 | goatcore [#2310](https://github.com/USAREUR-AF/goatcore/pull/2310) (after 0.15.0) |
| Shared secrets come from the founder | `goatbuilder standup` at a joining site (`goatnet_founder: false`) takes the values every site shares from its founder, compares each by digest, and mints only the site's own, as join-node does | goatcore [#2294](https://github.com/USAREUR-AF/goatcore/pull/2294), [#2299](https://github.com/USAREUR-AF/goatcore/pull/2299) (after 0.15.0) |
| More services built at a joining site | The key service (`grant-keyd`) in standby (ADR 1287, proposed); LAN DNS, which needs its zone file (GB-520); docs, log shipper, sign-in clients written at the hub, isitup, the consistency console, relay health and the compliance proxy | goatcore [#1943](https://github.com/USAREUR-AF/goatcore/pull/1943), [#1978](https://github.com/USAREUR-AF/goatcore/pull/1978), [#2034](https://github.com/USAREUR-AF/goatcore/pull/2034), [#2042](https://github.com/USAREUR-AF/goatcore/pull/2042) (0.11.1) |
| A network-jump machine | Gets a SPIRE agent on a declared path (GB-490), and needs the goatnet's SPIRE images before any phase | goatcore [#1970](https://github.com/USAREUR-AF/goatcore/pull/1970), [#2293](https://github.com/USAREUR-AF/goatcore/pull/2293) |
| Fixes found on joined sites | Phase 13 no longer stops on four login-service tables with the wrong owner; `goatbuilder status` no longer shows `mgmt-host-bootstrap` as pending; a missing Go toolchain stops with GB-551, naming the version needed; the obs stack starts on an amd64 LAN joiner; a joiner's mesh DNS replica runs on port 5353 beside the LAN DNS; the account seed waits, bounded, for the joiner's management server | goatcore [#2126](https://github.com/USAREUR-AF/goatcore/pull/2126), [#2103](https://github.com/USAREUR-AF/goatcore/pull/2103), [#2069](https://github.com/USAREUR-AF/goatcore/pull/2069), [#2220](https://github.com/USAREUR-AF/goatcore/pull/2220), [#2211](https://github.com/USAREUR-AF/goatcore/pull/2211), [#2268](https://github.com/USAREUR-AF/goatcore/pull/2268) |

## 6. Standing up with no route out

A site with no internet connection needs everything a stand-up downloads to be on hand before the visit. The site bundle, built at a desk while the network is there, now holds a site's images, its packages and its program files.

| Change | What you see | PR |
|---|---|---|
| The check before phase 1 | `goatbuilder --offline standup --bundle <dir>` compares the bundle with the checkout and refuses with GB-548, listing each missing item, before any host is touched | goatcore [#2070](https://github.com/USAREUR-AF/goatcore/pull/2070) (0.12.0) |
| Packages | `goatbuilder bundle <env> --site <site> --ubuntu 24.04` mirrors every package a stand-up or join of that site can install, with its dependencies, into `apt/`. A run with `--bundle` lists it as the first apt source; with `--offline` it is the only one. Each host's apt still checks the archive's signature and each package's digest | goatcore [#2087](https://github.com/USAREUR-AF/goatcore/pull/2087), [#2115](https://github.com/USAREUR-AF/goatcore/pull/2115) (0.13.0) |
| Program files | The bundle fetches each declared download once, checks its digest, and stores it as `bin/<sha256>`; a run puts each where the roles expect it, so none is fetched. A download the bundle cannot carry is named in the manifest's `not_in_bundle` | goatcore [#2155](https://github.com/USAREUR-AF/goatcore/pull/2155), [#2144](https://github.com/USAREUR-AF/goatcore/pull/2144) (0.14.0) |
| Other apt sources | Docker's packages are mirrored, checked against the role's pinned key (GB-583); the package set follows the site's flags, so a site that does not install Tailscale does not need it | goatcore [#2239](https://github.com/USAREUR-AF/goatcore/pull/2239) (after 0.15.0) |
| goatlite | An offline goatlite no longer asks for downloads a goatlite never makes, and its image list holds every image its roles run | goatcore [#2142](https://github.com/USAREUR-AF/goatcore/pull/2142), [#2063](https://github.com/USAREUR-AF/goatcore/pull/2063) |
| The zero-SaaS lab | `ops/vm-image/zero-saas/` builds a site bundle while it has network, then stands its goatlite up from it with `--offline` | goatcore [#2141](https://github.com/USAREUR-AF/goatcore/pull/2141) (after 0.15.0) |

The bundle's signature and its item-by-item check (ADR 1277, ADR 1279) are not built.

## 7. A first goatnet

A new goatnet on the full preset used to stop at phase 1 on values a newcomer had no source for. The tree now carries an example first site at each release, and the commands that ask for a value say where it comes from.

| Change | What you see | PR |
|---|---|---|
| An example site at the release | `standup-config-preflight.py --scaffold-from _examples/zagros_hosts` starts a first site from `ops/ansible/group_vars/_examples/zagros_hosts/`: one core host on a LAN, built from the goatlite preset of the same tree. Phase 1 refuses an assay probe without its fabric read and ACL assertions | goatcore [#2200](https://github.com/USAREUR-AF/goatcore/pull/2200) |
| What phase 1 asks for | `goatbuilder secrets init` writes `OWNER_EMAIL` and `PLATFORM_ADMIN_SSH_PUBKEYS` into the env file and says what each is; GB-071's printed fix ends with `--mint-ca-if-missing` when the goatnet has no CA yet. `secrets init` and `exec` never blank a value you exported | goatcore [#2196](https://github.com/USAREUR-AF/goatcore/pull/2196), [#2224](https://github.com/USAREUR-AF/goatcore/pull/2224) |
| Post-quantum age keys | `ca-init` takes `age1pq1…` recipients, the kind `age-keygen` 1.4 makes by default, as well as classic `age1…` ones | goatcore [#2204](https://github.com/USAREUR-AF/goatcore/pull/2204) |
| goatlite | `lite.time_sources` and `lite.nts_sources` are accepted; a first stand-up gives phase 12 the management name phase 1 renders; a grown goatlite reads its pins from the merged pin table | goatcore [#2026](https://github.com/USAREUR-AF/goatcore/pull/2026), [#2128](https://github.com/USAREUR-AF/goatcore/pull/2128), [#2221](https://github.com/USAREUR-AF/goatcore/pull/2221) |
| Tutorials | Tutorials 0 and 1 clone at the newest release tag and check the release; tutorial 1 installs cosign and lists what a reader with no team store needs; tutorial 2 says where a joiner starts and what the founder declares first | goatcore [#2015](https://github.com/USAREUR-AF/goatcore/pull/2015), [#2235](https://github.com/USAREUR-AF/goatcore/pull/2235), [#2283](https://github.com/USAREUR-AF/goatcore/pull/2283), [#2285](https://github.com/USAREUR-AF/goatcore/pull/2285) |

## 8. Federation

Federation connects two goatnets so that each shares chosen data with the other. Each side's certificates come from its own CA, and each side signs the package that describes it; both can now be replaced on a running peering.

![goatbuilder federate rotate <partner> ca runs announce, which puts our next CA in our package beside the current one; after the partner confirms it and phase 14 passes, switch reissues our certificates under the next CA and keeps the old ones for switch --back; after phase 14 passes again, retire checks that every running certificate comes from the next CA; gap is for a package v1 peering or a CA that may be compromised, and distrust is not built.](figures/2026-12-05/ca-rotation.svg)

| Change | What you see | PR |
|---|---|---|
| Replacing our CA | `goatbuilder federate rotate <partner> ca` with no stage prints where the rotation stands. `announce`, `switch` (and `switch --back`), `retire` and `gap` run; each checks its preconditions first (GB-318), and `--dry-run` prints the stage's plan. `distrust` is not built (ADR 1242) | goatcore [#2086](https://github.com/USAREUR-AF/goatcore/pull/2086) (0.12.0), [#2203](https://github.com/USAREUR-AF/goatcore/pull/2203) (0.15.0) |
| Replacing our signing key | `goatbuilder federate rotate <partner> signing --new-seed <file>` keeps the previous seed beside the file, records the rotation, and runs phases 3 to 5. A seed shared with another peering is refused (GB-495); goatbuilder never makes a seed (ADR 1289, accepted) | goatcore [#2134](https://github.com/USAREUR-AF/goatcore/pull/2134) (0.13.0) |
| A partner's new signing key | A package signed with a partner's new key is held. `goatbuilder federate <partner>` binds it only when you give `--partner-key` and `--accept-partner-package`, both read aloud on a call with the partner | goatcore [#2084](https://github.com/USAREUR-AF/goatcore/pull/2084), [#2104](https://github.com/USAREUR-AF/goatcore/pull/2104) (0.12.0) |
| A partner's next CA | Phase 5 confirms a partner's announced next CA by its fingerprint and places the changed set once confirmed; a hand-placed CA file must name exactly the agreement's CAs | goatcore [#2027](https://github.com/USAREUR-AF/goatcore/pull/2027) (0.11.1) |
| The peering directory | saltlick hosts a `federation-package/v2` package, the version that carries a next CA | saltlick [#14](https://github.com/USAREUR-AF/saltlick/pull/14) |
| Federation from a goatlite | Phase 10 admits a partner, and `federate backout <partner>` removes one, on a goatlite's data router | goatcore [#2083](https://github.com/USAREUR-AF/goatcore/pull/2083), [#2119](https://github.com/USAREUR-AF/goatcore/pull/2119) (0.12.0) |
| Two drivers per side | When no one machine reaches both the edge and the core, phases 11 to 14 split between an edge driver and the controller. Gate row B10 is measured: both sides pass phases 1 to 14 in the federation test environment | goatcore [#2107](https://github.com/USAREUR-AF/goatcore/pull/2107), [#2207](https://github.com/USAREUR-AF/goatcore/pull/2207), [#2227](https://github.com/USAREUR-AF/goatcore/pull/2227) |
| Release tag | `goatbuilder federate` runs from a checkout at the release tag, judges it once and pins that commit on every play | goatcore [#2125](https://github.com/USAREUR-AF/goatcore/pull/2125) |

## 9. Sites that copy data between them

A goatnet with several sites copies its identity, mesh and admin stores between them with Spock, and each site keeps working when cut off. Changes in this window make the database image roll back safely, let an absent site catch up after days, and keep each one-site-only write at its owner site.

| Change | What you see | PR |
|---|---|---|
| Roll back the database image | `goatbuilder rollback postgres-spock --site <goatnet>` deploys each host's previous image through `postgres-spock-deploy.yml`, standbys before the primary, each host's replication and limits checked. Hosts that would go back to different images are refused with GB-554 | goatcore [#2122](https://github.com/USAREUR-AF/goatcore/pull/2122), [#2160](https://github.com/USAREUR-AF/goatcore/pull/2160); goatstuff [#182](https://github.com/USAREUR-AF/goatstuff/pull/182) |
| Catch-up after days | An absent site's replication slot lasts about 2.7 days at an idle site, not an hour: the slot's cap is 4 GB, and backups slow to every 15 minutes while a peer is behind | goatcore [#2012](https://github.com/USAREUR-AF/goatcore/pull/2012) |
| Writes at their owner site | The portal makes org edits, budgets and probation decisions only at the owner site; the id console keeps each offboard claim and key report at the site that took it, and takes one release action per hold; NetBird policy writers act only at a replicating hub | goatcore [#2129](https://github.com/USAREUR-AF/goatcore/pull/2129), [#2147](https://github.com/USAREUR-AF/goatcore/pull/2147), [#2149](https://github.com/USAREUR-AF/goatcore/pull/2149), [#2213](https://github.com/USAREUR-AF/goatcore/pull/2213), [#2289](https://github.com/USAREUR-AF/goatcore/pull/2289), [#2290](https://github.com/USAREUR-AF/goatcore/pull/2290) |
| Revocations at every site | A Hydra consent revoke ends the subject's consents and tokens at every site; a machine revoke in the portal is recorded in NetBird's ledger; a narrow role can deactivate a Kratos identity and nothing else | goatcore [#2092](https://github.com/USAREUR-AF/goatcore/pull/2092), [#2165](https://github.com/USAREUR-AF/goatcore/pull/2165), [#2108](https://github.com/USAREUR-AF/goatcore/pull/2108) |
| After a cut heals | NetBird peers get a current network map; the owner of an identity asserts it again | goatcore [#2234](https://github.com/USAREUR-AF/goatcore/pull/2234), [#2023](https://github.com/USAREUR-AF/goatcore/pull/2023) |

Two proposed decisions come with prototypes that no goatnet runs: ADR 1290, a compacted change journal from which a site returns after any length of outage (`ops/postgres/change-journal/`, goatcore [#2014](https://github.com/USAREUR-AF/goatcore/pull/2014)), and ADR 1296, which moves the three admin stores into one database, `goat_admin`, a schema each (goatcore [#2135](https://github.com/USAREUR-AF/goatcore/pull/2135)).

## 10. Machines

Network taps record traffic on a sensor link, either inline or listening on a copy of it. Their recording now survives a power cut, and the Raspberry Pi image builder takes its SSH keys from a list and runs without a terminal.

| Change | What you see | PR |
|---|---|---|
| Network taps survive a power cut | goatrope 0.4.0 writes its own ring of files, never truncates an earlier run's file, and syncs each batch to disk; 0.4.1 runs tcpdump in immediate mode, so frames reach the recorder as they are captured. Network taps run 0.4.1 | goatrope [#83](https://github.com/USAREUR-AF/goatrope/pull/83), [#85](https://github.com/USAREUR-AF/goatrope/pull/85); goatcore [#2219](https://github.com/USAREUR-AF/goatcore/pull/2219), [#2248](https://github.com/USAREUR-AF/goatcore/pull/2248) |
| `goatbuilder image rpi5` | Writes every key of a key list (`GOATBUILDER_AUTHORIZED_KEYS` or `--authorized-key`) and refuses without one (GB-515); asks for root once per card; reads a card on macOS; takes the Ubuntu release with `--ubuntu`; `--step flash --yes` erases the named card with no terminal | goatcore [#2049](https://github.com/USAREUR-AF/goatcore/pull/2049), [#2020](https://github.com/USAREUR-AF/goatcore/pull/2020), [#2028](https://github.com/USAREUR-AF/goatcore/pull/2028), [#2184](https://github.com/USAREUR-AF/goatcore/pull/2184) |
| Run output | `image` and `grow` print their steps as the other verbs print phases; a skipped or stopped step says why; `--progress json` carries the run's graph as one event | goatcore [#1997](https://github.com/USAREUR-AF/goatcore/pull/1997), [#1977](https://github.com/USAREUR-AF/goatcore/pull/1977), [#1994](https://github.com/USAREUR-AF/goatcore/pull/1994) |
| Downloads checked | Every file a role or playbook downloads is checked against a digest the repository declares, and `goat-get` and `goat-docs` serve only release assets that match | goatcore [#1971](https://github.com/USAREUR-AF/goatcore/pull/1971), [#1974](https://github.com/USAREUR-AF/goatcore/pull/1974) |

## 11. The goatbuilder 1.0 gate

The gate is the list of tests in `docs/design/goatbuilder-v1-gate.md` that decide when goatbuilder's work is finished. It now closes on a 0.x release, with no release candidate and no 1.0 tag: 1.0 names the finished work.

![The releases 0.11.0 to 0.15.0 are out; further 0.x releases build every remaining code row of the gate, including island mode (group I) and the machine types (group J); the 0.x release that closes the gate is cut only when every code row is built, and on it the upgrade, catalog and document tests, the cold-read drill and the hardware rows are run; 1.0 then means the work is finished, every row passed, not a tag.](figures/2026-12-05/gate.svg)

| Rows | Status now | PR |
|---|---|---|
| A4, A5, E1, E2, E3 | Measured on 0.15.0, the last 0.x release: the kept documents and error codes hold, and `goatbuilder update` moves an earlier install to 0.15.0 and back on linux-amd64, linux-arm64, darwin-arm64 and darwin-amd64. Each closes when the same run passes on the closing release | goatcore [#2298](https://github.com/USAREUR-AF/goatcore/pull/2298) |
| B10 | Measured: two drivers per side pass phases 1 to 14 | goatcore [#2227](https://github.com/USAREUR-AF/goatcore/pull/2227) |
| C3, C5, J16 | Measured: `status` reads real hosts with the 0.11.0 release; every refusal in the drill logs has its code; a network-gear jump box on bench hardware | goatcore [#1962](https://github.com/USAREUR-AF/goatcore/pull/1962), [#2102](https://github.com/USAREUR-AF/goatcore/pull/2102), [#1993](https://github.com/USAREUR-AF/goatcore/pull/1993) |
| J9, J12, J14, J22 | Measured at the CI tier; each hardware part is a later row in the closing release | goatcore [#2313](https://github.com/USAREUR-AF/goatcore/pull/2313), [#2228](https://github.com/USAREUR-AF/goatcore/pull/2228), [#2277](https://github.com/USAREUR-AF/goatcore/pull/2277) |
| I1, C2, I3 | I1 measured for the portal registry; C2 measured in part; I3 built in part, with a full-preset joined site run through phase 15 | goatcore [#2269](https://github.com/USAREUR-AF/goatcore/pull/2269), [#2279](https://github.com/USAREUR-AF/goatcore/pull/2279), [#2111](https://github.com/USAREUR-AF/goatcore/pull/2111) |
| B3 | Built: our CA's stages and our signing key's rotation; the row is not yet measured | goatcore [#2203](https://github.com/USAREUR-AF/goatcore/pull/2203), [#2192](https://github.com/USAREUR-AF/goatcore/pull/2192) |

`docs/operations/gate-program-practices.md` states how many people working gate rows at once coordinate (goatcore [#2303](https://github.com/USAREUR-AF/goatcore/pull/2303)).

## 12. Still in progress

These areas are moving now. Status words are the ones the repositories use.

| Area | State | Watch |
|---|---|---|
| Island mode: each write class on at every site | **Built in part** (I4); the partition drill on a standing two-site goatnet is **not measured** (I5) | goatcore [#2304](https://github.com/USAREUR-AF/goatcore/pull/2304), [#2319](https://github.com/USAREUR-AF/goatcore/pull/2319) |
| A joining site takes the founder's NetBird token at phase 11 | **In review** | goatcore [#2287](https://github.com/USAREUR-AF/goatcore/pull/2287) |
| Room for a 16-site mesh of four databases | **In review** | goatcore [#2292](https://github.com/USAREUR-AF/goatcore/pull/2292) |
| One derivation of every site name (ADR 1293) | **In review**: the decision, the derivation and the driver that renames a goatnet's sites | goatcore [#2059](https://github.com/USAREUR-AF/goatcore/pull/2059), [#2066](https://github.com/USAREUR-AF/goatcore/pull/2066), [#2067](https://github.com/USAREUR-AF/goatcore/pull/2067) |
| The `distrust` stage of a CA rotation | **Not built**: refused with GB-189 | `docs/design/federation-key-rotation.md` |
| A signed site bundle, checked item by item | **Not built** (ADR 1277, ADR 1279, accepted) | `docs/design/site-bundle.md` |
| Federation between two standing goatnets, and a cold read by a person outside the team | **Not measured** (rows B9, C4) | `docs/design/goatbuilder-v1-gate.md` |
| Kratos, Hydra and the consent UI at 26.2.0 | **In review** | goatcore [#1307](https://github.com/USAREUR-AF/goatcore/pull/1307) |

## About this entry

- **Window.** Pull requests merged from 3 December 2026, 23:22 UTC (the goatbuilder 0.11.0 release) to 5 December 2026, 11:25 UTC, in every public USAREUR-AF repository.
- **What "merged" means here.** A change is described as part of goat only when it merged into a repository's default branch. A pull request merged into any other branch is reported as in review.
- **The weekly listing.** [`weekly/`](weekly/INDEX.md) lists every merged pull request by kind, one page per ISO week, generated with no person or model in the loop. Written entries explain; the weekly listing is the complete record.
