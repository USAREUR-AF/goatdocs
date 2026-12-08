#!/usr/bin/env python3
"""Write the machine-role pages under docs/goat/goatbuilder/, one for each role of the
goatbuilder site plan that has no landing page of its own, and check them.

  python3 -I docs/goat/goatbuilder/roles.py           write docs/goat/goatbuilder/<slug>/index.html
  python3 -I docs/goat/goatbuilder/roles.py --check   fail when a page is not what this writes

Each page takes its styles, background and machine drawing from the goatbuilder page
(index.html beside this file), so a change there is a change here: run this script after it.
The facts are ROLES below, read from goatcore main: the type file
(ops/goatbuilder/targets/<type>.yaml), docs/design/goatbuilder-build-targets.md and
docs/design/goatbuilder-v1-gate.md. The status words are built, measured, designed and
not built, as those files use them. Standard library only.
"""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "design-system"))
import sitebar  # noqa: E402

GC = "https://github.com/USAREUR-AF/goatcore"
BLOB, TREE = GC + "/blob/main/", GC + "/tree/main/"
HEAD = "<!-- Written by docs/goat/goatbuilder/roles.py; edit that, then run it. -->\n"


def gc(path):
    return (TREE if path.endswith("/") else BLOB) + path


def play(name, repo=None):
    """A play of ops/ansible, linked; or one from another repository or the overlay, named."""
    if repo == "overlay":
        return ("play", name, None, "from the deployment's own overlay")
    if repo:
        return ("play", name, f"https://github.com/USAREUR-AF/{repo}", f"from {repo}")
    return ("play", name, gc("ops/ansible/" + name), None)


def step(name, note=None):
    return ("builtin", name, None, note)


def note(text):
    return ("note", text, None, None)


