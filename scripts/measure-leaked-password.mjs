#!/usr/bin/env node
/* global console, process */

// What happens to a password that was pushed and then deleted, and what each
// fix does about it. A bare repository stands in for GitHub; a second clone is
// Sam's laptop. Every commit has a fixed author and date, so the hashes are the
// same on every machine and the ones on screen can be checked against this run.
//
// The password is made up. Nothing here talks to GitHub.
//
// Writes curriculum/vertical/70-leaked-password/runs/leak-<n>.json.
//
// Usage: node scripts/measure-leaked-password.mjs [run number]
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import {
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const runNumber = process.argv[2] ?? "01";
const work = mkdtempSync(join(tmpdir(), "leaked-password-"));
const PASSWORD = "kM4x9-RvT2-qp7L";
const NEW_PASSWORD = "Zq8nW-3hTy-c5Fd";

const baseEnv = {
  PATH: process.env.PATH,
  HOME: work,
  LC_ALL: "C",
  GIT_CONFIG_GLOBAL: "/dev/null",
  GIT_CONFIG_NOSYSTEM: "1",
};

// Friday 20 Nov 2026, 08:30 UTC.
let clock = Date.UTC(2026, 10, 20, 8, 30, 0) / 1000;
const tick = (seconds) => (clock += seconds);

const git = (dir, args, { author = "Tara", allowFail = false } = {}) => {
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
  return { ok, out: run.stdout.trimEnd(), err: run.stderr.trimEnd() };
};

const path = (name) => join(work, name);
const write = (dir, file, text) => writeFileSync(join(dir, file), text);
const short = (dir, rev) => git(dir, ["rev-parse", "--short=7", rev]).out;
const has = (dir, rev) =>
  git(dir, ["cat-file", "-e", `${rev}^{commit}`], { allowFail: true }).ok;
const clean = (text) => text.replaceAll(work, "<tmp>");
// Push reports on stderr; keep the line a terminal shows about the branch.
const refLine = (text) =>
  clean(text)
    .split("\n")
    .map((l) => l.trim())
    .filter((l) => /->/.test(l));

const env = (password) =>
  `DB_HOST=db.internal\nDB_USER=app\nDB_PASSWORD=${password}\n`;

// GitHub, and the team's history before today.
const remote = path("github.git");
mkdirSync(remote);
git(remote, ["init", "--bare", "-q", "-b", "main"]);
const seed = path("seed");
mkdirSync(seed);
git(seed, ["init", "-q", "-b", "main"]);
const earlier = [
  ["Ravi", "README.md", "# shop\n", "start project"],
  ["Sam", "app.js", "const db = require('./db');\n", "add app"],
  ["Ravi", "db.js", "module.exports = connect(process.env);\n", "read db config from env"],
];
for (const [who, file, text, message] of earlier) {
  tick(600);
  write(seed, file, text);
  git(seed, ["add", file], { author: who });
  git(seed, ["commit", "-q", "-m", message], { author: who });
}
git(seed, ["remote", "add", "origin", remote]);
git(seed, ["push", "-q", "origin", "main"]);

// Tara's laptop.
const tara = path("tara");
git(work, ["clone", "-q", remote, tara]);
tick(1800);
write(tara, "login.js", "export function login(user, pass) {\n  return db.check(user, pass);\n}\n");
write(tara, ".env", env(PASSWORD));
const statusBefore = git(tara, ["status", "--short"]).out;
git(tara, ["add", "."]);
git(tara, ["commit", "-q", "-m", "add login"]);
const leakCommit = short(tara, "HEAD");
const firstPush = git(tara, ["push", "origin", "main"]);

// Sam pulls a minute later.
const sam = path("sam");
tick(60);
git(work, ["clone", "-q", remote, sam], { author: "Sam" });

// Tara sees it and deletes it.
tick(120);
git(tara, ["rm", "-q", "--cached", ".env"]);
git(tara, ["commit", "-q", "-m", "remove password"]);
const removeCommit = short(tara, "HEAD");
const secondPush = git(tara, ["push", "origin", "main"]);
const onDiskAfterRemove = existsSync(join(tara, ".env"));
const statusAfterRemove = git(tara, ["status", "--short"]).out;

// Ravi searches the history for the password.
const pickaxe = git(tara, [
  "log",
  "--format=%h %s",
  "-p",
  `-S${PASSWORD}`,
  "--",
  ".env",
]).out;
const pickaxeCommits = git(tara, ["log", "--format=%h %s", `-S${PASSWORD}`])
  .out.split("\n");
const showOld = git(tara, ["show", `${leakCommit}:.env`]).out;

// Tara squashes both commits and force pushes.
tick(90);
git(tara, ["reset", "--soft", "HEAD~2"]);
git(tara, ["commit", "-q", "-m", "add login"]);
const squashCommit = short(tara, "HEAD");
const squashFiles = git(tara, ["show", "--format=", "--name-only", "HEAD"]).out;
const forcePush = git(tara, ["push", "--force", "origin", "main"]);
const remoteMain = short(remote, "main");
const passwordOnMain = git(remote, ["log", "--format=%h", `-S${PASSWORD}`, "main"]).out;

// What still has it.
const samStillHas = has(sam, leakCommit);
const samShows = git(sam, ["show", `${leakCommit}:.env`]).out;
const remoteByHash = has(remote, leakCommit);
const remoteShows = git(remote, ["show", `${leakCommit}:.env`]).out;
// Only a garbage collection on the server would drop it. GitHub decides when
// that happens; this bare repository does it on command.
git(remote, ["reflog", "expire", "--expire=now", "--all"]);
git(remote, ["gc", "-q", "--prune=now"]);
const remoteAfterGc = has(remote, leakCommit);
const samAfterServerGc = has(sam, leakCommit);

// The real fix: change the password, then ignore the file.
tick(300);
write(tara, ".env", env(NEW_PASSWORD));
write(tara, ".gitignore", ".env\n");
const statusIgnored = git(tara, ["status", "--short"]).out;
git(tara, ["add", ".gitignore"]);
git(tara, ["commit", "-q", "-m", "ignore .env"]);
const ignoreCommit = short(tara, "HEAD");
const lastPush = git(tara, ["push", "origin", "main"]);
const statusClean = git(tara, ["status"]).out;
const onDiskAtEnd = existsSync(join(tara, ".env"));
const envAtEnd = readFileSync(join(tara, ".env"), "utf8");
const lastFiles = git(tara, ["show", "--format=", "--name-only", "HEAD"]).out;
const graphAtEnd = git(tara, ["log", "--format=%h %an %s", "main"]).out;
const oldPasswordWorksOnSam = samShows.includes(PASSWORD) && envAtEnd.includes(NEW_PASSWORD);

// How long the search takes once the history is long: 10,000 commits by a
// team, the password added in commit 3,000 and removed in 3,001.
const big = path("big");
mkdirSync(big);
git(big, ["init", "-q", "-b", "main"]);
const lines = [];
const t0 = Date.UTC(2024, 0, 1) / 1000;
for (let i = 1; i <= 10000; i++) {
  const when = `${t0 + i * 3600} +0000`;
  let body;
  if (i === 3000) body = `M 100644 inline .env\ndata ${env(PASSWORD).length}\n${env(PASSWORD)}`;
  else if (i === 3001) body = "D .env\n";
  else {
    const text = `// change ${i}\n`;
    body = `M 100644 inline src/file${i % 200}.js\ndata ${text.length}\n${text}`;
  }
  const msg = `change ${i}`;
  lines.push(
    `commit refs/heads/main\nmark :${i}\ncommitter Team <team@example.com> ${when}\ndata ${msg.length}\n${msg}\n${i > 1 ? `from :${i - 1}\n` : ""}${body}\n`,
  );
}
const imported = spawnSync("git", ["fast-import", "--quiet"], {
  cwd: big,
  env: baseEnv,
  input: lines.join(""),
  encoding: "utf8",
});
assert.equal(imported.status, 0, imported.stderr);
const timings = [];
let found = [];
for (let k = 0; k < 5; k++) {
  const a = process.hrtime.bigint();
  found = git(big, ["log", "--format=%s", `-S${PASSWORD}`, "main"]).out.split("\n");
  timings.push(Number(process.hrtime.bigint() - a) / 1e6);
}
timings.sort((a, b) => a - b);

// The story's claims.
assert.match(statusBefore, /\?\? \.env/);
assert.equal(onDiskAfterRemove, true);
assert.deepEqual(pickaxeCommits, [
  `${removeCommit} remove password`,
  `${leakCommit} add login`,
]);
assert.ok(showOld.includes(PASSWORD));
assert.ok(!squashFiles.includes(".env"));
assert.equal(remoteMain, squashCommit);
assert.equal(passwordOnMain, "");
assert.equal(samStillHas, true);
assert.ok(samShows.includes(PASSWORD));
assert.equal(remoteByHash, true);
assert.equal(remoteAfterGc, false);
assert.equal(samAfterServerGc, true);
assert.equal(statusIgnored.split("\n").includes("?? .env"), false);
assert.match(statusClean, /nothing to commit, working tree clean/);
assert.equal(onDiskAtEnd, true);
assert.ok(!lastFiles.includes(".env"));
assert.deepEqual(found, ["change 3001", "change 3000"]);

const result = {
  password: PASSWORD,
  newPassword: NEW_PASSWORD,
  conditions: {
    git: git(work, ["--version"]).out.replace("git version ", ""),
    os: `${process.platform} ${process.arch}`,
    date: new Date().toISOString().slice(0, 10),
    remote: "a local bare repository standing in for GitHub",
  },
  frame0: {
    statusBefore: statusBefore.split("\n"),
    leakCommit,
    firstPush: refLine(firstPush.err),
    removeCommit,
    secondPush: refLine(secondPush.err),
    statusAfterRemove: statusAfterRemove.split("\n"),
    envOnDiskAfterRemove: onDiskAfterRemove,
  },
  search: {
    command: `git log -p -S${PASSWORD} -- .env`,
    output: clean(pickaxe).split("\n"),
    commits: pickaxeCommits,
    showOld: showOld.split("\n"),
  },
  squash: {
    commands: ["git reset --soft HEAD~2", 'git commit -m "add login"', "git push --force origin main"],
    squashCommit,
    files: squashFiles.split("\n"),
    forcePush: refLine(forcePush.err),
    remoteMain,
    passwordOnRemoteMain: passwordOnMain !== "",
  },
  copies: {
    samHasOldCommit: samStillHas,
    samShows: samShows.split("\n"),
    remoteServesOldCommitByHash: remoteByHash,
    remoteAfterGc,
    samAfterServerGc,
  },
  fix: {
    statusAfterIgnore: statusIgnored.split("\n"),
    ignoreCommit,
    lastPush: refLine(lastPush.err),
    statusClean: statusClean.split("\n"),
    envOnDisk: onDiskAtEnd,
    envAtEnd: envAtEnd.trimEnd().split("\n"),
    lastCommitFiles: lastFiles.split("\n"),
    log: graphAtEnd.split("\n"),
    oldPasswordStillInSamsCopy: oldPasswordWorksOnSam,
  },
  bigHistory: {
    commits: 10000,
    addedIn: 3000,
    removedIn: 3001,
    found,
    medianMs: Number(timings[2].toFixed(1)),
    maxMs: Number(timings[4].toFixed(1)),
    runs: timings.map((t) => Number(t.toFixed(1))),
  },
};

const outDir = join("curriculum", "vertical", "70-leaked-password", "runs");
mkdirSync(outDir, { recursive: true });
const out = join(outDir, `leak-${runNumber}.json`);
writeFileSync(out, `${JSON.stringify(result, null, 2)}\n`);
rmSync(work, { recursive: true, force: true });
console.log(JSON.stringify({ leakCommit, removeCommit, squashCommit, ignoreCommit, remoteMain, search: result.bigHistory.medianMs }, null, 0));
console.log(`wrote ${out}`);
