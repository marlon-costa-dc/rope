# Fork tracking

Open follow-ups for the `marlon-costa-dc/rope` fork. Update this file whenever an item changes.

## Working rule

- External PRs are followed until their cycle ends (merged or closed).
- Only remote branches are kept. A local worktree is removed as soon as its work is pushed, and recreated when the branch needs work again.
- Unique local work is first pushed to a `preserve/*` ref, judged, then adopted or retired.

## Fork state

- `dc-use` is the fork's default and integration branch. The upstream
  integration branch is `python-rope/rope:master`. The fork publishes no
  `main` or `master` head as of 2026-11-30.
- The current release is `1.16.0+dc.15`, prepared on 2026-12-28. It merges
  upstream master at `7a6689df` (python-rope 1.16.0 plus 117 commits after
  `3ca750b8`) into `dc-use` and collects the pending changelog fragments.
  `CHANGELOG.md` lists every change that a user can notice.
- The previous release is
  [1.15.2+dc.14](https://github.com/marlon-costa-dc/rope/releases/tag/1.15.2%2Bdc.14),
  prepared on 2026-12-24. It contains the pull requests merged into `dc-use`
  since the dc.13 tag, from #97 on, #100 and #110 included (#102 and #104
  landed through the merge of #103). Rename follows external declarations and
  modules and the names that another scope writes; restructuring gains wildcard
  constraints and enforces its deprecated `checks` again; search and rename
  skip the modules that cannot match; PEP 695 type parameters evaluate; and a
  closed project is released. `CHANGELOG.md` lists every change that a user can
  notice.
- [1.15.2+dc.13](https://github.com/marlon-costa-dc/rope/releases/tag/1.15.2%2Bdc.13)
  was published on 2026-12-11: it versions the benchmark
  harness in `bench/`, caches the annotation roots of quoted annotation
  references, and follows dc.12, which repaired the module resolution and test
  surface duplicated by the upstream-master merge. The dc11 candidate had
  reconciled the fork's open PRs with the producer and upstream master at
  `7821940d` (fork PR #88; Python 3.14 rename correction in #89).
- Upstream base: `58d04975` (upstream master), merged on 2026-12-31 after
  `dc.15` was prepared. That merge brings only python-rope/rope#1000 (explicit
  lazy imports are kept) and #1068 (lines split only at newlines).
- Previous base: `9d3c430d`, 17 commits after `7a6689df`, merged by fork PR
  #144 on 2026-12-29: python-rope/rope#930 (new names are checked for clashes),
  #1047 (documentation examples fixed) and the documentation of the
  `pyproject.toml` and `pytool.toml` configuration files.
- Base of `dc.15`: `7a6689df` (upstream master, python-rope 1.16.0 plus 117
  commits after `3ca750b8`), merged into the fork on 2026-12-28 (lane
  `wip/upstream-merge-20261228`). Earlier bases: `40f4a841` (python-rope
  1.16.0) on 2026-12-01 (lane `sync/upstream-1.16.0-20261201`), then
  `3ca750b8` on 2026-12-11 (merge commit `92917598` of the fork). The fork
  version is 1.16.0+dc.15.
- The 2026-12-28 upstream merge resolved conflicts in 19 files and was then
  merged `--no-ff` with the current `dc-use` tip (`fd2b8dd7`, which included
  the staging PRs #76, #77, #79 and #139). The fork's code kept precedence
  wherever both sides fixed the same behavior, and upstream's new behavior
  was adopted:
  - `rope/base/simplify.py`: the fork's `_blank_interpolated_literal_brackets`
    was retired; upstream's `_analysis_regions` now skips literal brackets in
    templates, and the fork's form-feed replacement is kept.
  - `rope/refactor/patchedast.py`: upstream's `_find_token` (NFKC names) and
    `_extend_joined_string_to` are combined with the fork's literal-aware
    `consume` and `_enclosing_literal`.
  - `rope/refactor/rename.py`: the fork's `_get_preserved_imports` and
    `_rename_import_name` remain; upstream's `is_expression` grouping was
    adopted. Upstream's `_export_ranges` is covered by the fork's
    `occurrences(exports=True)`.
  - `rope/refactor/inline.py`: the fork's `_rename_and_remove_assignment`
    remains and applies upstream's `group_expression`; upstream's keyword
    unpacking refusal and positional-only refusal are both kept.
  - `rope/refactor/importutils/module_imports.py`: the fork's binding-index
    `annotation_arguments` remains; upstream's `_visit_type_params` and
    `_TypeAlias` traversal were adopted.
  - `rope/refactor/extract.py`: upstream's `_get_before_class` and
    `PyDefinedObject` check were adopted; the fork's class-body extraction
    behavior remains.
  - `rope/base/oi/soa.py`: the fork's visitor factory and semantics remain; the
    deprecated `ast.Index` check was dropped as upstream did.
  - `rope/base/pyobjectsdef.py`: the fork's `_Nonlocal` remains (it binds only
    when an enclosing function binds the name) and upstream's `_TypeAlias`
    traversal is kept with the fork's line-number fix.
  - `rope/base/evaluate.py`: the fork's full `_Subscript` remains; upstream's
    starred-comprehension inference was adopted.
  - `pyproject.toml`: the fork's Python 3.13-only packaging remains and the
    duplicated `license` key introduced by the upstream move was removed.
- Benchmark on 2026-12-28 (stdlib corpus: 558 files; FLEXT corpus: 766 files
  from `flext-infra/src`), run with `python -W error bench/bench_rope.py` on
  both `dc-use` at `d9614f1e` and the merged tree: both exited 0 with zero
  scenario aborts; the FLEXT corpus reported the same 40 pre-existing name
  resolution errors on both sides. Host load (`load5` between 5 and 22) made
  the wall-clock medians vary by several times between runs (for example,
  stdlib `parse120` 0.32-1.60 s and `analyze40` 13.8-40.5 s, FLEXT total
  35.1-79.8 s), so the medians do not show a consistent regression or
  speedup; the raw JSON files are in the session logs.
- Validation against `flext-infra` with this version on 2026-12-28, using the
  same `flext-infra` tree and bypassing its installed rope through
  `PYTHONPATH` set to the local rope checkout: `make lints` exited 0 with
  lint, pyrefly and format all at 0 errors; `tests/unit/refactor`, the three
  rope-importing
  codemod test files and `tests/unit/workspace/test_native_reference_epoch.py`
  gave 581 passed and 5 failures, all five pytest-timeout (>20 s) under host
  load, and all five passed when rerun alone (30.17 s). The `flext-infra` pin
  is already `rope @ git+https://github.com/marlon-costa-dc/rope.git@dc-use`; its
  lockfile picks the new commit on its next `make upg`.
- Rename gate, run on 2026-12-25 with 1.15.2+dc.14:
  `python -W error bench/bench_rope.py --corpus stdlib` returned 0, and
  `rename_email` and `rename_all` reported zero errors. The corpus was the
  library folder of Python 3.13.18 on the release host: 5,365 files, 540 of the
  standard library and 4,825 of the packages installed in its `dist-packages`.

## Fork CI execution

<!-- Revision 2026-12-29.1 · Marlon Costa <marlon.costa@datacosmos.com.br> · Datacosmos -->

- GitHub Actions is disabled for this repository
  (`repos/marlon-costa-dc/rope/actions/permissions` returns
  `{"enabled":false}`). No GitHub workflow runs on pull requests or pushes
  and no GitHub status check is required for a merge. The workflow files
  stay in the repository as history, but they are not a gate.
- `ai-hub forge-governance --project marlon-costa-dc/rope --check` reports
  `repository ok` for `project_profile: third_party_fork`, with no rulesets,
  no required status checks and no changes to apply. The fork follows the
  ai-hub forge governance for third-party forks: Actions disabled and no
  blocking workflow checks.
- Validation before merging is local and recorded in the pull request:
  `make check`, `make docs`, `make build`, the complete `make test` suite,
  and `python -W error bench/bench_rope.py --corpus stdlib` / `--corpus flext`
  when behavior can affect performance. Black and isort run through the
  declared pre-commit hooks.
- The `native-contract`, `Cross-platform compatibility`, standalone Black,
  CodeQL, package publication and PR checklist workflow files remain
  unchanged as historical definitions.

## Upstream contributions

Merged: [#906](https://github.com/python-rope/rope/pull/906),
[#845](https://github.com/python-rope/rope/pull/845),
[#921](https://github.com/python-rope/rope/pull/921), and
[#922](https://github.com/python-rope/rope/pull/922).
[#882](https://github.com/python-rope/rope/pull/882),
[#920](https://github.com/python-rope/rope/pull/920), and
[#938](https://github.com/python-rope/rope/pull/938) were closed; any upstream
follow-up should be split by behavior for review.

The fork's staging PRs for the open upstream proposals were resolved on
2026-12-28:
[#75](https://github.com/marlon-costa-dc/rope/pull/75) (`#964`) was closed
(the behavior is in `dc-use` since `c5ca54cb`, merged via #40),
[#78](https://github.com/marlon-costa-dc/rope/pull/78) (`#911`) was closed
(merged as `aafe2e93`),
[#80](https://github.com/marlon-costa-dc/rope/pull/80) (`#909`) was closed
(merged as `8e083fcf`),
[#139](https://github.com/marlon-costa-dc/rope/pull/139) was merged (its branch
has the same tree as `dc-use`; the bench fix is `43ab06aa`, merged via #98),
and [#76](https://github.com/marlon-costa-dc/rope/pull/76) (`#963`),
[#77](https://github.com/marlon-costa-dc/rope/pull/77) (`#962`), and
[#79](https://github.com/marlon-costa-dc/rope/pull/79) (`#910`) were merged into
`dc-use` as `38d56da3`, `e7921faa` and `fd2b8dd7`. Their fork implementations
already existed in `dc-use` (`129ea774`, `b967e094`, `176f1d15`; `087cef48`,
`9160a114`; `de87c1f2`); the merge of the upstream sync into that tip dropped
the duplicated code they brought back (the second TYPE_CHECKING inference
path, the second super-attribute helper, and the shadowing `Project` module
lookup overrides) and kept their new tests adapted to the fork's stricter
unknown result.

Open with the maintainers:

- [ ] python-rope/rope#964 — Start autoimport cache workers without forking a threaded process
- [ ] python-rope/rope#963 — Take the TYPE_CHECKING branch when inferring names
- [ ] python-rope/rope#962 — Resolve inherited class attributes in C3 order
- [ ] python-rope/rope#960 — Preserve relative imports and aliases when moving globals (`fix/upstream-move-global-aliases`)
- [ ] python-rope/rope#919 — Type saveit so decorated members keep their return type (`pr/typed-saveit`)
- [ ] python-rope/rope#918 — Add match_filter and import_filter hooks to Restructure (`pr/restructure-hooks`)
- [ ] python-rope/rope#911 — Route filesystem queries through the fscommands owner (`pr/fscommands-routing`)
- [ ] python-rope/rope#910 — Honor namespace-package precedence when resolving imports (`pr/namespace-precedence`)
- [ ] python-rope/rope#909 — Compute scope regions from native AST positions (`pr/scope-regions`)
- [ ] python-rope/rope#908 — Guard type-hint providers and infer X | Y union annotations (`pr/type-hinting-guards`)
- [ ] python-rope/rope#907 — Walk positional-only, keyword-only and annotated parameters in patchedast (`pr/signature-tokens`)
- [ ] python-rope/rope#844 — Fix patchedast aborting on ''' inside a double-quoted f-string (`fix/joinedstr-triple-quote-in-body`)

Planned upstream PRs (behaviour-scoped, cut from `upstream/master`):

- [ ] Nested-class `MoveClass` with `destination_offset`, then class-method
  transfer (`MoveMethod.get_class_changes`).
- [ ] `Project(config_files=False)`, `BuiltinModule.get_scope`, and the
  scope-region, offset and token-index memos, each on its own.
- [ ] External class data, stacked on the source-binding index.

Fork-only, not proposed upstream: `rope/base/externaldata.py` performance (#61),
which depends on the fork-only external class data.

## Binding-index delivery in progress

<!-- Revision 2026-11-30.2 · Marlon Costa <marlon.costa@datacosmos.com.br> · Datacosmos -->

- The binding-index change integrated in `9b7bba95` defers unrelated bodies while retaining eager bodies
  containing assignment expressions. Modules that also use future annotations
  retain eager body discovery and annotation scope order. The public index and
  construction failures keep their contracts; no classification shortcut is added.
- Infra CI `46356201714`, job `141640755907`, preview
  `61cfced56e4125f14e1784e91946dc0dc51ee582`, observed the unchanged 2 s
  timeout with producer `5cc941b033d49ad710115dd4b2faa352c50b2b7d`.
  Its native cProfile caller graph crosses unrelated threads; its cumulative
  timings do not qualify attribution to TypedDict queries or binding indexes.
- The subsequent inclusive monotonic spans in Infra CI `46359981621`, job
  `141652727620`, head `6f8c93dbb38003e4f4707e218943a5fb8442f7bf`,
  preview `0b358840374a038961b8dd823a2445dc2adba090`, measure the original
  facade call: planning 0.945 s, first model-contract classification 0.746 s,
  first TypedDict comparison 0.136 s, and normalization 0.029 s
  (job lines 7233-7274). All 2,655 tests passed in 121.46 s with the old
  producer; no productive repair was present. These intervals locate the next
  investigation boundary but do not isolate index construction or prove this
  candidate's benefit. The installed consumer must supply that evidence.
- [Producer CI at 9b7bba95](https://github.com/marlon-costa-dc/rope/actions/runs/46361578798)
  passed 53 installed-wheel contracts. On 2026-11-30 the flext-infra integration
  catalog still selected `5cc941b033d49ad710115dd4b2faa352c50b2b7d`.
  Confirm the dc11 producer SHA in the installed consumer and repeat the
  facade operation and generation measurements before claiming a speedup.

## Package named lookup delivery

<!-- Revision 2026-12-06.1 · Marlon Costa <marlon.costa@datacosmos.com.br> · Datacosmos -->

- [Fork PR #94](https://github.com/marlon-costa-dc/rope/pull/94) preserves
  package submodule precedence and delegates other named lookups to the
  initializer's existing single-name API. It returns the original binding and
  leaves full enumeration and project-local invalidation unchanged.
- Test-only head `b3f274b8aca19fbd48d5fefc7bd2f3b5fff50b40` reproduced the
  unintended expansion in the [native Make job](https://github.com/marlon-costa-dc/rope/actions/runs/47665803364/job/146133355030)
  and the Linux, Windows and macOS jobs of the same run. The initializer's
  explicit alias resolved before the package query failed on the unrelated
  `pkg/broken.py`. The other new precedence and namespace cases passed.
- This is a partial-source analysis contract. A lookup that depends on the
  invalid star source and complete enumeration must still raise its native
  syntax error. No timing threshold or suppressed error is used as an oracle.
- Pydantic 2.14.4 exports `BaseModel` through `from .main import *`.
  This direct-binding change alone does not establish a fix for the timeout
  observed in [Infra PR #3047](https://github.com/flext-sh/flext-infra/pull/3047).
  Consumer propagation and qualification remain pending.

## Assignment context delivery

<!-- Revision 2026-12-06.1 · Marlon Costa <marlon.costa@datacosmos.com.br> · Datacosmos -->

- [Fork PR #95](https://github.com/marlon-costa-dc/rope/pull/95) removes the
  seven-line eager context copy from assignment registration. The inference
  owner already queries the module's source binding index before consulting
  that optional field. Explicit constructor contexts remain intact.
- The native [Infra failure](https://github.com/flext-sh/flext-infra/actions/runs/47663622416/job/146126530435)
  reaches this eager call while enumerating star-imported names. Its
  1.331 s measurement covers the entire first orphan phase, not this call.
  Source inspection identifies redundant work; it does not measure a speedup.
- Visitor-created assignments leave the optional context field at its default
  during name enumeration. Value inference resolves the native context when
  needed. Semantic index errors can appear at that demand point; syntax parsing
  and the complete public source-index API are unchanged.
- Existing public regressions retain TYPE_CHECKING provenance, rebinding,
  annotated aliases, ambiguous branches, foreign AST and source invalidation.
  No tests, limits, warnings or generated outputs are changed.
- The preceding #94 merge `54b951c24c1c8afd36e99cdbc95ce6cbc1a015a3`
  passed all four jobs in [post-merge run 47666742397](https://github.com/marlon-costa-dc/rope/actions/runs/47666742397),
  including 3,533 native suite tests and 53 installed-wheel contracts.
  This separate producer change and the installed Infra consumer still require
  their own qualification before the timeout can be closed.

## Consumer propagation

Update the Rope pin in FLEXT Infra's codegen configuration and propagate it
through the native generation and upgrade flow. Verify the installed producer
commit and run the consumer refactorings from the new environment. A lockfile
alone does not prove what a consumer imports.

The historical `datacosmos` branch remains published. Reconcile its consumer
pins before retiring it.

## Cross-root declaration rename delivery

- [Fork PR #100](https://github.com/marlon-costa-dc/rope/pull/100): a rename
  that starts at a declaration in a module outside the project (a sibling
  root on `python_path`) now renames every `from <module> import <name>` in
  the project. The external-import preservation of `a82cd38` applies only to
  renames that start at a local usage. Diagnosis path for the next time a
  multi-root rename leaves consumers unchanged: the finder returns the
  import occurrence and `same_pyname` is true, but
  `Rename._get_preserved_imports` keeps the original name.
- Consumer: FLEXT Infra
  `test_native_rename_plan_captures_three_roots_before_any_effect[class]`
  fails on `0.12.0-dev` with dc.13 until the pin moves to 1.15.2+dc.14, the
  first release with this change.

## PEP 695 type parameter delivery

- A type parameter declared as `class C[T, **P, *Ts]` now evaluates to one
  runtime type variable per declaration, like `T = TypeVar("T")`. Before, it
  was unknown, so `class C[T](Protocol[T])` raised `Protocol parameters must
  be type variables` in every project.
- A starred subscription is evaluated element by element. The parser wraps
  `C[*Ts]` in a tuple, and only a bare starred key was handled, so the
  classic `Protocol[*Ts]` failed too.
- Consumer: FLEXT Infra
  `test_protocol_marker_beside_concrete_parts_is_refused` with
  `parameterized=True` fails until the pin moves to 1.15.2+dc.14, the first
  release with this change (fork PR #110).
