# 01 — Cleaning the Repository

*Before adding results: take out what does not belong in a public record, without breaking the record.*

## What Was Done

The repository started as a home for an essay. Before results went in, three things came out: an old, shelved essay in `archive/`, every biographical or first-person aside in the committed files, and the personal email addresses attached to early commits. The history was rewritten so that none of it remains in any past version. Every commit kept its original date and order.

## Why This Comes First

A repository that holds experiments is a record, and a record should contain the methods, the results, the citations and nothing else. Personal asides do no harm to the science, but they do distract from it, and they make a record harder to cite.

Deleting a file from the current version is not enough. Git keeps every past version of every file. Anyone can open an old commit and read what was there. So the clean-up has to reach back through the history.

The history also matters for another reason. The pre-registration is only worth something because its commit date shows the plan came before the data. A clean-up that squashed everything into one new commit would have erased that date. So the rewrite changed the *contents* of each past commit and kept its *date*.

## What the Rewrite Did

For each of the seven original commits, oldest first, a script took that commit's files and:

- removed `archive/` entirely;
- in every Markdown file, dropped the paragraphs that told the author's own story and rewrote a handful of first-person sentences in the third person ("Reading marks my way of putting…" became "Reading marks a way of putting…");
- set the author and committer to a GitHub no-reply address;
- kept the original author date, committer date and message.

Then it checked every version of every file for first-person words and printed any that were left. None were. The rewritten history replaced the old one on GitHub with a force-push. That is safe only when nobody else has a copy to reconcile, which was the case here.

## Run It Yourself

The rewrite is a one-off and is not part of the experiment. The parts that apply to any repository:

**Keep your email out of commits.** Open **GitHub → Settings → Emails**. Turn on **Keep my email addresses private** and **Block command line pushes that expose my email**. GitHub then shows an address of the form `12345678+username@users.noreply.github.com`. Tell git to use it:

```
git config --global user.email "12345678+username@users.noreply.github.com"
```

**Protect the branch once the record matters.** Open **Settings → Rules → Rulesets → New ruleset → New branch ruleset**, target the default branch, and tick **Restrict deletions** and **Block force pushes**. After that, nobody, including you, can quietly rewrite the history that proves when the plan was written. Do this after any clean-up, not before.

## What It Means

The repository now holds only what the experiment needs, and the dates that matter are intact.

## What It Does Not Mean

A force-push does not reach copies that already exist. Anyone who cloned the repository before the rewrite still has the old history, and GitHub may keep unreferenced old commits reachable by their exact ID for a while. Rewriting is a clean-up, not a recall.

## Pitfalls

**Your email can enter public history without you typing it.** Merging a pull request or making a commit on the GitHub website records the email set in your GitHub account. The first commit here was made that way. Set the private-email option before the first commit.

**A rewrite changes every commit ID.** Links to old commits break. Rewrite before anyone links to anything.

*Keep the record clean. Keep its dates.*