# One row per page. "k" is the machine's data-k in the goatbuilder page's site plan.
ROLES = [
    dict(
        k="core", slug="core", name="core", cls="core",
        title="core: the management plane of a goat site",
        tagline="The management plane of a site: mesh control, identity and the fabric router.",
        lede="A host site runs its core machines as a pair (ADR 1141); a single-host site and goatlite run one "
             "(ADR 1213). goatbuilder standup builds the core machines of "
             "the first site of a goatnet; goatbuilder join-node --class core builds the core machine of a site that joins it.",
        h_what="The management plane of a site runs here.",
        what=["A core machine holds the site's management plane: the mesh control, the identity services and the "
              "site's own fabric router.",
              "On a site that joins a goatnet, the core machine gets its own SPIRE server, under the site's own trust "
              "domain, and its own Zenoh router. The site's fabric does not depend on reaching the first site."],
        yaml="ops/goatbuilder/targets/core.yaml",
        head="""schema: goatbuilder-target/v1
type: core
families: [host-class, cloud]
group: "{site_us}_hosts"
preflight: "{group}\"""",
        h_build="Most of a core machine is goatbuilder's own steps.",
        build="Its steps hold logic, such as seeding from the first site and wiring replication both ways, so most are "
              "built-in steps of goatbuilder. The data router and the site services are plays like any other. On a "
              "site that joins, phase 13 runs, in order:",
        phases=[step("seed-and-replicate"), step("signal-federation"), step("site-leaves"), step("site-spire"),
                play("zenoh-deploy.yml"), step("front-door"), step("health-publishers"),
                play("decoy-deploy.yml"), play("deadman-watch-deploy.yml"), play("traefik-compression-metrics-deploy.yml"),
                play("budget-notify-deploy.yml"), play("names-collector-deploy.yml"), play("oci-substrate-deploy.yml"),
                play("host-net-publish-deploy.yml"), play("node-exporter-deploy.yml"),
                step("key-service"), step("mesh-dns"), step("single-host-obs"), step("read-only-dashboard")],
        after="The site services and host services each end at once where the site's group_vars leave their switch off. "
              "On the first site, the built-in step founder-bootstrap runs in place of these.",
        status=[("goatbuilder", "Built: standup; join-node --class core."),
                ("CI, on a virtual machine", "Measured: a first site, then a fresh Ubuntu 24.04 machine through join-node "
                 "phases 1 to 15 and doctor --target core."),
                ("Hardware", "Measured on bench hardware: standup phases 1 to 14 on a host-class board with an encrypted "
                 "root unlocked by its TPM.")],
        code=[("ops/goatbuilder/targets/core.yaml", gc("ops/goatbuilder/targets/core.yaml"), "the type file"),
              ("crates/goatbuilder/src/standup.rs", gc("crates/goatbuilder/src/standup.rs"), "standup, which builds the first site"),
              ("crates/goatbuilder/src/joinnode.rs", gc("crates/goatbuilder/src/joinnode.rs"), "join-node, which adds a machine"),
              ("ops/ansible/zenoh-deploy.yml", gc("ops/ansible/zenoh-deploy.yml"), "the site's own fabric router"),
              ("ADR 1141", gc("docs/adr/1141-four-node-host-site-baseline.md"), "the four-node host site"),
              ("ADR 1164", gc("docs/adr/1164-per-site-spire-trust-domains.md"), "a SPIRE trust domain for each site")],
    ),
    dict(
        k="obs", slug="obs", name="obs", cls="obs", machine="an obs machine",
        title="obs: observability and storage for a goat site",
        tagline="Observability and storage for a site, beside its core machines.",
        lede="An obs machine runs the site's Prometheus, Alertmanager and Grafana. goatbuilder standup builds it in legs "
             "beside the core; goatbuilder join-node --class obs adds one.",
        h_what="The site's metrics, alerts and dashboards live here.",
        what=["Its Prometheus scrapes exactly the targets the site lists in obs_scrape_targets: each core machine and "
              "exporter. join-node refuses to start until that list is set.",
              "On the first site of a goatnet, the obs machine also runs Forgejo and the primary of the pub/sub state "
              "of record. A goatnet has one primary, so an obs machine of a joining site does not start a second one.",
              "On the mesh it joins the site's INFRA group, as a core machine does."],
        yaml="ops/goatbuilder/targets/obs.yaml",
        head="""schema: goatbuilder-target/v1
type: obs
families: [host-class, cloud]
preflight: "{site_group} --obs {group}"
site:
  declared_by: has_obs_host
  standup: obs-legs
inputs:
  - var: obs_scrape_targets
    kind: list
mesh_groups: [INFRA]""",
        h_build="Three legs: baseline, utility and stack.",
        build="standup runs each leg as its own entry; join-node runs them in order:",
        phases=[step("utility-play-present", "first site only"),
                play("site-cache-client.yml"), play("tang-server.yml"), play("mgmt-host-luks.yml"),
                play("mgmt-host-baseline.yml"), play("mgmt-host-luks.yml"),
                play("utility-host-bootstrap.yml", "overlay"), play("obs-host-bootstrap.yml")],
        after="The disk is encrypted before the baseline installs Docker, and the LUKS play runs again after the "
              "baseline's reboot to reopen the volume. The utility leg runs on the first site only; on a joining site it "
              "is a declared skip that says why.",
        status=[("goatbuilder", "Built: standup's obs leg; join-node --class obs."),
                ("CI, on a virtual machine", "Measured: a fourth virtual machine joins a joining site as its obs machine "
                 "once that site's core has passed doctor --target core."),
                ("Hardware", "Measured on bench hardware: standup's obs leg on two machines, and join-node --class obs "
                 "on a third.")],
        code=[("ops/goatbuilder/targets/obs.yaml", gc("ops/goatbuilder/targets/obs.yaml"), "the type file"),
              ("ops/ansible/obs-host-bootstrap.yml", gc("ops/ansible/obs-host-bootstrap.yml"), "the stack leg"),
              ("ops/ansible/mgmt-host-luks.yml", gc("ops/ansible/mgmt-host-luks.yml"), "the encrypted disk"),
              ("ADR 1275", gc("docs/adr/1275-a-machine-join-node-adds-joins-the-netbird-group-its-type-declares.md"),
               "a machine joins the mesh group its type declares")],
    ),
    dict(
        k="phone", slug="phone", name="phone", cls="phone --via usb",
        title="phone: a phone as a core machine of a goat site",
        tagline="A phone as a full core machine of a site.",
        lede="goatbuilder join-node --class phone builds a phone into a core joiner. It reaches the phone over a USB "
             "cable until the phone is on the mesh.",
        h_what="A phone runs the same core role as a server.",
        what=["The phone type converges as core: it runs the core type's phases, in the core group, with the "
              "declarations of ops/ansible/group_vars/class_phone.yml.",
              "Two steps are goatbuilder's own: reaching the phone over USB (--via usb), and preparing the phone's "
              "Linux virtual machine in phase 2."],
        yaml="ops/goatbuilder/targets/phone.yaml",
        head="""schema: goatbuilder-target/v1
type: phone
families: [phone]
group: "{site_us}_hosts"
preflight: "{group} --class phone"
converges_as: core""",
        h_build="One line makes it a core machine.",
        build="converges_as: core runs the core type's phases, in the same group. Phase 13 runs:",
        phases=[note('the phases of the <a href="../core/">core</a> type, as on a site that joins')],
        after="",
        status=[("goatbuilder", "Built: join-node --class phone, as a type file that converges as core."),
                ("CI, on a virtual machine", "Measured: a Debian 13 virtual machine joins as the first core machine of a "
                 "joining site, through a stand-in for the phone's USB debug bridge.")],
        code=[("ops/goatbuilder/targets/phone.yaml", gc("ops/goatbuilder/targets/phone.yaml"), "the type file"),
              ("docs/design/phone-node.md", gc("docs/design/phone-node.md"), "the phone node design"),
              ("ops/ansible/group_vars/class_phone.yml", gc("ops/ansible/group_vars/class_phone.yml"), "the phone's declarations"),
              ("crates/goatbuilder/src/joinnode.rs", gc("crates/goatbuilder/src/joinnode.rs"), "join-node")],
    ),
    dict(
        k="breakglass", slug="breakglass", name="break-glass", cls="breakglass",
        title="break-glass: the way in when a goat site's mesh is down",
        tagline="The way in to a site's goat machines when the mesh and the control plane are both down.",
        lede="A break-glass machine is a small computer or a host-class board with an out-of-band second network "
             "interface. standup builds it in phase 14; goatbuilder join-node --class breakglass adds one.",
        h_what="A second path in, for when the first one is gone.",
        what=["On the mesh it is in the BREAKGLASS group, not INFRA (ADR 1114). INFRA reaches it on any port. It "
              "starts connections only to INFRA and NETWORK on tcp 22, and to INFRA on udp 5353 to resolve names.",
              "Its root disk must be encrypted. The type names hardware families, never a model. A host-class board "
              "delivers an encrypted root and has the two wired ports the role needs, so it can be one too."],
        yaml="ops/goatbuilder/targets/breakglass.yaml",
        head="""schema: goatbuilder-target/v1
type: breakglass
families: [small-computer, host-class]
encryption: root
inventory: "inventory/{site}-breakglass-nodes.ini"
site:
  declared_by: has_breakglass_node
  absent_reason: breakglass_absent_reason
  standup: phase-14
mesh_groups: [BREAKGLASS]""",
        h_build="One play, from a reachable Ubuntu host.",
        build="Phase 13 runs:",
        phases=[play("breakglass-nodes.yml")],
        after="A site that has none says why in breakglass_absent_reason.",
        status=[("goatbuilder", "Built: standup phase 14; join-node --class breakglass."),
                ("CI, on a virtual machine", "Measured on the small-computer family, with an out-of-band second interface."),
                ("Hardware", "Measured: the encrypted root, unlocked by its TPM, on bench hardware; the build, enrolment "
                 "and out-of-band interface on a cloud host.")],
        code=[("ops/goatbuilder/targets/breakglass.yaml", gc("ops/goatbuilder/targets/breakglass.yaml"), "the type file"),
              ("ops/ansible/breakglass-nodes.yml", gc("ops/ansible/breakglass-nodes.yml"), "the play"),
              ("ADR 1114", gc("docs/adr/1114-breakglass-node-class-and-two-path-reach.md"), "the break-glass class and its two paths")],
    ),
    dict(
        k="network-jump", slug="network-jump", name="jump box", cls="network-jump",
        title="network-gear jump box: the way in to a goat site's network equipment",
        tagline="The way in to switches, routers and out-of-band management. Network gear only.",
        lede="A network-gear jump box reaches a site's network equipment, and nothing reaches it over the mesh. "
             "goatbuilder join-node --class network-jump builds it at the LAN address the site declares for it.",
        h_what="It reaches the network gear. Nothing reaches it.",
        what=["It joins the NETWORK-JUMP group alone. goatbuilder refuses a site whose rule intents let any peer reach "
              "that group, and finishes the machine at its declared address, never at its mesh address.",
              "It runs a SPIRE agent of the site's own trust domain, and herd-connector, the connector to the network "
              "gear. herd-connector has no public image: the site supplies one, pinned by its digest."],
        yaml="ops/goatbuilder/targets/network-jump.yaml",
        head="""schema: goatbuilder-target/v1
type: network-jump
families: [small-computer, host-class]
inventory: "inventory/{site}-network-jump.ini"
reach: declared
mesh_groups: [NETWORK-JUMP]
site:
  declared_by: has_network_jump_node
  absent_reason: network_jump_absent_reason
  standup: phase-14
inputs:
  - var: herd_connector_image
    refuse: [PENDING]
  - var: spire_server_image
  - var: spire_agent_image
carries: [spire, spire-agent, herd-connector]""",
        h_build="A SPIRE agent, then the connector.",
        build="Phase 13 runs:",
        phases=[step("site-spire-agent"), play("herd-connector-deploy.yml", "goatstuff")],
        after="Its group carries the pins of SPIRE and herd-connector and of no other component.",
        status=[("goatbuilder", "Built: join-node --class network-jump."),
                ("CI, on a virtual machine", "Measured, with a stand-in image for herd-connector."),
                ("Hardware", "Measured on bench hardware, with a host-class board as the jump box.")],
        code=[("ops/goatbuilder/targets/network-jump.yaml", gc("ops/goatbuilder/targets/network-jump.yaml"), "the type file"),
              ("goatstuff", "https://github.com/USAREUR-AF/goatstuff", "where herd-connector and its play live"),
              ("ADR 1131", gc("docs/adr/1131-network-jump-class-and-herd-gear-scope.md"), "the jump box and what it may reach"),
              ("ADR 1280", gc("docs/adr/1280-a-network-jump-machine-joins-network-jump-alone-and-nothing-reaches-it.md"),
               "it joins NETWORK-JUMP alone, and nothing reaches it")],
    ),
    dict(
        k="federation", slug="federation-boundary", name="federation boundary", cls="federation-boundary",
        title="federation boundary: the edge router that peers with another goatnet",
        tagline="The edge router that peers with another goatnet.",
        lede="goatbuilder join-node --class federation-boundary builds the machine. goatbuilder federate then sets up "
             "each peering on it, from an agreement both sides approve.",
        h_what="The machine is built once. Each peering is agreed.",
        what=["The site's membership declaration places the machine in the PEERING-EDGE group; no setup key carries "
              "that group. join-node enrols it with no group and waits until the declaration has placed it.",
              "Phase 13 installs nothing and says so. Until goatbuilder federate has run, the machine peers with nobody."],
        yaml="ops/goatbuilder/targets/federation-boundary.yaml",
        head="""schema: goatbuilder-target/v1
type: federation-boundary
families: [small-computer, host-class]
mesh_groups: [PEERING-EDGE]""",
        h_build="Phase 13 is a declared skip.",
        build="Phase 13 runs:",
        phases=[note("a declared skip: goatbuilder federate configures this machine, one peering at a time")],
        after="",
        status=[("goatbuilder", "Built in part: the type file; join-node builds the machine, and federate makes each "
                 "peering on it."),
                ("CI, on a virtual machine", "Measured: a virtual machine to doctor --target, and a peering's acceptance "
                 "over two such machines."),
                ("Hardware", "Measured on two cloud machines that stand as a site's federation boundary.")],
        code=[("ops/goatbuilder/targets/federation-boundary.yaml", gc("ops/goatbuilder/targets/federation-boundary.yaml"), "the type file"),
              ("crates/goatbuilder/src/federate/", gc("crates/goatbuilder/src/federate/"), "goatbuilder federate"),
              ("docs/design/federation-acceptance.md", gc("docs/design/federation-acceptance.md"), "how a peering is accepted"),
              ("ADR 1219", gc("docs/adr/1219-peering-edge-on-the-mesh-reaches-only-the-core-router.md"),
               "the peering edge reaches only the core router"),
              ("ADR 1225", gc("docs/adr/1225-federation-belongs-to-goatbuilder-one-command-one-decision.md"),
               "federation belongs to goatbuilder")],
    ),
    dict(
        k="simple", slug="simple-boundary", name="simple boundary", cls="simple-boundary",
        title="simple boundary: chosen data out, one way, to a receiver that does not run goat",
        tagline="Sends chosen data out, one way, to a receiver that does not run goat.",
        lede="A simple boundary is one machine that sends selected feeds to one partner receiver, as plain messages in "
             "the receiver's format. goatbuilder join-node --class simple-boundary builds the sender and its boundary "
             "monitor from the group's declaration.",
        h_what="One machine, one receiver, one direction.",
        what=["The declaration is simple_bn in the group's variables: the node, the crossing, the receiver, the "
              "encryption, the feeds and the profiles. The receiver's address and every other secret value come from "
              "environment variables the declaration names.",
              "doctor --target simple-boundary --live reads each machine: the sender and the monitor running, the "
              "monitor on the mesh address only, and the declared encryption stage's tunnel up."],
        yaml="ops/goatbuilder/targets/simple-boundary.yaml",
        head="""schema: goatbuilder-target/v1
type: simple-boundary
families: [small-computer, host-class]
mesh_groups: [SIMPLE-BOUNDARY]
inputs:
  - var: simple_bn
    kind: mapping
checks: [simple-boundary]""",
        h_build="The sender and the monitor, from one declaration.",
        build="join-node refuses to start without simple_bn. Phase 13 runs:",
        phases=[play("simple-bn.yml")],
        after="",
        status=[("goatbuilder", "Built in part: the type file; join-node builds the machine and runs simple-bn.yml on it; "
                 "doctor --target simple-boundary --live reads each machine."),
                ("CI, on a virtual machine", "Measured at encryption stages 0, 1 and 2 with notional input.")],
        code=[("ops/goatbuilder/targets/simple-boundary.yaml", gc("ops/goatbuilder/targets/simple-boundary.yaml"), "the type file"),
              ("ops/ansible/simple-bn.yml", gc("ops/ansible/simple-bn.yml"), "the sender and the boundary monitor"),
              ("docs/design/simple-boundary-node.md", gc("docs/design/simple-boundary-node.md"), "the simple boundary design"),
              ("ADR 1253", gc("docs/adr/1253-simple-boundary-node-pseudo-boundary-node-and-one-boundary-monitor.md"),
               "the simple boundary and its monitor")],
    ),
    dict(
        k="octo-pod", slug="octo-pod", name="octo-pod", cls="octo-pod", machine="an octo-pod machine",
        title="octo-pod: the edge gateway goatbuilder builds",
        tagline="Edge gateway: takes in feeds, records and audits them, and releases chosen feeds to the fabric.",
        lede="octo-pod connects equipment that cannot join a goat fabric. goatbuilder join-node --class octo-pod "
             "installs the pinned, signed octo-pod release and runs octo-pod's own bootstrap, init, apply and verify.",
        h_what="octo-pod keeps its own installer. goatbuilder calls it.",
        what=["octo-pod has its own repository and installer. The type file names the release component; phase 13 "
              "installs it where the pins have a pin for the pod's group, and is a declared skip that says why where "
              "they have none.",
              "A pod keeps its recordings, so its root disk must be encrypted. doctor --target octo-pod --live reads "
              "whether each pod installs security updates by itself."],
        yaml="ops/goatbuilder/targets/octo-pod.yaml",
        head="""schema: goatbuilder-target/v1
type: octo-pod
families: [small-computer, host-class]
encryption: root
checks: [automatic-updates]""",
        h_build="The pod at its pinned release.",
        build="Phase 13 runs:",
        phases=[("play", "octo-pod-deploy.yml", gc("ops/ansible/octo-pod-deploy.yml"),
                 "the release component octo-pod: the package, then octo-pod's own bootstrap, init, apply and verify")],
        after="",
        status=[("goatbuilder", "Built in part: the type file; phase 13 installs the release component octo-pod with "
                 "octo-pod-deploy.yml where the pins have one."),
                ("CI, on a virtual machine", "Measured on amd64.")],
        code=[("ops/goatbuilder/targets/octo-pod.yaml", gc("ops/goatbuilder/targets/octo-pod.yaml"), "the type file"),
              ("ops/ansible/octo-pod-deploy.yml", gc("ops/ansible/octo-pod-deploy.yml"), "the play that calls octo-pod's installer"),
              ("octo-pod", "https://github.com/USAREUR-AF/octo-pod", "the pod's own repository")],
    ),
    dict(
        k="own", slug="your-own-role", name="your own role", cls="<your type>", machine="a machine of your own role",
        title="Your own role: a private machine role built by goatbuilder",
        tagline="A role or service that stays private, built by the same goatbuilder.",
        lede="Put the type file in your overlay and the plays in your own repository. goatbuilder fetches them with your "
             "access, holds them to a full commit or a signed tag, and checks them like a public role.",
        h_what="A private role needs no public change.",
        what=["The type file goes in ops/goatbuilder/overlay/targets/, and a hardware family in "
              "ops/goatbuilder/overlay/families/. A name goatbuilder or the tree already has is refused, so a public "
              "role's meaning cannot change in one goatnet.",
              "goatbuilder's code, documents, tests and releases name none of it. Its run records and acceptance results are "
              "written where the goatnet's own are written."],
        yaml="ops/e2e/vm/types/example-overlay.sh",
        head="""schema: goatbuilder-target/v1
type: example-overlay
families: [host-class]
source:
  repository: file://$OVERLAY_SOURCE
  commit: "$OVERLAY_COMMIT"
phases:
  - label: the example overlay role
    plays:
      - {play: deploy/example-overlay.yml, args: "-e target={group}", from: source}""",
        h_build="Your plays, at a commit you pin.",
        build="Before its first phase, join-node or standup fetches the source repository at the pinned commit, or at a "
              "tag signed by the declared SSH key, with your own access. Phase 13 runs:",
        phases=[note("each play the type marks <code>from: source</code>, from the copy held to that commit")],
        after="A copy changed after it was fetched is refused before its play.",
        status=[("Types and families in an overlay", "Built."),
                ("Plays from another repository", "Built; measured in a virtual machine at a full commit and at a signed tag.")],
        code=[("ops/goatbuilder/targets/README.md", gc("ops/goatbuilder/targets/README.md"), "the type file's fields, overlay included"),
              ("crates/goatbuilder/src/source.rs", gc("crates/goatbuilder/src/source.rs"), "fetching and holding a source"),
              ("crates/goatbuilder/tests/overlay_adds_only.rs", gc("crates/goatbuilder/tests/overlay_adds_only.rs"),
               "an overlay only adds"),
              ("ops/e2e/vm/types/example-overlay.sh", gc("ops/e2e/vm/types/example-overlay.sh"), "the virtual machine run")],
    ),
]

