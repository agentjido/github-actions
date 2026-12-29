# Kiln check (experimental)

Use this step only with a Kiln controller and a restricted organization runner group.
From a reviewed revision of this branch, get the full commit SHA with `git rev-parse HEAD`.
Pass it to the Kiln CLI with the repository name.

```sh
sprite-kiln connect OWNER/REPO --custom \
  --check-action agentjido/github-actions/.github/actions/kiln-check@FULL_COMMIT_SHA
```

Review the jobs and workflow before approval. The caller owns the matrix, the unique
run and attempt labels, and the main branch restriction. The group must permit
only that repository and its managed workflow on main. This step passes one role
to the staged worker. The worker verifies the repository ID, revision, run,
attempt and role before it executes `bin/ci run`. It refuses a second execution.

Keep pull requests, merge groups and other actors on hosted CI. Do not add
checkout, shared caches or secrets to the Kiln job. Disconnect to drain workers
and remove the managed workflow. The hosted caller must handle that case.
