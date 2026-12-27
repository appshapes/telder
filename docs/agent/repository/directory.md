# The directory: what Anthropic's plugin directory asks of every push

Anthropic's plugin directory takes the plugin from `plugin/` on `master` and checks the new commits there, so a push is
also a submission of a new version (`.context/plans/directory-submission-2026-09-30.md` records what the portal found and
what was done about it). How a version gets to the directory's users, as the portal showed it on 2026-12-27 (work item
646):

- **A scheduled check picks up pushes about every 6 hours.** The version is then approved or refused by itself. No
  mail came to the owner for any version since October: the plugin's page in the portal says which, on its Versions tab.
- **An approved version waits there for Publish.** Auto-publish does not apply: after Publish is pressed, the version can
  go live or wait for a reviewer at Anthropic. 0.5.0, 0.6.1 and 0.7.0 were approved on 2026-10-22 and not served, because
  nobody pressed it.
- **So a release is followed up in the portal**, by the owner or by a session in a browser they signed in to, and not
  read from the catalog's copy on the machine, which cannot tell a refusal from a wait.
- **Verified.** The directory accepts a plugin that runs code on the user's machine (a command hook, a script, an
  `allowed-tools` entry beyond Read, Grep, Glob and LS) only from an organization that Anthropic has marked Verified. It
  says who the organization is and tests no plugin. AppShapes asked for it on 2026-12-27 (case CASE-F2FDA784 under Help
  and appeals), with the domain proven by a TXT record that has to stay in place. A person at Anthropic decides. Until
  it is granted, the directory refuses every new version of Telder, and the last published one stays served.

What the directory asks of a change:

- **`plugin/README.md` is the listing.** The directory shows it as the description, and its section "What leaves
  your machine, and where it goes" is the privacy statement the manifest's `privacyPolicyUrl` points at. When the
  script starts to read, write, send or run something new, that section changes in the same commit. Links in it
  are absolute, because the listing is shown outside the repository. It carries its own copy of the options
  table.
- **No dollar sign in `plugin/README.md`, and no mention of the icon file.** The directory's scan reads a shell
  variable beside a URL as a credential leaving the machine, and holds a bundled image that a README names.
  `make plugin-check` refuses both.
- **No skill pre-approves the plugin's script** (ADR 0003). The directory reads shell scripts only and refused an
  `allowed-tools` entry that names the Python script in every form that was tried. By the finding's words that holds for a
  Verified organization too, which nobody has tried.
  `make plugin-check` holds an allow-list with the one value that passed. Put a new value to the portal's validator on a
  throwaway branch first: Validate saves nothing, and takes about three runs in three minutes.
- **The icon** is `plugin/.claude-plugin/icon.png`, a square PNG rendered at 1024 px from `docs/assets/icon.svg`
  in a browser. The directory takes its copy once, the first time the submission is saved or submitted in the
  portal, so a new icon in the repository does not change the listing afterwards.
- **The name `telder` is permanent** once listed; `displayName` (`Telder`) is the label that can change.
- **Raise `version` with every release**, which `make release` does. An install from the directory moves to the
  version the directory serves, which can trail this repository while a new version is reviewed; `/telder:update`
  never routes anyone around that review.
- **The checks the portal runs**, and what each finding means, are in Anthropic's
  [plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist).