KICK = ('<svg viewBox="0 0 62 12" aria-hidden="true"><line x1="6" y1="6" x2="56" y2="6"/><circle cx="6" cy="6" r="4"/>'
        '<circle cx="31" cy="6" r="4"/><circle cx="56" cy="6" r="4"/></svg>')
STAR = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 '
        '3.1 1.2-6.4-4.7-4.4 6.4-.8z"/></svg>')
EXTRA = """
/* role pages */
.rolegrid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px 48px;align-items:start}
.solo{max-width:300px;margin:0 auto 6px}.solo .mach{cursor:default}.solo .mach .ring{stroke:none}
.phases{margin:18px 0 0;padding-left:1.6em;display:grid;gap:6px;max-width:46em}
.phases li{padding-left:4px}.phases li span{color:var(--quiet);font-size:15.5px}
.codes{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:10px;max-width:52em}
.codes li span{color:var(--quiet)}.codes code,.phases code,.intro code{overflow-wrap:anywhere}
.facts th{white-space:nowrap}
@media(max-width:960px){.rolegrid{grid-template-columns:minmax(0,1fr)}}
"""
COPY_JS = """<script>
document.addEventListener('click', function (e) {
  var b = e.target.closest('[data-copy]'); if (!b) return;
  var el = document.getElementById(b.getAttribute('data-copy')); if (!el) return;
  var text = el.textContent, done = function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1600); };
  var select = function () { var r = document.createRange(); r.selectNodeContents(el); var s = getSelection(); s.removeAllRanges(); s.addRange(r); };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, select); else select();
});
</script>"""


