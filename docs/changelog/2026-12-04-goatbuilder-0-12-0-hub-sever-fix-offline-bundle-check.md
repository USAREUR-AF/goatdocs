# Changelog, 4 December 2026: goatbuilder 0.12.0 fixes a hub sever that left identity data replicating, and an offline stand-up checks its bundle first

goatbuilder 0.12.0 is published. It is the patched release for security advisory [GHSA-3cxf-qw62-4vw7](https://github.com/USAREUR-AF/goatcore/security/advisories/GHSA-3cxf-qw62-4vw7): a hub's `sever_site` or `restore_site` directive now changes the subject site's Kratos and Hydra replication, as well as its NetBird replication. An offline stand-up now checks its site bundle before it touches a host, and refuses a bundle that lacks anything the run needs, which today is every bundle. Federation also works on a goatlite core, a peering with two drivers can start its edge router, and the rotation of our CA and of a partner's signing key each have their first command.

This entry covers one release: the goatcore commits from the tag `goatbuilder/v0.11.1` to the tag `goatbuilder/v0.12.0`, the pull requests that merged them, and the Ansible roles, scripts and services that goatbuilder installs or runs. Each change links its pull request. Releases between 0.7.2 and 0.11.1 are in goatbuilder's [`CHANGELOG.md`](https://github.com/USAREUR-AF/goatcore/blob/main/crates/goatbuilder/CHANGELOG.md) and the [weekly listing](weekly/INDEX.md). The previous written entry is [the entry for 13 to 16 November](2026-11-16-goatbuilder-0-7-joining-site-peer-faults.md).

## In short

- **Security: install 0.12.0 and apply the hub directives role again on every Spock site.** Before the fix, a sever left the severed site's identities, sessions and OAuth2 clients replicating to every other site, and the directive was still recorded as applied ([section 1](#1-security-fixes)).
- **Breaking: `goatbuilder --offline standup --bundle <dir>` refuses every bundle that `goatbuilder bundle` writes today.** It refuses before it touches a host and lists each missing image, binary and package. `goatbuilder bundle` in 0.12.0 does not write binaries or packages into a bundle ([section 5](#5-standing-up-and-joining-sites)).
- **Breaking: the store roles stop on a Postgres server older than 16.4, and on a store database that carries a role setting.** Every psql session they run as `postgres` in a database a login owns now starts with `role=none` and reads that login's tables with `COPY` ([section 1](#1-security-fixes)).
- **Breaking: replicating the portal registry between sites needs its schema version 13 at every site.** `spock-mesh-peering` refuses to wire `portal_registry` below version 13, and a site that names a hub must also set `goatnet_site` ([section 7](#7-data-services-at-sites-that-replicate)).
- **Federation works with a goatlite core.** `goatbuilder federate <partner>` admits a partner on a core router with `zenoh_identity_model: per-uuid-slot-pool`, and `federate backout` removes it again ([section 2](#2-federating-with-a-goatlite-core)).
- **A peering declared `drivers: two` can start its edge router.** The controller checks our core router, and the edge driver starts the edge router ([section 3](#3-two-driver-peerings-start-the-edge-router)).
- **Key rotation has its first commands.** `goatbuilder federate rotate <partner> ca` prints where our CA's rotation stands and checks each stage. A federation run binds a partner's new signing key when a person gives both values from the call ([section 4](#4-key-rotation-our-cas-stages-and-a-partners-new-signing-key)).
- **A stand-up from a checkout at 0.12.0 no longer fails `founder-status` on `mgmt-host-bootstrap`.** A checkout at 0.11.1 reports it as pending on every management host ([section 5](#5-standing-up-and-joining-sites)).

## What to do

| If you | Do this | Why |
|---|---|---|
| run goatbuilder 0.11.1 or older | Run `goatbuilder update`, or download [goatbuilder/v0.12.0](https://github.com/USAREUR-AF/goatcore/releases/tag/goatbuilder/v0.12.0) (release [#2131](https://github.com/USAREUR-AF/goatcore/pull/2131)). Check out goatcore at the tag `goatbuilder/v0.12.0` for the roles and plays. `goatbuilder update --check` shows the served version and changes nothing | 0.12.0 is the patched version of GHSA-3cxf-qw62-4vw7 |
| replicate Kratos and Hydra with Spock (`ory_spock_enabled: true`) and use hub directives (ADR 1205) | From that checkout, on every Spock site: `ansible-playbook site-bootstrap.yml -e site_id=<site> --tags hub-directives`. Then check that `/usr/local/sbin/spock-hub-directives.sh` on each site contains `node_name IN (` | The role installs the fixed script. A sever applied before the fix left the subject's `kratos` and `hydra` subscriptions enabled; the advisory gives the query that disables them at each other site ([#2077](https://github.com/USAREUR-AF/goatcore/pull/2077)) |
| stand up a site with no route out, with `--offline standup --bundle` | Expect GB-548 (the bundle lacks an item) before the first phase. It lists each missing item by kind and name, and no host is touched | `goatbuilder bundle` does not yet write binaries or packages into a bundle ([#2070](https://github.com/USAREUR-AF/goatcore/pull/2070)) |
| run the store roles, the cutover playbooks, `postgres-encoding-migrate` or `spock-reseed.py` | Run Postgres 16.4 or later on each server they reach. Clear any role setting on a store database: GB-511 (a store database carries a role setting) names the `RESET` for each one | Older servers lack a session option the roles now set, and stop with GB-498 (Postgres older than 16.4) ([#2060](https://github.com/USAREUR-AF/goatcore/pull/2060)) |
| run `spock-drift-watch` or `spock-reseed.py` between sites | Upgrade both peers of a pair together. Give each drift-watch entry a peer user that can log in and is neither a superuser nor a member of one | The row hashes changed. An entry with a superuser peer user is skipped with GB-544 (a peer user that may not read it), and its `spock_ace_drift_readable` metric reads 0 ([#2060](https://github.com/USAREUR-AF/goatcore/pull/2060)) |
| replicate the portal registry between sites with `spock-mesh-peering` | At every site, run a portal image built from goatcore at or after [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056). Set `goatnet_site` wherever `goatnet_hub_site` is set, and run the `goat-zenoh-portal-store` role | The schema floor is 13. The store role fails a run that names a hub and no site, and the portal refuses to start without the installer's site record ([#2056](https://github.com/USAREUR-AF/goatcore/pull/2056), [#2098](https://github.com/USAREUR-AF/goatcore/pull/2098)) |
| stood up a site from a checkout at 0.11.1 | Move the checkout to `goatbuilder/v0.12.0` before you run `goatbuilder status` or `join-node` | 0.11.1's pins make `status` and the `deploy-ledgers-match-main` row report `mgmt-host-bootstrap` as `pending: no record yet` ([#2103](https://github.com/USAREUR-AF/goatcore/pull/2103)) |
| join sites whose group_vars pin no `grant_keyd_image` | Nothing. join-node now runs the joining site's key service in standby | The goatnet-wide pin in `ops/ansible/group_vars/all.yml` moved to a grant-keyd image that knows the standby option. A site that pins an older image still skips the standby ([#2118](https://github.com/USAREUR-AF/goatcore/pull/2118)) |
| move your `postgres-spock` image pin to a build from this range | Keep 8 GB free on each site's Docker data volume | `max_slot_wal_keep_size` rises from 1 GB to 4 GB, so an absent subscriber's slot lasts about 2.7 days at an idle site, up from about an hour ([#2012](https://github.com/USAREUR-AF/goatcore/pull/2012)) |
| parse goatbuilder's stderr under `-o json` or `-o yaml` | Expect a second line after a coded refusal: `  (GB-NNN — goatbuilder explain GB-NNN)` | stdout is unchanged ([#2071](https://github.com/USAREUR-AF/goatcore/pull/2071)) |
| script around `goatbuilder federate rotate <partner> ca` | Expect exit 0 and a status report with no stage word. A stage word has its preconditions checked; the refusals are listed in section 4 | It used to refuse every `ca` with GB-282 (rotating our CA needs a decision) ([#2086](https://github.com/USAREUR-AF/goatcore/pull/2086)) |

Nothing else in 0.12.0 needs an action. No configuration key, flag or error code was removed.

## Who should read what

| If you | Read | Because |
|---|---|---|
| run a goatnet with more than one site | [1](#1-security-fixes), [7](#7-data-services-at-sites-that-replicate) | the security fix, the Postgres session rules, and the portal registry's new floor |
| federate with another goatnet | [2](#2-federating-with-a-goatlite-core), [3](#3-two-driver-peerings-start-the-edge-router), [4](#4-key-rotation-our-cas-stages-and-a-partners-new-signing-key) | admission on a goatlite core, two drivers starting the edge router, and key rotation |
| stand up or join a site | [5](#5-standing-up-and-joining-sites) | the offline bundle check and the stand-up fixes |
| script around goatbuilder | [6](#6-error-codes-and-output) | the new error codes and the stderr line under `-o json` |
| build Raspberry Pi images | [8](#8-raspberry-pi-images) | a fix for the 24.04 scripts, and the 26.04 Tang step |
| contribute code or documents | [9](#9-tests-ci-and-documents) | test, CI and gate-document changes |

Each pull request's page names its author.

---

## 1. Security fixes

A hub's `sever_site` directive is meant to cut a site the goatnet no longer trusts out of replication, and it stopped only the site's NetBird replication. 0.12.0 fixes it, and the store roles' Postgres sessions are hardened further.

| Change | What you see | PR |
|---|---|---|
| A sever or restore reaches the subject's Kratos and Hydra subscriptions. Advisory [GHSA-3cxf-qw62-4vw7](https://github.com/USAREUR-AF/goatcore/security/advisories/GHSA-3cxf-qw62-4vw7), severity medium, affects goatbuilder 0.11.1 and older, patched in 0.12.0 | A site's Spock node is `<node>` in the `netbird` database and `<node>_<db>` in `kratos` and `hydra`. The directive script matched `<node>` only, so a sever changed the `netbird` subscriptions alone and was still recorded as applied. Each database now matches exactly `<node>` or `<node>_<db>`. It affects a goatnet with `ory_spock_enabled: true` that uses hub directives. The upgrade and the manual workaround are in the "What to do" table | [#2077](https://github.com/USAREUR-AF/goatcore/pull/2077) |
| Every psql session a store role, playbook or script runs as `postgres` in a store database starts with `search_path=pg_catalog,pg_temp`, `restrict_nonsystem_relation_kind=view,foreign-table`, `standard_conforming_strings=on` and `role=none` | This follows the fix for advisory [GHSA-gcm3-xj25-hjmq](https://github.com/USAREUR-AF/goatcore/security/advisories/GHSA-gcm3-xj25-hjmq), in which a service's database login could make itself superuser; its first part shipped in 0.11.0. Tables a login owns are read with `COPY ... TO STDOUT`. New stops: GB-498 (Postgres older than 16.4), GB-511 (a store database carries a role setting), and GB-499 (`spock-reseed.py` found a table that changed under it, or a column type defined outside `pg_catalog`). `spock-drift-watch` skips an entry whose peer user is a superuser or a member of one, with GB-544 (a peer user that may not read it); the run still exits 0. `herd-audit-forward.sh` refuses such a `HERD_PG_USER`. The probe-table step of `postgres-encoding-migrate` needs a database owner that can log in. `ops/ci/check-postgres-psql-search-path.py` requires all four options | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |

## 2. Federating with a goatlite core

Phase 10 (admission) of `goatbuilder federate <partner>` stopped with GB-194 (the edge cannot be admitted) on every goatlite core, because it fetched an access-control fragment that only a per-vendor core has. On a core with `zenoh_identity_model: per-uuid-slot-pool`, admission now writes the partner's entry in `zenoh_sovereign_peerings` and lets the goat-zenoh role render the whole access control.

| Change | What you see | PR |
|---|---|---|
| Admission on a slot-pool core | With `FED_CORE_ACL_ORG` unset, admission fetches and places no org fragment. Its dry run runs only the role's `zenoh-admit` tasks, in check mode with `--diff`. The summary shows the whole diff, every entry the partner can reach, the compose file, and each CA certificate by fingerprint and subject; the approval digest binds all of them. It always recreates the router, checks the new container is running, then reads the configuration back. It writes no rollback-ledger row. Per-vendor cores, and `FED_CORE_ACL_ORG`, work as before | [#2083](https://github.com/USAREUR-AF/goatcore/pull/2083) |
| What admission refuses | GB-195 (the dry run refused the admission): a configuration or compose file the router or Docker Compose would read differently from what the summary shows, a compose file outside the role template's tree, a symbolic link where the router reads its configuration or TLS files, a non-TLS endpoint, a CA bundle that changes before the restart. GB-236 (a role value does not resolve): an inventory value that is not plain, an inventory that sets `goat_zenoh_admit_restart`, or fleet pins that deploy the router with a play other than `zenoh-deploy.yml`. GB-194 (the edge cannot be admitted): `FED_CORE_ACL_SEED` or `FED_CORE_ACL_OUT` on such a core. A change to `access_control.enabled` or `default_permission` is refused. GB-196 (the core does not hold what was approved): the restart happened, but the CA bundle changed after it or the core does not hold what was approved | [#2083](https://github.com/USAREUR-AF/goatcore/pull/2083) |
| Back-out on a slot-pool core | `goatbuilder federate backout <partner>` takes the partner out of `zenoh_sovereign_peerings`, runs the role's play, and converges only when the live configuration no longer holds the partner's rules. `peering-backout.yml` works on such a core | [#2083](https://github.com/USAREUR-AF/goatcore/pull/2083) |
| The router leaf goes where the play reads it | `ops/ansible/group_vars/all.yml` declares `goat_controller_state_dir` as `{{ lookup('env', 'HOME') }}/.goat/state`, and admission refused that with GB-236 (a role value does not resolve) on every goatlite core. Admission now renders that one form as the role's `goat_leaf` filter does. Every other templated value is still refused | [#2119](https://github.com/USAREUR-AF/goatcore/pull/2119) |
| `federate` runs from a checkout at its release tag | Such a run stopped at phase 2 (preparing what the package measures) with GB-064 (checkout behind the trunk), because each play judged the tag against the trunk's `main`. `goatbuilder federate` now judges the checkout once before its first phase, as `standup` does, and passes the judged commit to every play. A checkout behind `main` is still refused | [#2125](https://github.com/USAREUR-AF/goatcore/pull/2125) |
| An unagreed transport is coded | When the signed agreement selects a transport this checkout has no play for, phase 11 (open the transport) refuses as before and opens neither transport. Its phase label, and so its failed row, now carries GB-553 (no play for the agreed transport), which names the transports there are plays for and how to resume | [#2075](https://github.com/USAREUR-AF/goatcore/pull/2075) |

## 3. Two-driver peerings start the edge router

A peering declared `drivers: two` now hands phase 12 (the edge router) between the controller and the edge driver, as it already did phases 1, 2, 3, 11, 13 and 14. The edge driver has no route to our core, so the controller runs the edge router's checks against the core itself.

![On a peering declared drivers: two, the edge-router step is split: the controller checks our core router and stops with a hand-off that carries certificates but never a key, the edge driver starts the edge router and writes one result per edge host, the controller imports those results, and a run resumed at that step checks our core again before it starts the republisher](figures/2026-12-04/phase12.svg)

| Change | What you see | PR |
|---|---|---|
| The edge-router step is handed off | The controller runs `peering-zenoh-core-checks.yml` on `<with>_core`, then stops. The stop carries what phase 9 (apply) rendered for the edge group, the agreement, the two edge certificates phase 8 (peering leaves) signed, our CA's certificate, the partner's CA and the core checks' record, never a key. The edge driver runs `peering-zenoh-edge.yml`, and a final play writes one result per edge host. `goatbuilder federate import` checks each result against what was carried, and refuses a result that does not match with GB-277 (an edge result cannot be imported). `--from 12` checks our core again, then runs `peering-republisher.yml` on our core. Not measured: no two-driver run has reached this step on real hosts | [#2107](https://github.com/USAREUR-AF/goatcore/pull/2107) |
| A later stop cannot change the edge's certificates | A later stop at this step that would hand the edge other certificates than the first stop, or than an edge host runs with, is refused with GB-549 (other certificates for a running edge). Changing them is a rotation, which stays refused on two drivers with GB-267 (not built on two drivers) | [#2107](https://github.com/USAREUR-AF/goatcore/pull/2107) |
| The edge checks our core only through the controller's record | goat-zenoh-edge's two read-only checks against our core (key storage and ingress storage) live in `tasks/core-checks.yml`. On the edge, `goat_zenoh_edge_core_checked` set to the digest of the checked grant skips them. Any other value, such as another grant or a check switch turned off, is refused with GB-550 (not the grant the controller checked) before the role writes anything | [#2082](https://github.com/USAREUR-AF/goatcore/pull/2082) |
| The controller's check writes nothing on the core | `peering-zenoh-core-checks.yml` includes the task file by path, so the role's `rollback-ledger` dependency no longer runs on the core and fails there. A deployment's `goat_zenoh_edge_core_config_path` or `goat_zenoh_edge_core_container` reaches both drivers' checks | [#2127](https://github.com/USAREUR-AF/goatcore/pull/2127) |

## 4. Key rotation: our CA's stages and a partner's new signing key

`goatbuilder federate rotate <partner> ca` no longer refuses outright: it reports where our CA's rotation stands and checks each stage before anything runs. The stages' own runs are not built. A partner that changes the key it signs its package with can now be bound to the new key in phase 5 (the exchange through the directory), but only with both values read aloud on the call.

![goatbuilder federate rotate partner ca now prints where our CA's rotation stands and checks the preconditions of each stage, announce, switch, retire and gap; a failed precondition is refused with error GB-318 (a stage cannot run yet), and because the stages' runs are not built, a stage whose preconditions hold is refused too](figures/2026-12-04/castages.svg)

| Change | What you see | PR |
|---|---|---|
| `rotate <partner> ca` with no stage word | Prints where our CA's rotation stands on that peering and the next stage. It changes nothing, journals no run and asks for no confirmation, so it needs no `--yes` without a terminal | [#2086](https://github.com/USAREUR-AF/goatcore/pull/2086) |
| `rotate <partner> ca <stage>` | The stage words are `announce`, `switch`, `retire`, `gap` and `distrust`. `announce` takes `--next-ca <PEM>`, our next CA's certificate alone, valid for at least a leaf's lifetime (`FED_LEAF_DAYS`); `gap` takes `--compromised`. A failed precondition is the new code GB-318 (a CA rotation stage cannot run yet), naming it. A stage whose preconditions hold is refused with GB-189 (the stage is not run by this release), because its run is not built. An unknown word is GB-282 (rotating our CA needs a decision). The read-back that `retire` needs is not built, so `retire` is always refused (ADR 1242) | [#2086](https://github.com/USAREUR-AF/goatcore/pull/2086) |
| The directory step saves a package signed by a partner's new key | When the partner's package for us fails the key in our keyring, but its upload signature and its own signature verify under the key the directory binds for the partner, the package is saved as `$FED_WORK/theirs.rekey.json`, with the new key in `theirs.rekey.json.key`. Nothing is placed and the keyring is unchanged. The warning prints the new key in groups of four and the package's digest (ADR 1289) | [#2084](https://github.com/USAREUR-AF/goatcore/pull/2084) |
| The federation run binds the new key | Phase 5 (the exchange through the directory) of `goatbuilder federate <partner>` places that package only when both values are given: the new key (`--partner-key`, or typed at a terminal) and the package's digest (`--accept-partner-package`, or `yes` at a terminal). The package must verify under the key and name the declared partner; an older package is still refused with GB-308 (the offered package is older than the one held). On success the old package is kept aside, the keyring line is rewritten, and the journal records `partner-key-rebound`. A missing value stops the run with GB-192 (a confirmation is waiting), and a wrong one fails it with GB-191 (a confirmation value does not match); nothing is placed. If the keyring cannot be written, the old package is put back, with GB-184 (the working folder cannot be written) | [#2104](https://github.com/USAREUR-AF/goatcore/pull/2104) |

![When a partner signs its package with a new key, the directory step saves that package and places nothing; the federation run places it and rewrites the keyring only when a person gives both the new key and the package digest read aloud on the call, and a missing or wrong value stops the run with nothing placed](figures/2026-12-04/rekey.svg)

## 5. Standing up and joining sites

An offline stand-up now finds out before its first phase whether its bundle holds everything, instead of failing partway through on a download. The other changes remove stops that a stand-up or a join met: a missing enrollment tool, images and downloads a bundle did not carry, a goatlite's SPIRE bind, a management-host image reported pending, a NetBird client version with no digest, and Kratos tables with the wrong owner.

| Change | What you see | PR |
|---|---|---|
| `goatbuilder --offline standup --bundle <dir>` checks the bundle first | Before its first phase (the gates) it checks every image digest the site's pins name, every download the roles declare with a digest (in `bin/<sha256>`, with those bytes), and every package in the bundle's `packages.txt`. When anything is missing it refuses with GB-548 (the bundle lacks an item), listing each item by kind and name, and touches no host. A download with no declared digest is listed too, because no bundle can carry it. A run without `--offline` is not checked | [#2070](https://github.com/USAREUR-AF/goatcore/pull/2070) |
| A missing enrollment tool is coded | When a stand-up mints its certificates, it builds `cert-sign` and `ca-init` from `ops/enrollment` with `go` if they are not on `PATH`. When `go` is missing, the build fails, or the source is absent, `ops/scripts/mint-site-certs.sh` stops with GB-551 (an enrollment tool cannot be built), naming the tool and the Go version `ops/enrollment/go.mod` asks for | [#2069](https://github.com/USAREUR-AF/goatcore/pull/2069) |
| The goatlite image list holds every image a goatlite runs | `ops/scripts/standup-images.py --preset lite`, which a prepared VM image, a site bundle and the local-registry recipe read, now adds seven images that roles name with no pin: the NetBird dashboard, grant-keyd, spiffe-helper, CoreDNS, Ory Hydra, Ory Kratos and Traefik. With `--image-registry`, a goat image that only a role names still comes from ghcr.io, so the list leaves it out and names it on stderr | [#2063](https://github.com/USAREUR-AF/goatcore/pull/2063) |
| Two downloads move out of `/tmp` | The chrony_exporter tarball goes to `chrony_exporter_download_dir` (default `/var/cache/ntp-hygiene`), and `rathole.zip` for `site-rathole-client.yml` to `/var/cache/site-rathole-client`. A file a bundle places there survives the baseline play's reboot | [#2094](https://github.com/USAREUR-AF/goatcore/pull/2094) |
| A goatlite's SPIRE server binds on its LAN address | A bind on a `mesh_ip_a` outside 100.64.0.0/10 is accepted without `spire_server_bind_on_mesh`; the role refused it, and join-node's plan refused it with GB-490 (no path to the SPIRE server). For a server that is no NetBird peer, join-node no longer stops undecided with GB-491 (the mesh path is not limited by the live policy); a run-time check confirms the mesh inventory names it nowhere | [#2068](https://github.com/USAREUR-AF/goatcore/pull/2068) |
| `mgmt-host-bootstrap` is no longer reported pending | `ops/pins/fleet-pins.yaml` sets no ledger component for it, because it runs on demand and no play writes its deploy-ledger row. With 0.11.1's pins, `goatbuilder status` and the `deploy-ledgers-match-main` row reported it pending on every management host, and join-node stopped at phase 15 (its acceptance gate) | [#2103](https://github.com/USAREUR-AF/goatcore/pull/2103) |
| The NetBird client 0.76.3 can be installed from its release `.deb` | `netbird-client-pin` declares 0.76.3's digests for amd64 and arm64, so a host whose apt repository lacks 0.76.3 no longer refuses in the host baseline. `python3 ops/ci/check-netbird-client-digests.py --values <group_vars dir>` checks a deployment's own pins | [#2113](https://github.com/USAREUR-AF/goatcore/pull/2113) |
| A joining site's key service runs in standby | `ops/goatbuilder/image-features.yaml` lists the first grant-keyd image with the `standby` option, and the goatnet-wide `grant_keyd_image` pin moved to it | [#2118](https://github.com/USAREUR-AF/goatcore/pull/2118) |
| A join with Kratos and Hydra under Spock passes phase 13 (converge the node's class) | The four Kratos re-assert tables (`goat_owner_txn`, `goat_owner_reassert_due`, `goat_owner_reassert_tries`, `goat_owner_reship_short`) belong to `postgres`, so `ory-narrow-repset`'s ownership check passes. The role moves the tables at an existing site and reports changed only when it moved some | [#2126](https://github.com/USAREUR-AF/goatcore/pull/2126) |

## 6. Error codes and output

Every refusal now names its code on stderr, whatever the output format. Ten error codes are new in this release, and nine existing ones changed their text.

| Change | What you see | PR |
|---|---|---|
| A coded refusal under `-o json` or `-o yaml` names its code on stderr | stderr carries `goatbuilder: <message>` and then `  (GB-NNN — goatbuilder explain GB-NNN)`, as in table mode. The JSON or YAML document on stdout is unchanged | [#2071](https://github.com/USAREUR-AF/goatcore/pull/2071) |

New codes. `goatbuilder explain <code>` prints each one offline.

| Code (what it means) | PR |
|---|---|
| GB-318 (a stage of our CA's rotation cannot run yet) | [#2086](https://github.com/USAREUR-AF/goatcore/pull/2086) |
| GB-498 (a Postgres server is older than 16.4) | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| GB-499 (the re-seed will not read a table that changed under it, or that has a column type defined outside `pg_catalog`) | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| GB-511 (a store database carries a role setting) | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| GB-544 (a drift-watch entry needs a peer user that may read it) | [#2060](https://github.com/USAREUR-AF/goatcore/pull/2060) |
| GB-548 (an offline stand-up's site bundle lacks something the run needs) | [#2070](https://github.com/USAREUR-AF/goatcore/pull/2070) |
| GB-549 (a running two-driver edge would be handed other certificates) | [#2107](https://github.com/USAREUR-AF/goatcore/pull/2107) |
| GB-550 (the edge play's grant is not the one the controller checked against our core) | [#2082](https://github.com/USAREUR-AF/goatcore/pull/2082) |
| GB-551 (an enrollment tool is not on `PATH` and cannot be built here) | [#2069](https://github.com/USAREUR-AF/goatcore/pull/2069) |
| GB-553 (the peering agreement selected a transport this checkout has no play for) | [#2075](https://github.com/USAREUR-AF/goatcore/pull/2075) |

Changed text: GB-194 (the edge cannot be admitted), GB-195 (the dry run refused the admission), GB-196 (the core does not hold what was approved) and GB-236 (a role value does not resolve) describe admission on a slot-pool core, and GB-221 (a resource the back-out cannot show is this peering's alone) and GB-225 (resources still present after the back-out) describe back-out on one ([#2083](https://github.com/USAREUR-AF/goatcore/pull/2083)). GB-267 (not built on two drivers) and GB-344 (a hand-off has nothing to carry) cover the edge-router step on two drivers ([#2107](https://github.com/USAREUR-AF/goatcore/pull/2107)). GB-282 (rotating our CA needs a decision) keeps its title and now describes a stage word that does not exist ([#2086](https://github.com/USAREUR-AF/goatcore/pull/2086)).

## 7. Data services at sites that replicate

These changes are to services and SQL that goatbuilder's roles install at goatnets with more than one writing site. A change in a service's source reaches a site when that site's image pin moves to a build that contains it; a change in a role's SQL reaches a site at the next run of that role.

| Change | What you see | PR |
|---|---|---|
| The portal takes the site name and the enrolment marker from the installer (portal registry schema version 13) | `goat-zenoh-portal-store` records this site's name in `goat_installer.site`, and every owner, range and hub check reads it from there. A start whose `GOAT_SITE` is not that name is refused (`ErrSiteNotInstalled`). The enrolment marker is set only by `goat_installer.enrolment_mark()`. `spock-mesh-peering`'s floor for `portal_registry` is 13 | [#2056](https://github.com/USAREUR-AF/goatcore/pull/2056) |
| A portal start beside the hub needs the version 13 site reader | Where the installer records the hub, a start is refused unless the installer's site reader from version 13 is installed. The refusal names the role to run: `goat-zenoh-portal-store`, with `goatnet_site` set | [#2098](https://github.com/USAREUR-AF/goatcore/pull/2098) |
| The id console lists values two sites each took while cut off | Its stores, opened with a site, gain a `value_collisions` view (onboarding store schema version 4, org registry version 3): two live proposals for one email, two live operator keys for one handle and environment, an ssh key, slug or alias taken at both sites. Version 4 drops the unique index on live operator keys; one live request per person and goatnet is kept under an advisory lock | [#2080](https://github.com/USAREUR-AF/goatcore/pull/2080) |
| A role that can only revoke a Kratos identity | `ops/postgres/spock/revocation-guard/kratos.sql` adds `goat_revoke_identity(uuid, actor)`. It records the revocation in the ledger (ADR 1193), and the revocation guard deactivates the identity and ends its sessions at each site. `goat_identity_revoker` may run only that function. It is created without a login | [#2108](https://github.com/USAREUR-AF/goatcore/pull/2108) |
| A Hydra consent revoke reaches every site | The new revocation-ledger kind `hydra.consent` ends every consent the subject holds at other sites, and each token issued under it. `ory-narrow-repset` makes the kind live once every peer's guard accepts it; `hydra-consent-remove.sql` takes it out before a rollback | [#2092](https://github.com/USAREUR-AF/goatcore/pull/2092) |
| An absent Spock subscriber's slot lasts days | The `pgbackrest` role installs `wal-retention-governor`, a one-minute systemd timer that sets `archive_timeout` to 15 minutes while any logical slot is more than 15 segments behind, and back to 1 minute when every slot is within 2. The `postgres-spock` image raises `max_slot_wal_keep_size` to 4 GB. Backups can lag up to 15 minutes while a peer is away | [#2012](https://github.com/USAREUR-AF/goatcore/pull/2012) |

## 8. Raspberry Pi images

The Pi builder scripts that `goatbuilder image rpi5` prints for the Pi to run no longer report a present initramfs component as missing. A Tang step for Ubuntu 26.04 is added as a script; `goatbuilder image` does not run it yet.

| Change | What you see | PR |
|---|---|---|
| Initramfs checks find a present component | `03b-headless-dropbear-unlock.sh` refused with `MISSING from /boot/firmware/initrd.img: NIC driver (macb)` although the driver was there, because `grep -q` ended the pipe early under `pipefail`. It and `04-enroll-yubikey.sh` now grep the whole listing with no pipe | [#2096](https://github.com/USAREUR-AF/goatcore/pull/2096) |
| A Tang step for Ubuntu 26.04 | `ops/rpi-base-image/dracut/04-bind-tang.sh` binds the encrypted root to a Tang server with the 24.04 step's code, for an image that builds its initramfs with dracut. `goatbuilder image` does not run it, and `01-flash.sh` does not copy it to the card | [#2079](https://github.com/USAREUR-AF/goatcore/pull/2079) |
| The 26.04 step writes the copy the Pi 5 boots | On a Pi 5, piboot-try keeps `current/` and `new/` under `/boot/firmware`. The step requires the unlock in `new/` and leaves `current/` as it is. Boot the new copy with `sudo piboot-try --reboot`: a plain reboot boots `current/` first and, on a first run, waits for a passphrase. Not measured on a real Pi | [#2105](https://github.com/USAREUR-AF/goatcore/pull/2105), [#2123](https://github.com/USAREUR-AF/goatcore/pull/2123) |

## 9. Tests, CI and documents

None of these change what an operator runs.

| Change | What you see | PR |
|---|---|---|
| Runner tests no longer interfere | In test builds, a run belongs to the thread that began it; production builds are unchanged | [#2089](https://github.com/USAREUR-AF/goatcore/pull/2089) |
| `component_source` tests name what they need | Without Python's `jsonschema`, they print `pip install pyyaml jsonschema` and stop, instead of failing on GB-383 (the signed intent does not verify) | [#2093](https://github.com/USAREUR-AF/goatcore/pull/2093) |
| The drill-log check reads `goatbuilder: OK` correctly | `ops/ci/check-drill-log-coded.py` no longer counts a `sha256sum -c` verdict on the binary as an uncoded refusal | [#2091](https://github.com/USAREUR-AF/goatcore/pull/2091) |
| Pull requests restore the cargo caches; `main` saves them | `goatbuilder-pr.yml` no longer saves the target cache, which ran past the job's time limit. `goatbuilder-cache.yml` saves it from `main` | [#2106](https://github.com/USAREUR-AF/goatcore/pull/2106) |
| Hosted merge rules for `main`, in evaluate mode | `.github/rulesets/` holds the CodeQL and code-quality rules to evaluate; an administrator turns enforcement on in GitHub settings | [#1690](https://github.com/USAREUR-AF/goatcore/pull/1690) |
| `doc-as-test.py` runs a tutorial's text blocks | `--fence text`, `--record DIR` and `--stop-at-first-failure`, and an unfilled placeholder such as `<node-name>` stops the run before any command | [#2097](https://github.com/USAREUR-AF/goatcore/pull/2097) |
| The key-rotation scenario checks the old leaf | `ops/federation-e2e/units/rotation.sh` shows the far edge still accepts the replaced leaf until its `notAfter`, as the design states, and records the exposure in `rot-leaves-exposure.txt` | [#2112](https://github.com/USAREUR-AF/goatcore/pull/2112) |
| The VM harness builds a joining site's obs stack | `ops/e2e/vm/founder.sh --joiner-site` writes `obs_colocated_site_zones` | [#2116](https://github.com/USAREUR-AF/goatcore/pull/2116) |
| The change journal's mirror syncs through a GitHub App | `pg-change-journal` takes code from goatcore through pull requests opened by the `goat-change-journal-mirror` App, so its required checks run and every commit is signed | [#2076](https://github.com/USAREUR-AF/goatcore/pull/2076) |
| Gate rows in `docs/design/goatbuilder-v1-gate.md` | Row C5 (every refusal the drills met is in the error catalog) is measured on the three cold-read drill logs ([#2102](https://github.com/USAREUR-AF/goatcore/pull/2102)). Row C1 (time to stand up a site or add a node): the timed runs are closed and the row records the times reached ([#2109](https://github.com/USAREUR-AF/goatcore/pull/2109)). Row C2 (tutorials 2 and 3 on real machines) is measured in part for tutorial 2 ([#2111](https://github.com/USAREUR-AF/goatcore/pull/2111)). Rows B3 (keys can be rotated) and B4 (data keeps arriving) state the pass criterion for loss during a key rotation: one gap of 5 to 60 seconds per rotating side ([#2101](https://github.com/USAREUR-AF/goatcore/pull/2101)). Row I6 (every write path to a replicated store has a verdict) records the installer-held site name as built ([#2099](https://github.com/USAREUR-AF/goatcore/pull/2099)) | |
| Every name goat derives from a site | `docs/design/site-node-naming.md` lists each name, where it is built, and the defects its copies cause | [#2055](https://github.com/USAREUR-AF/goatcore/pull/2055) |

## 10. Still in progress

These areas are moving now. Status words are the ones the repositories use.

| Area | State | Watch |
|---|---|---|
| `goatbuilder bundle --ubuntu <release>` writes the site's packages into a bundle | **Merged on `main` after the 0.12.0 tag**; not in 0.12.0. Binaries in a bundle are not built | [#2087](https://github.com/USAREUR-AF/goatcore/pull/2087) |
| The runs of our CA's rotation stages, and `distrust` | **Designed, not built.** `rotate <partner> ca <stage>` checks preconditions only | `docs/design/federation-key-rotation.md` |
| The rotating side of a signing-key change | **In review**: `rotate <partner> signing --new-seed` | [#2134](https://github.com/USAREUR-AF/goatcore/pull/2134) |
| The two-driver edge-router step on real hosts | **Built, not measured** | `docs/design/federation-two-drivers.md` |
| The goatlite renderer moves role-only goat images to a private registry | **Open** | [#2064](https://github.com/USAREUR-AF/goatcore/issues/2064) |
| `goatbuilder image` runs the 26.04 Tang step | **Not built**; the 26.04 step is built as a script and not measured on a real Pi | `docs/design/goatbuilder-build-targets.md` |
| Offboarding revokes an identity through `goat_revoke_identity` in place of the Kratos `PATCH /state` | **Designed, not built** | `docs/design/island-mode-write-inventory.md` |
| One derivation for every name goat builds from a site | **Open**: the ADR that replaces the copies is not written yet | `docs/design/site-node-naming.md` |

## About this entry

- **Window.** The goatcore commits after the tag `goatbuilder/v0.11.1` up to and including the tag `goatbuilder/v0.12.0`, all merged into `main` on 4 December 2026. Other repositories are not covered.
- **What "merged" means here.** A change is described as part of 0.12.0 only when its commit is an ancestor of the tag `goatbuilder/v0.12.0`.
- **goatbuilder's own changelog.** The `0.12.0` section of `crates/goatbuilder/CHANGELOG.md` also carries the change to `goatbuilder image` key lists, GB-515 (no SSH key list) ([#2049](https://github.com/USAREUR-AF/goatcore/pull/2049)). That change shipped in 0.11.1.
- **The weekly listing.** [`weekly/`](weekly/INDEX.md) lists every merged pull request by kind, one page per ISO week, generated with no person or model in the loop. Written entries explain; the weekly listing is the complete record.
