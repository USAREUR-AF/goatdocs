# Action pins are reachable

`check-action-pins-reachable.py` (the same check as goatcore's `ops/ci/`) refuses an
action pinned to a commit that is on no tag of that action and not in its default
branch's history: a branch-only commit, orphaned when upstream rebuilds the branch, or a
fork-only commit. Nothing is exempt. It settles each commit with `git ls-remote`, then a
blobless fetch of the default branch and the tags, and calls the compare API only when
git cannot reach the repository. `workflow-lint.yml`'s `pin-reachability` job runs it and
its tests.