def esc(s):
    return html.escape(s, quote=True)


def code_words(s):
    """Plain text with goatbuilder commands, flags and file names in <code>."""
    s = esc(s)
    s = re.sub(r"(goatbuilder (?:standup|join-node|federate)(?: --class [a-z-]+)?|doctor --target(?: [a-z-]+)?(?: --live)?"
               r"|join-node(?: --class [a-z-]+)?|--via usb|(?:ops|crates|docs)/[\w./-]*[\w/]|[a-z_]+_[a-z_]+|[\w./-]+\.(?:yml|yaml|rs|md|sh))", r"<code>\1</code>", s)
    return s


def wrap_cmd(cmd):
    out = []
    for w in cmd.split(" "):
        out.append(f'<span class="w">{esc(w)}</span>' if re.search(r"[-/<]", w) else esc(w))
    return '<span class="ln">' + " ".join(out) + "</span>"


def gb_parts():
    """From the goatbuilder page: its style block, icon, background contours and site-plan machines."""
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
        gb = f.read()
    css = re.search(r"<style>\n(.*?)</style>", gb, re.S).group(1)
    icon = re.search(r'<link rel="icon" href="([^"]+)">', gb).group(1)
    contours = re.search(r'<svg class="contours".*?</svg>', gb, re.S).group(0)
    return gb, css, icon, contours


