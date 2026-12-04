# Changelog, 4 December 2026: goatbuilder 0.12.0, a security fix to apply now, and federation that works on goatlite sites

goatbuilder 0.12.0 fixes a security flaw for goatnets with more than one site. When the main site cut off a site it no longer trusted, that site kept exchanging user accounts, logins and sign-in tokens with every other site, and the cut was recorded as done. If you run more than one site, install 0.12.0 and run one command per site ([section 1](#1-do-this-now-the-security-fix)).

The release also lets a goatlite, a goatnet that runs on one machine, connect to a partner goatnet; until now that stopped partway through. Upgrading can stop five setups until you act; each is listed with what to do. This entry covers goatcore from the tag `goatbuilder/v0.11.1` to the tag `goatbuilder/v0.12.0` and follows [the entry for 13 to 16 November](2026-11-16-goatbuilder-0-7-joining-site-peer-faults.md); the [weekly listing](weekly/INDEX.md) has every merged pull request.

## In short

- **Apply the security fix now if your goatnet has more than one site.** Install 0.12.0, then run `ansible-playbook site-bootstrap.yml -e site_id=<site> --tags hub-directives` for each site ([section 1](#1-do-this-now-the-security-fix)).
- **An offline site setup fails in 0.12.0.** Setting up a site with no internet connection, from a prepared folder of downloads, stops before it changes anything: 0.12.0 checks the folder first, and its own command does not yet put everything in it. Set such a site up with an internet connection for now ([section 2](#2-what-can-break-when-you-upgrade)).
- **The database setup needs PostgreSQL 16.4 or later**, and sites that copy the portal's data between them must all run the newer portal ([section 2](#2-what-can-break-when-you-upgrade)).
- **A goatlite can now connect to a partner goatnet**, and the connection can be removed again ([section 3](#3-what-you-can-do-now-that-you-could-not-before)).
- **When a partner replaces the key it signs with, you can now accept the new key**, once a person confirms it on a call with the partner ([section 3](#3-what-you-can-do-now-that-you-could-not-before)).

## What to do

| If you | Do this | Why |
|---|---|---|
| run goatbuilder 0.11.1 or older | `goatbuilder update`, or download [goatbuilder/v0.12.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.12.0). Check out goatcore at the tag `goatbuilder/v0.12.0` | The security fix is in the setup scripts that the checkout holds, as well as in the release |
| run more than one site | The steps in [section 1](#1-do-this-now-the-security-fix) | The security fix |
| set up sites with no internet connection, run PostgreSQL older than 16.4, or copy portal data between sites | The matching line of [section 2](#2-what-can-break-when-you-upgrade) | Each stops after the upgrade until you act |

Nothing else in 0.12.0 needs an action. No setting, command flag or error code was removed.

goatbuilder's errors carry a code, such as GB-548 (the bundle lacks an item). `goatbuilder explain <code>` prints what it means and how to fix it, with no network.

---

## 1. Do this now: the security fix

A goatnet with several sites copies some of its databases between them, so each site keeps working when the others are out of reach. The main site (the hub) can cut a site it no longer trusts, for example a lost or captured one, out of that copying, and later reconnect it. Before 0.12.0, cutting a site off stopped only the copying of the mesh network's database. The copying of user accounts, logins, sessions and the apps allowed to sign users in carried on in both directions, and the hub recorded the cut as complete.

![Before 0.12.0, cutting a site off stopped the copying of the mesh network database only, and accounts, logins and sign-in tokens kept flowing to and from the cut-off site; with 0.12.0 all three databases stop](figures/2026-12-04/sever.svg)

**Who is affected.** A goatnet that copies its identity services between sites (`ory_spock_enabled: true`) and uses the hub's cut-off instructions (ADR 1205). The flaw matters once an attacker controls a site: the cut-off is the control meant for that case. Advisory [GHSA-3cxf-qw62-4vw7](https://github.com/USAREUR-AF/goatcore/security/advisories/GHSA-3cxf-qw62-4vw7), severity medium, covers goatbuilder 0.11.1 and older.

**What to do.**

1. Install goatbuilder 0.12.0, and check out goatcore at the tag `goatbuilder/v0.12.0`.
2. For each site, from that checkout: `ansible-playbook site-bootstrap.yml -e site_id=<site> --tags hub-directives`. This installs the fixed script on the site's management host.
3. On each site, check that `/usr/local/sbin/spock-hub-directives.sh` contains the text `node_name IN (`.
4. If you cut a site off before step 2, that site is still exchanging identity data. At every other site, in the `kratos` and `hydra` databases, run the query from the advisory: `SELECT spock.sub_disable(s.sub_name, true) FROM spock.subscription s JOIN spock.node n ON n.node_id = s.sub_origin WHERE n.node_name = '<node>_<db>';`

**What changed.** The script looked for the site under its plain name in every database, but in the identity databases the site's name carries the database's name as a suffix (`<node>_kratos`, `<node>_hydra`). It now matches both forms ([#2077](https://github.com/USAREUR-AF/goatcore/pull/2077)).

## 2. What can break when you upgrade

Each setup below worked, or seemed to work, on 0.11.1 and stops on 0.12.0 until you act.

| If you | What you see on 0.12.0 | What to do | PR |
|---|---|---|---|
| set up a site with no internet connection: `goatbuilder --offline standup --bundle <dir>`, where `<dir>` is a site bundle, the folder of images, programs and packages that `goatbuilder bundle` prepares | Before it changes any machine, the run stops with error GB-548 (the bundle lacks an item) and lists each missing item. With a bundle that `goatbuilder bundle` 0.12.0 writes, it always stops, because that command does not yet put programs or packages in the bundle. | Set the site up with an internet connection, without `--offline`: the run then downloads what the bundle lacks. See [section 5](#5-not-finished-in-0120) for when this is fixed | [#2070](https://github.com/USAREUR-AF/goatcore/pull/2070) |
| run PostgreSQL older than 16.4 on any site | The database setup steps stop with error GB-498 (PostgreSQL older than 16.4) | Upgrade PostgreSQL to 16.4 or later | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| have a database with a stored role setting (`ALTER DATABASE ... SET role`) | The database setup steps stop with error GB-511 (a database carries a role setting), which prints the `RESET` command for each setting | Find out who set it, then run the printed command | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| copy the portal's registry between sites (`spock-mesh-peering`) | The connection between sites is refused until every site runs portal registry version 13. A portal without it refuses to start (`ErrSiteNotInstalled`) | At every site, run a portal image built from goatcore at or after [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056); set `goatnet_site` wherever `goatnet_hub_site` is set; run the `goat-zenoh-portal-store` role | [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056), [#2098](https://github.com/USAREUR-AF/goatcore/pull/2098) |
| compare copied data between two sites with `spock-drift-watch`, or rebuild one from the other with `spock-reseed.py` | The way rows are compared changed, so both sites of a pair must run the same version. A comparison whose database user is an administrator (superuser) is skipped with GB-544 (a database user that may not read it), and its metric `spock_ace_drift_readable` reads 0 | Upgrade both sites of a pair together. Give each comparison a database user that can log in and is not an administrator | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |

These changes need no action but change what you see:

- **Scripts that read goatbuilder's stderr.** With `-o json` or `-o yaml`, a failed command now also writes `(GB-NNN — goatbuilder explain GB-NNN)` there; stdout is unchanged ([#2071](https://github.com/USAREUR-AF/goatcore/pull/2071)).
- **`goatbuilder federate rotate <partner> ca`** used to refuse with GB-282 (replacing the certificate authority is not built). It now prints a status and exits 0 ([section 3](#3-what-you-can-do-now-that-you-could-not-before)) ([#2086](https://github.com/USAREUR-AF/goatcore/pull/2086)).
- **A joining site runs a standby copy of the key service** unless its settings name an older key-service image ([#2118](https://github.com/USAREUR-AF/goatcore/pull/2118)).
- **When you next update the `postgres-spock` database image**, keep 8 GB free on each site's Docker volume: it keeps up to 4 GB of change history, so a site out of reach for about 2.7 days, not one hour, can still catch up at an idle site ([#2012](https://github.com/USAREUR-AF/goatcore/pull/2012)).

## 3. What you can do now that you could not before

**Connect a goatlite to a partner goatnet.** Federation connects two goatnets so each can share chosen data with the other. Its tenth step admits the partner on your own data router. On a goatlite, whose data router uses `zenoh_identity_model: per-uuid-slot-pool`, that step stopped with error GB-194 (the partner cannot be admitted), or with GB-236 (a setting cannot be read) when it read where your controller keeps its files. It now works, and shows every change to your router, including all the partner can reach, for your approval before the router restarts. `goatbuilder federate backout <partner>` removes the partner again. What you do: nothing ([#2083](https://github.com/USAREUR-AF/goatcore/pull/2083), [#2119](https://github.com/USAREUR-AF/goatcore/pull/2119)).

**Run federation from a checkout at the release tag.** The federation guide asks you to check out goatcore at the release's tag, but such a run stopped at its second step with GB-064 (the checkout is behind the main branch). It now accepts the tag, as `goatbuilder standup` already did ([#2125](https://github.com/USAREUR-AF/goatcore/pull/2125)).

**Accept a partner's new signing key.** A partner signs the package that describes its side of the federation. When it replaced that key, your run refused its next package. Now the package is held, and `goatbuilder federate <partner>` accepts it only when you give the new key with `--partner-key` and the package's fingerprint with `--accept-partner-package`, both read aloud on a call with the partner. A missing value stops the run with GB-192 (a confirmation is waiting) and a wrong one with GB-191 (a value does not match); in both cases nothing is changed ([#2084](https://github.com/USAREUR-AF/goatcore/pull/2084), [#2104](https://github.com/USAREUR-AF/goatcore/pull/2104)).

**See where replacing your certificate authority stands.** The certificate authority signs the certificates your side presents to a partner, and replacing it runs in stages. `goatbuilder federate rotate <partner> ca` now prints which stage it is at and what comes next, and changes nothing. Naming a stage (`announce`, `switch`, `retire`, `gap`) checks whether it could run and names what is missing, with GB-318 (a stage cannot run yet). The stages themselves do not run yet ([#2086](https://github.com/USAREUR-AF/goatcore/pull/2086)).

**Finish federation when the two sides are run by different people.** In a federation declared `drivers: two`, a second person runs the machine facing the partner, and that person cannot reach your network's center. The step that starts that machine's router now runs: your side checks its own router, hands over the certificates (never a key), and checks the other person's result with `goatbuilder federate import`. This has not yet run on real machines ([#2107](https://github.com/USAREUR-AF/goatcore/pull/2107), [#2082](https://github.com/USAREUR-AF/goatcore/pull/2082), [#2127](https://github.com/USAREUR-AF/goatcore/pull/2127)).

## 4. Other fixes and changes

None of these needs an action.

| Area | What was wrong, and what changed | PR |
|---|---|---|
| Setting up a site | A site set up from 0.11.1 showed `mgmt-host-bootstrap` as `pending: no record yet` in `goatbuilder status`, and adding a machine stopped at its final check; that service runs only on demand, so no record is expected now. A missing Go toolchain now stops the run with GB-551 (a certificate tool cannot be built), naming the Go version needed. NetBird client 0.76.3 installs from its release package where the package source lacks it. Two downloads moved from `/tmp`, which a reboot empties, to `/var/cache` | [#2103](https://github.com/USAREUR-AF/goatcore/pull/2103), [#2069](https://github.com/USAREUR-AF/goatcore/pull/2069), [#2113](https://github.com/USAREUR-AF/goatcore/pull/2113), [#2094](https://github.com/USAREUR-AF/goatcore/pull/2094) |
| Setting up a goatlite | The list of images a goatlite needs missed seven, so a goatlite with no internet connection tried to download them. The identity server for machines (SPIRE) is now accepted on the goatlite's local network address | [#2063](https://github.com/USAREUR-AF/goatcore/pull/2063), [#2068](https://github.com/USAREUR-AF/goatcore/pull/2068) |
| Adding a site with shared identity data | Adding a site stopped at step 13 because four login-service tables had the wrong owner; the next run corrects the owner | [#2126](https://github.com/USAREUR-AF/goatcore/pull/2126) |
| Federation | When the partner agreement named a connection type this version has no setup for, the refusal had no error code. It now shows GB-553 (no setup for the agreed connection type) with the types available | [#2075](https://github.com/USAREUR-AF/goatcore/pull/2075) |
| Sites that copy data | The id console now lists values two cut-off sites each took (an email, a key, a name). Revoking an app's sign-in at one site now ends it at every site. A new database role can deactivate a user account and nothing else. These reach a site when its images and setup are updated | [#2080](https://github.com/USAREUR-AF/goatcore/pull/2080), [#2092](https://github.com/USAREUR-AF/goatcore/pull/2092), [#2108](https://github.com/USAREUR-AF/goatcore/pull/2108) |
| Raspberry Pi images | A disk-unlock setup script reported a network driver missing when it was present. A disk-unlock step for Ubuntu 26.04 exists as a script; `goatbuilder image` does not run it yet | [#2096](https://github.com/USAREUR-AF/goatcore/pull/2096), [#2079](https://github.com/USAREUR-AF/goatcore/pull/2079), [#2105](https://github.com/USAREUR-AF/goatcore/pull/2105), [#2123](https://github.com/USAREUR-AF/goatcore/pull/2123) |
| For contributors | Test, CI and design-document changes: [#2089](https://github.com/USAREUR-AF/goatcore/pull/2089), [#2093](https://github.com/USAREUR-AF/goatcore/pull/2093), [#2091](https://github.com/USAREUR-AF/goatcore/pull/2091), [#2106](https://github.com/USAREUR-AF/goatcore/pull/2106), [#1690](https://github.com/USAREUR-AF/goatcore/pull/1690), [#2097](https://github.com/USAREUR-AF/goatcore/pull/2097), [#2112](https://github.com/USAREUR-AF/goatcore/pull/2112), [#2116](https://github.com/USAREUR-AF/goatcore/pull/2116), [#2076](https://github.com/USAREUR-AF/goatcore/pull/2076), [#2055](https://github.com/USAREUR-AF/goatcore/pull/2055), and the 1.0 gate rows [#2099](https://github.com/USAREUR-AF/goatcore/pull/2099), [#2101](https://github.com/USAREUR-AF/goatcore/pull/2101), [#2102](https://github.com/USAREUR-AF/goatcore/pull/2102), [#2109](https://github.com/USAREUR-AF/goatcore/pull/2109), [#2111](https://github.com/USAREUR-AF/goatcore/pull/2111) | |

## 5. Not finished in 0.12.0

| What | State | What to do meanwhile |
|---|---|---|
| Setting up a site with no internet connection from a bundle | `goatbuilder bundle --ubuntu <release>` puts the site's Ubuntu packages in a bundle. It merged after the 0.12.0 tag ([#2087](https://github.com/USAREUR-AF/goatcore/pull/2087)) and is not in 0.12.0. Putting the other downloaded programs in a bundle is not built, so `--offline` still stops after that change | Set the site up with an internet connection |
| Replacing your certificate authority | The stages are checked, but none runs | Keep the current certificate authority |
| Replacing your own signing key | In review ([#2134](https://github.com/USAREUR-AF/goatcore/pull/2134)) | Keep the current key |
| Federation run by two people | Built, not yet run on real machines | Nothing; report what you see |
| A goatlite that uses its own image registry | Images that only a setup step names still come from ghcr.io ([#2064](https://github.com/USAREUR-AF/goatcore/issues/2064), open) | Allow access to ghcr.io |
