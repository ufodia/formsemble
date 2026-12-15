# Install the Ufodia personal skills and interaction reviewer

Use a reviewed copy of `tools/install_personal.py` from [Formsemble](https://github.com/ufodia/formsemble) on each computer. It needs Python 3.9 or later, HTTPS access to GitHub and its codeload service, and an ordinary user account. It uses the standard library and requires no token. For Formsemble alone, see the [local installer](../INSTALL.md).

By default the installer reads the public GitHub API. On systems with Git, add `--git` to each command to verify the same five branch tips with `git ls-remote`. This option works when the anonymous API quota is exhausted. Both methods require the exact reviewed commits. Neither changes the local checkout.

## Choose the revisions

Review each repository's `main` commit and save the five complete lowercase commit IDs in a UTF-8 file named `pins.json`. Replace each placeholder below. Keep this file for your next upgrade.

```json
{
  "formsemble": "<ufodia/formsemble SHA>",
  "intentweft": "<ufodia/intentweft SHA>",
  "venturemorph": "<ufodia/venturemorph SHA>",
  "demandweft": "<ufodia/demandweft SHA>",
  "decision-recheck": "<ufodia/decision-recheck SHA>"
}
```

The installer checks each pin against GitHub's current `refs/heads/main` before reading that commit's ZIP. It checks archive paths, size, identity and file types, then selects only `skills/<repository>/` and the Formsemble reviewer. GitHub transport and commit checks still require trusting the reviewed source. The installer never executes downloaded code.

## Preview and install

From the Formsemble root on macOS, run the preview and inspect the proposed paths. On Windows, substitute `py -3` for `python3`.

```sh
python3 tools/install_personal.py --refs pins.json
python3 tools/install_personal.py --refs pins.json --apply
python3 tools/install_personal.py --refs pins.json
```

The default preview writes nothing. Use `--refs -` to read the same JSON from standard input. The final check should report five skills and one reviewer with no pending changes. A nonzero exit indicates a failed check or install. If GitHub reports a stale pin, review the new commit before updating that pin.

The only discovery targets are the five `~/.agents/skills/<repository>/` folders and `~/.codex/agents/ufodia-interaction-reviewer.toml`. Existing project copies, Claude skills, other profiles and Codex settings stay untouched. A local tool such as the [Decision Recheck runner](https://github.com/ufodia/decision-recheck/blob/main/docs/usage.md) still needs its own setup.

## Upgrades and recovery

The first upgrade recognizes the exact versions recorded in the installer's `BASELINE`. For a later upgrade, pass `--previous pins.json --refs next-pins.json` to preview, then add `--apply`. Use your last reviewed pins for `--previous`. The installer compares complete directory contents with those historical archives and refuses unexpected additions, edits, missing files or links. Reconcile personal changes separately before retrying.

Avoid editing the targets during installation. Changed originals are retained under the printed `~/.ufodia-install-*/old-*` paths, outside discovery. If a write fails, the installer attempts to restore the originals. After an interruption, compare each affected target against its corresponding backup, preserve any later edits, restore missing originals and rerun the preview.

Check the [skills list](https://developers.openai.com/codex/skills) in a fresh local session and request the [custom reviewer](https://developers.openai.com/codex/subagents) by name. An identical name in a project can appear alongside the personal skill. [ChatGPT workspace installation](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) is a separate operation. This installer does not publish to a workspace or synchronize other devices.