def machine(gb, k):
    """The machine's <g> from the site plan, and the bounding box of its drawing."""
    start = gb.index(f'<g class="mach built" data-k="{k}" id="m-{k}">')
    depth = 0
    for t in re.finditer(r"<g\b|</g>", gb[start:]):
        depth += 1 if t.group(0) == "<g" else -1
        if depth == 0:
            end = start + t.end()
            break
    g = gb[start:end].replace(f' id="m-{k}"', "")
    xs, ys = [], []
    for pts in re.findall(r'points="([^"]+)"', g):
        for p in pts.split():
            x, y = p.split(",")
            xs.append(float(x)); ys.append(float(y))
    for x, y in re.findall(r'<text[^>]* x="([\d.]+)" y="([\d.]+)"', g):
        xs += [float(x) - 60, float(x) + 60]; ys.append(float(y) + 6)
    x0, y0, x1, y1 = min(xs) - 8, min(ys) - 8, max(xs) + 8, max(ys) + 8
    return g, f"{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}"


def phase_li(p):
    kind, name, url, extra = p
    if kind == "note":
        return f"<li>{name}</li>"
    label = f'<a href="{esc(url)}"><code>{esc(name)}</code></a>' if url and kind == "play" else f"<code>{esc(name)}</code>"
    what = "goatbuilder's own step" if kind == "builtin" else "a play"
    tail = f", {esc(extra)}" if extra else ""
    return f"<li>{label} <span>{what}{tail}</span></li>"


