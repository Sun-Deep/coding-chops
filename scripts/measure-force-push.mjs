#!/usr/bin/env node
/* global console, process */

// What a `git push --force` from a week-old laptop does to main, and which
// ways back work. A bare repository stands in for GitHub. Every commit has a
// fixed author and date, so the hashes are the same on every machine and the
// ones on screen can be checked against this run.
//
// Writes curriculum/vertical/65-force-push/runs/force-push-<n>.json.
//
// Usage: node scripts/measure-force-push.mjs [run number]
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const runNumber = process.argv[2] ?? "01";
const team = ["Bao", "Jun", "Ana", "Leo", "Mei"];
const weekCommits = 47;
const work = mkdtempSync(join(tmpdir(), "force-push-"));

const baseEnv = {
  PATH: process.env.PATH,
  HOME: work,
  LC_ALL: "C",
  GIT_CONFIG_GLOBAL: "/dev/null",
  GIT_CONFIG_NOSYSTEM: "1",
};

// Monday 2 Nov 2026 09:00 UTC, the day Pip last pulled.
const monday = Date.UTC(2026, 10, 2, 9, 0, 0) / 1000;
let clock = monday;
const tick = (seconds) => {
  clock += seconds;
  return `${clock} +0000`;
};

const git = (dir, args, { author = "Pip", allowFail = false } = {}) => {
  const date = `${clock} +0000`;
  const email = `${author.toLowerCase()}@example.com`;
  const run = spawnSync("git", args, {
    cwd: dir,
    env: {
      ...baseEnv,
      GIT_AUTHOR_NAME: author,
      GIT_AUTHOR_EMAIL: email,
      GIT_COMMITTER_NAME: author,
      GIT_COMMITTER_EMAIL: email,
      GIT_AUTHOR_DATE: date,
      GIT_COMMITTER_DATE: date,
    },
    encoding: "utf8",
  });
  const ok = run.status === 0;
  if (!ok && !allowFail)
    throw new Error(`git ${args.join(" ")} failed in ${dir}:\n${run.stderr}`);
  return { ok, out: run.stdout.trim(), err: run.stderr.trim() };
};

// Push and pull report on stderr. Keep only the lines a terminal would show
// the user about the ref, not the hints.
const refLines = (text) =>
  text
    .split("\n")
    .map((line) => line.trimEnd())
    .filter((line) =>
      /->|^error:|^fatal:|^Successfully|^Already|^Fast-forward/.test(
        line.trim(),
      ),
    )
    .map((line) => line.replace(work, "<tmp>"));

const path = (name) => join(work, name);
const short = (dir, rev) => git(dir, ["rev-parse", "--short=7", rev]).out;
const has = (dir, rev) =>
  git(dir, ["cat-file", "-e", `${rev}^{commit}`], { allowFail: true }).ok;
const weekOn = (dir, ref) => {
  const list = git(dir, ["log", "--format=%s", ref], { allowFail: true });
  return list.ok
    ? list.out.split("\n").filter((s) => s.startsWith("week:")).length
    : 0;
};

// The repository as it stood on Monday morning, and the laptops cloned from it.
const build = (root) => {
  mkdirSync(root, { recursive: true });
  clock = monday;
  git(root, ["init", "-q", "--bare", "-b", "main", "origin.git"]);
  git(root, ["clone", "-q", join(root, "origin.git"), "seed"]);
  const seed = join(root, "seed");
  writeFileSync(join(seed, "app.txt"), "app\n");
  git(seed, ["add", "app.txt"]);
  git(seed, ["commit", "-qm", "base: release 4.2"]);
  git(seed, ["push", "-q", "origin", "main"]);
  for (const name of ["pip", "bao", "jun", "ana", "team"]) {
    git(root, ["clone", "-q", join(root, "origin.git"), name]);
  }

  // A week of the team's work, Monday to Friday, pushed one commit at a time.
  const teamDir = join(root, "team");
  for (let n = 1; n <= weekCommits; n++) {
    const author = team[n % team.length];
    tick(Math.round((4 * 24 * 3600 - 3600) / weekCommits));
    writeFileSync(
      join(teamDir, `${author.toLowerCase()}.txt`),
      `change ${n}\n`,
      { flag: "a" },
    );
    git(teamDir, ["add", "-A"], { author });
    git(teamDir, ["commit", "-qm", `week: change ${n} by ${author}`], {
      author,
    });
    git(teamDir, ["push", "-q", "origin", "main"], { author });
  }

  // Friday at nine: Bao, Jun and Ana pull. Pip does not.
  tick(3600);
  git(join(root, "bao"), ["pull", "-q", "--ff-only"], { author: "Bao" });
  git(join(root, "jun"), ["pull", "-q", "--ff-only"], { author: "Jun" });
  git(join(root, "ana"), ["pull", "-q", "--ff-only"], { author: "Ana" });

  // Friday evening: Pip's one fix, on top of Monday.
  tick(9 * 3600);
  const pip = join(root, "pip");
  writeFileSync(join(pip, "fix.txt"), "fix\n");
  git(pip, ["add", "fix.txt"]);
  git(pip, ["commit", "-qm", "fix: login timeout"]);
  return root;
};

const result = {
  run: runNumber,
  git: git(work, ["--version"]).out,
  teamSize: team.length,
  weekCommits,
};

