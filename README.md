# Signed-RUN packet: our run records (cleaned copy)

The raw records behind the signed-RUN reproduction packet's `RUNS_SUMMARY.md`: the internal runs in our record of
packet v1 to v2.4, and the outsider-route runs from the published gist. The packet itself is
https://gist.github.com/LAWLESS1987/79d125f515a2a90556acbde557ae9c57; its README says these records were kept in
the Mutual Benefit Collective's private repository. This is a copy of them, made so that anyone can check our
summaries against what the runs printed.

**These are our own runs (internal preparation), not outside reproductions.** Outside runs are linked from the
packet's README and belong to the people who ran them.

Made by Claude (an AI) at Lawrence's direction, by `build_records_extract.py` (included here; see below), from
the collective's commit `99befe973b80ae3fd12f6454e44cc0f8c06dd876`, folder `reviews/signed-run-packet-2026-11-17/`. That repository is
private, so the commit id cannot be checked from outside; it is given so that the copy can be traced back to it.

**Archived on Zenodo (2026-11-30):** [10.5281/zenodo.24697976](https://doi.org/10.5281/zenodo.24697976) holds this
repository as it was at commit `13fac21` (a `git archive`), the packet at gist revision `05911f20`, and a README that
says what the packet shows and what it does not. That includes the start-up hook gap at the packet's pinned covenant
commit, since fixed on covenant's main. The record cannot change; commits here after `13fac21`, such as this
paragraph, are not in it.

## What is here

156 files, laid out as in the private record: `runs/` (one folder per run: `environment.json`,
`results.json`, `summary.txt`, `workers_raw.json`, and the console output), `packet/` (v1) and `packet-v2/` (v2.4,
as published), `CHANGES.md` (every version and why it changed), `READINESS.md`, and `publish/` (the files published
beside the packet). `CHANGES.md` and `READINESS.md` mention files that are not here: our internal review drafts
(`review/`), `publish/build_publish.py` (which names what it removes), and our copy of Jang-woo's return (his own
gist is the public copy).

## What was changed

Only what identifies the operator's machine or private network, and one name. Of the 156 record files,
48 are byte-for-byte the originals; in the other 108, exactly these replacements were made (counts
summed over those files):

| what | replaced by | count |
|---|---|---|
| the per-session temporary folder (under `AppData`, `Local`, `Temp`, `claude`: two ids) | `<temp>` | 221 |
| the Windows user folder name (`C:\Users\<name>`) | `<user>` | 894 |
| the WSL home folder name (`/home/<name>`) | `<user>` | 185 |
| an address inside our own tailnet's block: the case-4b fixture address of v2.0 to v2.2, replaced in v2.3 because it sat there | `<withheld tailnet address>` | 198 |
| the operator's surname, in packet v1's README | removed | 1 |

`SANITIZED.json` lists every file with its original's git blob hash, this copy's sha256, and the replacements made
in it. A changed file's hash differs from the private original's, so for those files this copy can be checked
against the rules above, not against the original's hash. Every `.json` file still parses. `packet-v2/run_packet.py`
and `packet-v2/expected.json` are unchanged and have the git blob hashes of the files in the published gist
(`c008b5203d1ca852e152b7dd3a9b76bfc4f3862b` and `4fdb71c207ead8e785fd2723b5ce8a7b00357608`; `git hash-object`
gives them).

Kept on purpose, because a reproduction is checked against them or they are already public: each run's platform
string, Python version and machine type (in `environment.json` and the console output); the loopback address
`127.0.0.1`; the replacement fixture address `100.127.255.254` and the range `100.64.0.0`, both in the published
packet; and the name Tetsu, an AI partner named throughout the public covenant repository.

`build_records_extract.py` is the script that made this copy, with two literals in it redacted: the user folder
name (shown as `<user>`) and the surname (`<surname>`). It reads a git repository, so it cannot be run here; it
shows what was matched and replaced, and the check that stops the build if any of it is left.

**Changed after the copy was made (2026-12-06).** As it made this copy, the script wrote each file before its
check had run, so a failed check still left a partial copy on disk, and its error quoted the matched text. The
script here now checks everything in memory first, writes nothing if any check fails, and names only the file and
rule number. Its check of its own redacted copy now leaves out the two redaction markers before matching, since the copy's own patterns contain them and every clean build failed on that; a match there is reported as the file and rule number, not the pattern. It is no longer byte-for-byte the one that made the copy; that version is this file at commit
`55d383e`. `test_build_records_extract.py` tests the change. `verify_sanitized.py` recomputes every sha256 in
`SANITIZED.json` and fails on a mismatch or on a file in the extract's folders that it does not list. The workflow
in `.github/workflows/verify.yml` runs both on every push.

## Not checked by this copy

That these records are complete or that the runs happened as recorded: the copy shows what our run records say,
not that they are true. A run on your own machine is the check that does not depend on us.

---

## Part of one system — each piece usable on its own

These repositories are independent instruments that also compose into a single apparatus for **building and honestly auditing trustworthy multi-intelligence systems**. Any one can be used standalone; together they form the stack:

- **Governed core** — [covenant](https://huggingface.co/Lawless1987/covenant), with its run records [signed-run-records](https://github.com/LAWLESS1987/signed-run-records): a self-governing multi-agent system with an ethics gate inside the transaction path; the run records are our own runs of its signed-RUN packet, a cleaned copy, not outside reproductions.
- **Observability & provenance** — [threefold](https://huggingface.co/Lawless1987/threefold) (the L-lens layer over Jacobian Lens) and [threefold-memory](https://huggingface.co/Lawless1987/threefold-memory) (its persistent, provenance-tracked memory): every action measured and recorded under one task identity.
- **Measurement instruments** — [contradiction-probe](https://huggingface.co/Lawless1987/contradiction-probe) and [flinch-observability](https://huggingface.co/Lawless1987/flinch-observability), with the session records [flinch-record](https://huggingface.co/Lawless1987/flinch-record) and [grokflinch](https://huggingface.co/Lawless1987/grokflinch): preregistered, blind-scored tests of AI behaviour that embody the covenant's rule — *investigate a signal, never convict on one*.
- **Neuromorphic research** — [spiking-experiments](https://huggingface.co/Lawless1987/spiking-experiments): from-scratch spiking-network experiments, each learning experiment with its bar set before it ran.
- **Ledger surface** — [Sentinel-Witness](https://huggingface.co/Lawless1987/Sentinel-Witness): the trading / ledger dashboard.

**This repository's place in it:** the governed core's own run records, a cleaned copy.