def page(r, gb, css, icon, contours):
    g, vb = machine(gb, r["k"])
    slug = r["slug"]
    cmd = f"goatbuilder join-node zagros --site <site> --node <name> --class {r['cls']} --dry-run"
    yaml_url = gc(r["yaml"])
    head_note = ("The overlay type file that the virtual machine run writes, in "
                 f'<a href="{esc(yaml_url)}"><code>{esc(r["yaml"])}</code></a> on goatcore main.' if slug == "your-own-role"
                 else f'<a href="{esc(yaml_url)}"><code>{esc(r["yaml"])}</code></a> on goatcore main, without its comments; '
                      "its phases are listed below.")
    head_note += ' <span class="scrollhint">The file scrolls sideways.</span>'
    status_rows = "".join(f'<tr><th scope="row">{esc(a)}</th><td>{code_words(b)}</td></tr>' for a, b in r["status"])
    codes = "".join(f'<li><a href="{esc(u)}"><code>{esc(t)}</code></a> <span>{esc(d)}</span></li>' if "/" in t or "." in t
                    else f'<li><a href="{esc(u)}">{esc(t)}</a> <span>{esc(d)}</span></li>' for t, u, d in r["code"])
    what = "".join(f'<p class="intro">{code_words(p)}</p>' for p in r["what"])
    after = f'<p class="intro">{code_words(r["after"])}</p>' if r["after"] else ""
    desc = f'{r["tagline"]} What goatbuilder builds for the {r["name"]} role, its status, and its code in goatcore.'
    body = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(r["title"])}</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="{icon}">
