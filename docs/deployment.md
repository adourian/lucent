# Deployment

Lucent uses `dev` for testing and `main` for production. Railway hosts the
backend; Vercel hosts the frontend.

## 1. Test on dev

Commit your changes on `dev`, then push:

```sh
git push origin dev
```

Wait for GitHub CI to pass and for both dev deployments to finish. Open the
deployed dev frontend and check that the app and your changes work.

Once testing is finished, remove the active backend deployment in Railway's
**dev environment** to save resources. Keep the service and its configuration
so it can deploy again next time.

## 2. Release to production

Open a PR from `dev` into `main`. Wait for its checks, then merge using
**Create a merge commit**. Keep the `dev` branch.

The merge triggers CI on `main` and new production deployments on Railway
and Vercel. Wait for CI and both deployments to succeed, then check the live
app and the feature you changed.

Railway's **Wait for CI** and Vercel's
[Deployment Checks](https://vercel.com/docs/deployment-checks) are separate
settings. Vercel may build before GitHub CI finishes; its production CI gate
must be configured in Vercel.

## 3. Sync branches after the release

Run this before starting new work on `dev`, with a clean working tree:

```sh
git fetch origin
git switch main
git merge --ff-only origin/main
git switch dev
git merge --ff-only origin/main
git push origin dev
```

This updates local `main`, then moves local and remote `dev` to the same
release commit, removing the merge-only "behind main" count.

This assumes the PR used a merge commit and `dev` has no new unmerged commits.
If a fast-forward fails, stop and inspect the history.

The final push may trigger another dev deployment. If it does, remove the
Railway dev backend deployment again once that run has finished.

### If local edits block switching branches

Temporarily stash them before running the sync commands above. `-u` includes
new, untracked files:

```sh
git stash push -u -m "Work before branch sync"
```

Once the sync is finished and you are back on `dev`, restore the edits:

```sh
git stash pop
```
