/* global console, process, Buffer */
/**
 * VR89, one space in an rm command.
 *
 * Builds a throwaway 64 MB disk image, copies this repository's own tracked
 * source files onto it as "the project", adds three log files, and runs the
 * command with a stray space. Nothing outside the mounted image is deleted:
 * every rm runs with its cwd checked to be inside the mount.
 *
 * 1. What the shell hands to rm: `*.log` against `* .log`.
 * 2. How many files are gone after `rm -rf * .log`.
 * 3. How many of those files are still on the disk, byte for byte, read from
 *    the raw image with no filesystem in the way.
 * 4. How many are left as new files are saved onto the same disk, and for the
 *    first 4 MB file, which files it lands on and after how many KB.
 * 5. The same command in a folder with a git repository: `*` skips names that
 *    start with a dot, so .git survives and `git restore .` brings back what
 *    was committed.
 *
 * Usage: node scripts/measure-one-space.mjs [ExFAT|APFS|HFS+] [run name]
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import crypto from "node:crypto";

const FS = process.argv[2] ?? "ExFAT";
const NAME = process.argv[3];
const ROOT = path.resolve(import.meta.dirname, "..");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "one-space-"));
const image = path.join(tmp, "disk.dmg");
const mount = path.join(tmp, "mnt");
fs.mkdirSync(mount);
const run = (cmd, args, opts = {}) =>
  execFileSync(cmd, args, { encoding: "utf8", ...opts });
const bash = (line, cwd) => {
  const real = fs.realpathSync(cwd);
  if (!real.startsWith(fs.realpathSync(mount) + path.sep))
    throw new Error(`refusing to run in ${real}`);
  return run("/bin/bash", ["--noprofile", "--norc", "-c", line], { cwd });
};
const attach = () =>
  run("hdiutil", [
    "attach",
    image,
    "-mountpoint",
    mount,
    "-nobrowse",
    "-owners",
    "off",
  ]);
const detach = () => {
  run("sync", []);
  run("hdiutil", ["detach", mount]);
};
const walk = (dir) =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    if (e.name.startsWith("._") || e.name.startsWith(".fseventsd")) return [];
    const p = path.join(dir, e.name);
    return e.isDirectory() ? walk(p) : [p];
  });

try {
  run("hdiutil", [
    "create",
    "-size",
    "64m",
    "-fs",
    FS,
    "-volname",
    "STICK",
    "-layout",
    "NONE",
    image,
  ]);
  attach();
  const project = path.join(mount, "shop");
  fs.mkdirSync(project);

  const tracked = run(
    "git",
    ["ls-tree", "-r", "--name-only", "HEAD", "src", "scripts", "docs"],
    { cwd: ROOT },
  )
    .trim()
    .split("\n")
    .filter((f) => /\.(tsx?|mjs|sh|md|py)$/.test(f))
    .sort();
  const originals = [];
  for (const f of tracked) {
    const data = execFileSync("git", ["show", `HEAD:${f}`], {
      cwd: ROOT,
      maxBuffer: 1 << 26,
    });
    if (data.length < 512) continue;
    const to = path.join(project, f);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.writeFileSync(to, data);
    originals.push({ file: f, data });
  }
  for (const n of ["access", "error", "debug"]) {
    const data = Buffer.from(`${n} log line\n`.repeat(200));
    fs.writeFileSync(path.join(project, `${n}.log`), data);
    originals.push({ file: `${n}.log`, data });
  }

  const meant = bash("printf '%s\\n' rm -rf *.log", project)
    .trim()
    .split("\n")
    .join(" ");
  const typed = bash("printf '%s\\n' rm -rf * .log", project)
    .trim()
    .split("\n")
    .join(" ");
  const before = walk(project).length;
  run("sync", []);

  // Deleted for real, inside the image only.
  const out = bash("rm -rf * .log; echo exit $?", project).trim();
  const after = walk(project).length;
  detach();

  const rawBefore = fs.readFileSync(image);
  // The deleted files in the order their bytes lie on the disk.
  const order = originals
    .map((o) => ({
      file: o.file,
      size: o.data.length,
      at: rawBefore.indexOf(o.data),
    }))
    .sort((a, b) => a.at - b.at);
  const survivors = () => {
    const raw = fs.readFileSync(image);
    return originals.filter((o) => raw.indexOf(o.data) !== -1).length;
  };
  const stillThere = survivors();

  // New files saved to the same disk: one 4 MB download, then 1 MB at a time.
  const curve = [{ savedMB: 0, readable: stillThere }];
  let saved = 0;
  let overwritten = [];
  while (saved < 16) {
    const mb = saved === 0 ? 4 : 1;
    attach();
    const dir = path.join(mount, "new");
    fs.mkdirSync(dir, { recursive: true });
    const body = crypto.randomBytes(mb * 1024 * 1024);
    fs.writeFileSync(path.join(dir, `after-${saved}.bin`), body);
    detach();
    if (saved === 0) {
      // Where each 4 KB of the download landed, and which deleted file was there.
      const raw = fs.readFileSync(image);
      const landed = [];
      for (let k = 0; k < body.length; k += 4096)
        landed.push(raw.indexOf(body.subarray(k, k + 4096)));
      overwritten = order
        .map((o, slot) => {
          const hit = landed.findIndex(
            (at) => at !== -1 && at < o.at + o.size && at + 4096 > o.at,
          );
          const lost =
            raw.indexOf(originals.find((x) => x.file === o.file).data) === -1;
          return {
            slot,
            file: o.file,
            atKB: hit === -1 ? null : hit * 4,
            lost,
          };
        })
        .filter((o) => o.lost);
    }
    saved += mb;
    curve.push({ savedMB: saved, readable: survivors() });
  }

  // The same command in a committed repository, on the same image.
  attach();
  const repo = path.join(mount, "repo");
  fs.mkdirSync(path.join(repo, "src"), { recursive: true });
  for (let k = 0; k < 20; k++)
    fs.writeFileSync(
      path.join(repo, "src", `f${k}.js`),
      `export const n = ${k};\n`,
    );
  fs.writeFileSync(path.join(repo, "error.log"), "x\n");
  const git =
    "git -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false -c core.hooksPath=/dev/null";
  bash(`git init -q . && ${git} add src && ${git} commit -qm one`, repo);
  bash("rm -rf * .log", repo);
  const gitTest = {
    committed: 20,
    afterRm: fs.readdirSync(repo).filter((f) => !f.startsWith("._")),
    visibleAfterRm: walk(repo).filter((f) => !f.includes("/.git/")).length,
  };
  bash("git restore .", repo);
  gitTest.afterRestore = walk(path.join(repo, "src")).length;
  const echoed = bash(
    "mkdir -p e/docs e/scripts e/src && cd e && touch access.log debug.log error.log && echo rm -rf * .log && ls | wc -l",
    repo,
  )
    .trim()
    .split("\n")
    .map((x) => x.trim());
  detach();

  const result = {
    machine: `${os.cpus()[0].model}, macOS ${run("sw_vers", ["-productVersion"]).trim()}`,
    shell: run("/bin/bash", ["--version"]).split("\n")[0],
    disk: `64 MB ${FS} disk image`,
    commit: run("git", ["rev-parse", "--short", "HEAD"], { cwd: ROOT }).trim(),
    files: originals.length,
    bytes: originals.reduce((n, o) => n + o.data.length, 0),
    logFiles: 3,
    meant,
    typed,
    filesBefore: before,
    filesAfter: after,
    rmOutput: out,
    stillOnDisk: stillThere,
    curve,
    overwritten,
    git: gitTest,
    echo: { prints: echoed[0], leftAfter: Number(echoed[1]) },
  };
  console.log(JSON.stringify(result, null, 2));
  if (NAME)
    fs.writeFileSync(
      path.join(ROOT, "curriculum/vertical/89-one-space/runs", `${NAME}.json`),
      JSON.stringify(result, null, 2) + "\n",
    );
} finally {
  try {
    run("hdiutil", ["detach", mount, "-force"], { stdio: "ignore" });
  } catch {
    // already detached
  }
  fs.rmSync(tmp, { recursive: true, force: true });
}