<style>
{css}{EXTRA}</style>
<!-- sitebar:head --><!-- /sitebar:head -->
</head>
<body>
<a class="skip" href="#content">Skip to the content</a>
<!-- sitebar:top --><!-- /sitebar:top -->
<main id="content">
<div class="hero" id="top">{contours}
<div class="wrap gbh"><div class="rolegrid">
<div>
<p class="promptline" aria-hidden="true"><span class="pr">$</span> goatbuilder join-node --class {esc(r["cls"])}<span class="cursor"></span></p>
<h1 class="wordmark">{esc(r["name"])}</h1>
<p class="tagline">{esc(r["tagline"])}</p>
<p class="lede">{code_words(r["lede"])}</p>
<p class="actions"><a class="btn primary star" href="{GC}">{STAR}Star on GitHub</a><a class="btn" href="{esc(yaml_url)}">{"The example" if slug == "your-own-role" else "The type file"}</a><a class="btn" href="../#roles">Every role</a></p>
<div class="cmd"><pre id="c1" data-box="command">{wrap_cmd(cmd)}</pre><button class="copy" type="button" data-copy="c1">Copy</button></div>
<p class="caption">From a goatcore checkout: the plan join-node would run for {esc(r.get("machine", "a " + r["name"] + " machine"))} of the example goatnet zagros, without changing anything.</p>
</div>
<div>
<figure class="solo"><svg class="scene" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="The {esc(r["name"])} machine as the goatbuilder site plan draws it: solid, built by goatbuilder today.">{g}</svg></figure>
<div class="term"><pre data-box="output">{esc(r["head"])}</pre></div>
<p class="caption">{head_note}</p>
</div>
</div></div></div>
<div class="wrap">
<section id="what"><p class="kicker">{KICK}What it is</p><h2>{esc(r["h_what"])}</h2>
{what}
</section>
<section id="build"><p class="kicker">{KICK}What goatbuilder builds</p><h2>{esc(r["h_build"])}</h2>
<p class="intro">The hardware families it accepts: {esc(", ".join(re.search(r"families: \[(.*?)\]", r["head"]).group(1).split(", ")))}. {code_words(r["build"])}</p>
<ol class="phases">{"".join(phase_li(p) for p in r["phases"])}</ol>
{after}
</section>
<section id="status"><p class="kicker">{KICK}Status</p><h2>What is built and what is measured.</h2>
<div class="table"><table class="facts"><thead><tr><th>What</th><th>Status on goatcore main</th></tr></thead><tbody>{status_rows}</tbody></table></div>
<p class="caption">From <a href="{gc("docs/design/goatbuilder-build-targets.md")}">the build targets design</a> and <a href="{gc("docs/design/goatbuilder-v1-gate.md")}">the goatbuilder 1.0 gate</a>.</p>
</section>
<section id="code"><p class="kicker">{KICK}The code</p><h2>Read it on goatcore main.</h2>
<ul class="codes">{codes}</ul>
</section>
</div></main>
<!-- sitebar:pager --><!-- /sitebar:pager -->
<footer>
  <div class="wrap">
    <div>
      <h2>License</h2>
      <p>goat was written by U.S. Federal government employees. In the U.S. it is not subject to copyright and is in the public domain; in countries where copyright is recognized, it is released under the Apache License 2.0.</p>
    </div>
    <div>
      <h2>Where it lives</h2><ul><li><a href="{esc(yaml_url)}">The type file</a></li><li><a href="{TREE}crates/goatbuilder">goatcore: crates/goatbuilder</a></li><li><a href="{gc("docs/design/goatbuilder-build-targets.md")}">The build targets design</a></li></ul>
    </div>
    <div>
      <h2>Elsewhere</h2>
      <ul>
        <li><a href="../">goatbuilder, and every machine role</a></li>
        <li><a href="../../">goat, the whole system</a></li>
        <li><a href="../../pages/">All goat pages</a></li>
      </ul>
    </div>
  </div>
</footer>
{COPY_JS}
</body>
</html>
"""
    return HEAD + sitebar.apply(body, f"goat/goatbuilder/{slug}/")


def main():
    check = "--check" in sys.argv[1:]
    gb, css, icon, contours = gb_parts()
    bad = 0
    for r in ROLES:
        if f'href="{r["slug"]}/"' not in gb:
            print(f"roles.py: the goatbuilder page's site plan does not link {r['slug']}/")
            bad += 1
        out = os.path.join(HERE, r["slug"], "index.html")
        want = page(r, gb, css, icon, contours)
        if check:
            if not os.path.exists(out) or open(out, encoding="utf-8").read() != want:
                print(f"docs/goat/goatbuilder/{r['slug']}/index.html is not current: run python3 -I docs/goat/goatbuilder/roles.py")
                bad += 1
        else:
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w", encoding="utf-8") as f:
                f.write(want)
    if bad:
        return 1
    print(f"roles: {len(ROLES)} role pages {'current' if check else 'written'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