// 1. The mistake.
{
  const root = build(path("mistake"));
  const pip = join(root, "pip");
  const origin = join(root, "origin.git");
  const before = short(origin, "main");
  const plain = git(pip, ["push", "origin", "main"], { allowFail: true });
  const force = git(pip, ["push", "--force", "origin", "main"], {
    allowFail: true,
  });
  const after = short(origin, "main");
  const tryBack = git(pip, ["push", "origin", `${before}:main`], {
    allowFail: true,
  });

  result.mistake = {
    mainBefore: before,
    mainAfter: after,
    plainPushAccepted: plain.ok,
    plainPushLines: refLines(plain.err),
    forcePushLines: refLines(force.err),
    weekCommitsOnMainBefore: weekCommits,
    weekCommitsOnMainAfter: weekOn(origin, "main"),
    serverStillHasOldCommit: has(origin, before),
    pipHasOldCommit: has(pip, before),
    pipWeekCommitsLocally: weekOn(pip, "--all"),
    pipPushBackAccepted: tryBack.ok,
    pipPushBackLines: refLines(tryBack.err),
  };

  // 2. What each teammate's next pull does, from a copy of Jun's laptop.
  const pulls = {};
  for (const [label, config] of [
    ["noConfig", []],
    ["rebase", ["-c", "pull.rebase=true"]],
    ["merge", ["-c", "pull.rebase=false"]],
    ["ffOnly", ["-c", "pull.ff=only"]],
  ]) {
    const copy = join(root, `jun-${label}`);
    cpSync(join(root, "jun"), copy, { recursive: true });
    const pull = git(copy, [...config, "pull"], {
      author: "Jun",
      allowFail: true,
    });
    pulls[label] = {
      ok: pull.ok,
      lines: refLines(`${pull.out}\n${pull.err}`),
      weekCommitsOnHisMain: weekOn(copy, "main"),
      oldCommitInHisReflog: git(copy, ["reflog", "--format=%h", "main"])
        .out.split("\n")
        .includes(before),
    };
  }
  result.teammatePull = pulls;

  // 3. The rescue, from Bao's laptop. Jun has already pulled with rebase; Ana has not.
  const bao = join(root, "bao");
  const baoHead = short(bao, "HEAD");
  const rescue = git(bao, ["push", "--force", "origin", `${before}:main`], {
    author: "Bao",
    allowFail: true,
  });
  const ana = join(root, "ana");
  const anaPull = git(ana, ["-c", "pull.rebase=true", "pull"], {
    author: "Ana",
    allowFail: true,
  });
  const junAgain = git(
    join(root, "jun-rebase"),
    ["-c", "pull.rebase=true", "pull"],
    {
      author: "Jun",
      allowFail: true,
    },
  );
  result.rescue = {
    baoHead,
    baoHeadMatchesPrintedOldHash: baoHead === before,
    baoWeekCommitsLocally: weekOn(bao, "main"),
    command: `git push --force origin ${before}:main`,
    lines: refLines(rescue.err),
    weekCommitsOnMainAfter: weekOn(join(root, "origin.git"), "main"),
    pipFixOnMainAfter: git(join(root, "origin.git"), [
      "log",
      "--format=%s",
      "main",
    ]).out.includes("fix: login timeout"),
    anaPullAfterRescueLines: refLines(`${anaPull.out}\n${anaPull.err}`),
    anaWeekCommitsAfterRescue: weekOn(ana, "main"),
    junPullAgainLines: refLines(`${junAgain.out}\n${junAgain.err}`),
    junWeekCommitsAfterPullingAgain: weekOn(join(root, "jun-rebase"), "main"),
  };
}

// 4. The same evening with --force-with-lease instead.
{
  const root = build(path("lease"));
  const pip = join(root, "pip");
  const origin = join(root, "origin.git");
  const lease = git(pip, ["push", "--force-with-lease", "origin", "main"], {
    allowFail: true,
  });
  result.lease = {
    accepted: lease.ok,
    lines: refLines(lease.err),
    weekCommitsOnMainAfter: weekOn(origin, "main"),
  };
}

// 5. The known hole: a background fetch updates origin/main, so the lease
// passes. --force-if-includes closes it.
{
  const root = build(path("autofetch"));
  const pip = join(root, "pip");
  git(pip, ["fetch", "-q"]);
  const withInclude = git(
    pip,
    ["push", "--force-with-lease", "--force-if-includes", "origin", "main"],
    {
      allowFail: true,
    },
  );
  const leaseOnly = git(pip, ["push", "--force-with-lease", "origin", "main"], {
    allowFail: true,
  });
  result.leaseAfterBackgroundFetch = {
    forceIfIncludesAccepted: withInclude.ok,
    forceIfIncludesLines: refLines(withInclude.err),
    leaseOnlyAccepted: leaseOnly.ok,
    leaseOnlyLines: refLines(leaseOnly.err),
    weekCommitsOnMainAfter: weekOn(join(root, "origin.git"), "main"),
  };
}

assert.equal(result.mistake.plainPushAccepted, false);
assert.equal(result.mistake.weekCommitsOnMainAfter, 0);
assert.equal(result.mistake.pipPushBackAccepted, false);
assert.equal(result.rescue.weekCommitsOnMainAfter, weekCommits);
assert.equal(result.lease.accepted, false);
assert.equal(result.teammatePull.rebase.weekCommitsOnHisMain ?? 0, 0);

const out = join("curriculum", "vertical", "65-force-push", "runs");
mkdirSync(out, { recursive: true });
writeFileSync(
  join(out, `force-push-${runNumber}.json`),
  `${JSON.stringify(result, null, 2)}\n`,
);
rmSync(work, { recursive: true, force: true });
console.log(JSON.stringify(result, null, 2));
