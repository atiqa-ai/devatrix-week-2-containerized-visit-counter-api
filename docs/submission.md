# Final review and submission

The brief requires a separate public GitHub repository and submission through Classwork at https://portal.devatrix.site. The brief states Sunday 11:59 PM PKT with Monday 11:59 PM PKT grace cutoff; confirm the specific assignment's date in the portal.

## Before committing

1. Review and understand the reference code. Apply your own implementation decisions and comply with the originality and attribution policy.
2. The final local suites passed (15 integration and 6 unit tests); keep the observed results and sanitized host evidence. Rerun if code or configuration changes.
3. Run `git status --short`, `git check-ignore .env`, `git ls-files .env`; inspect staged files for secrets, personal records, and unnecessary artifacts. Do not commit `.env`, virtual environments, raw private logs, or the ZIP itself.
4. Confirm README setup works in a fresh clone where practical.

## Publish

For the initialized local Week 2 repository, check the current branch and stage intended files:

```bash
git branch --show-current
git add .
git diff --cached --stat
git status --short
git commit -m "feat: package visit counter API with Redis and Compose"
```

If GitHub CLI is installed and authenticated, and the repository name is available:

```bash
gh auth status
gh repo create devatrix-week-2-containerized-visit-counter-api --public --source=. --remote=origin --push
```

Otherwise create an empty public repository through GitHub, then use the exact URL shown by GitHub:

```bash
git remote add origin https://github.com/YOUR_USERNAME/devatrix-week-2-containerized-visit-counter-api.git
git push -u origin main
```

For an existing Phase 2 repository, do not reinitialize or overwrite your remote. Review differences, integrate the files, stage only intended changes, commit and push using the existing branch/remote.

## Submit

Open the repository URL in a signed-out browser to confirm it is public. Verify the source, Compose file, Dockerfile, configuration example, README and actual test evidence appear. Submit the exact URL to the Week 2 Classwork portal. No upload or portal submission was performed during ZIP assembly.
