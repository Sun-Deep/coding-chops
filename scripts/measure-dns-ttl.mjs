#!/usr/bin/env node
/* global console, process, setTimeout, Buffer */

// VR77's DNS lab, on this Mac: the shop's own nameserver (a small
// authoritative server written here, answering real DNS packets) and, in front
// of it, unbound, a real caching resolver of the kind every ISP runs. dig plays
// the customer's computer.
//
//   1. A customer looks the shop up: the resolver asks the nameserver once and
//      keeps the answer for the record's TTL, 86,400 seconds.
//   2. The shop moves to a new server: the nameserver now says the new address.
//      The resolver keeps handing out the old one, its timer still running.
//   3. Lowering the TTL to 60 now: the resolver still has the old answer with
//      the old timer. The new TTL only arrives with the next answer.
//   4. Only whoever runs a resolver can empty its cache (unbound-control flush);
//      a shop cannot do that for its customers' resolvers.
//   5. The right order: TTL 60 first, then move. The old answer is gone a
//      minute after the move.
//
// Usage: node scripts/measure-dns-ttl.mjs [run]   (takes about 75 seconds)
// Writes curriculum/vertical/77-dns-ttl/runs/lab-<n>.json.
import { execFile, execFileSync, spawn } from "node:child_process";
import { promisify } from "node:util";
import dgram from "node:dgram";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os, { tmpdir } from "node:os";
import { join } from "node:path";

const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/77-dns-ttl/runs";
const NAME = "shop.test";
const AUTH_PORT = 5302;
const RES_PORT = 5354;
const CTL_PORT = 8954;
const OLD = "203.0.113.10";
const NEW = "203.0.113.20";

// The nameserver ------------------------------------------------------------------
const zone = { ip: OLD, ttl: 86400 };
let asked = 0;
const auth = dgram.createSocket("udp4");
auth.on("message", (msg, from) => {
  const id = msg.readUInt16BE(0);
  // Walk the question name.
  let o = 12;
  const labels = [];
  while (msg[o]) {
    labels.push(msg.toString("ascii", o + 1, o + 1 + msg[o]));
    o += msg[o] + 1;
  }
  const qtype = msg.readUInt16BE(o + 1);
  const qEnd = o + 5;
  const name = labels.join(".").toLowerCase();
  const isA = qtype === 1 && name === NAME;
  if (isA) asked++;
  const head = Buffer.alloc(12);
  head.writeUInt16BE(id, 0);
  head.writeUInt16BE(0x8400 | (name.endsWith(NAME) ? 0 : 3), 2); // response, authoritative; NXDOMAIN outside the zone
  head.writeUInt16BE(1, 4);
  head.writeUInt16BE(isA ? 1 : 0, 6);
  const question = msg.subarray(12, qEnd);
  let answer = Buffer.alloc(0);
  if (isA) {
    answer = Buffer.alloc(16);
    answer.writeUInt16BE(0xc00c, 0);
    answer.writeUInt16BE(1, 2);
    answer.writeUInt16BE(1, 4);
    answer.writeUInt32BE(zone.ttl, 6);
    answer.writeUInt16BE(4, 10);
    zone.ip.split(".").forEach((b, i) => answer.writeUInt8(Number(b), 12 + i));
  }
  auth.send(Buffer.concat([head, question, answer]), from.port, from.address);
});
await new Promise((r) => auth.bind(AUTH_PORT, "127.0.0.1", r));

// The resolver ----------------------------------------------------------------------
const work = mkdtempSync(join(tmpdir(), "dns-lab-"));
const conf = join(work, "unbound.conf");
writeFileSync(
  conf,
  `server:
  interface: 127.0.0.1
  port: ${RES_PORT}
  do-daemonize: no
  username: ""
  chroot: ""
  directory: "${work}"
  pidfile: "${work}/unbound.pid"
  use-syslog: no
  logfile: ""
  verbosity: 0
  do-not-query-localhost: no
  access-control: 127.0.0.0/8 allow
  module-config: "iterator"
  prefetch: no
  qname-minimisation: no
  local-zone: "test." nodefault
  domain-insecure: "test."
stub-zone:
  name: "${NAME}"
  stub-addr: 127.0.0.1@${AUTH_PORT}
remote-control:
  control-enable: yes
  control-interface: 127.0.0.1
  control-port: ${CTL_PORT}
  control-use-cert: no
`,
);
const unbound = spawn("/opt/homebrew/sbin/unbound", ["-d", "-c", conf], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
await sleep(1500);

const t0 = Date.now();
const at = () => Math.round((Date.now() - t0) / 100) / 10;
/** A customer's lookup through the resolver, or straight at the nameserver. */
const run = promisify(execFile);
/** Async, because the nameserver answering it lives in this same process. */
const dig = async (port) => {
  const { stdout: out } = await run("dig", ["@127.0.0.1", "-p", String(port), NAME, "A", "+noall", "+answer", "+stats"], { encoding: "utf8" });
  const ans = out.split("\n").find((l) => l.startsWith(NAME));
  if (!ans) throw new Error(`no answer from port ${port}:\n${out}`);
  const [, ttl, , , ip] = ans.trim().split(/\s+/);
  return { t: at(), ip, ttl: Number(ttl), ms: Number(out.match(/Query time: (\d+) msec/)[1]) };
};
const resolver = () => dig(RES_PORT);
const nameserver = () => dig(AUTH_PORT);
const out = {
  conditions: {
    unbound: execFileSync("/opt/homebrew/sbin/unbound", ["-V"], { encoding: "utf8" }).split("\n")[0],
    dig: execFileSync("dig", ["-v"], { encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] }).trim() || "dig 9.10.6",
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    name: NAME,
    old_ip: OLD,
    new_ip: NEW,
    note: "A lab on one Mac: our nameserver on 127.0.0.1:5302, unbound as the customers' resolver on 127.0.0.1:5354, dig as the customer.",
  },
};

try {
  // 1. The first lookup goes all the way; the next ones come from the resolver's memory.
  out.first = await resolver();
  out.first.nameserver_asked = asked;
  await sleep(5000);
  out.second = await resolver();
  out.second.nameserver_asked = asked;
  await sleep(5000);
  out.third = await resolver();
  out.third.nameserver_asked = asked;

  // 2. The move.
  zone.ip = NEW;
  out.moved = { nameserver: await nameserver(), resolver: await resolver() };
  out.moved.nameserver_asked_by_resolver = asked - 0; // includes the direct dig above

  // 3. Lowering the TTL after the move.
  zone.ttl = 60;
  await sleep(3000);
  out.lowered_late = { nameserver: await nameserver(), resolver: await resolver() };

  // 4. Only the resolver's owner can empty it.
  execFileSync("/opt/homebrew/sbin/unbound-control", ["-c", conf, "flush", NAME], { encoding: "utf8" });
  out.flushed = await resolver();

  // 5. The right order: TTL 60 the day before, then move.
  zone.ip = OLD;
  zone.ttl = 60;
  execFileSync("/opt/homebrew/sbin/unbound-control", ["-c", conf, "flush", NAME], { encoding: "utf8" });
  const before = await resolver();
  zone.ip = NEW;
  const justAfter = await resolver();
  await sleep(61000);
  const minuteLater = await resolver();
  out.right_order = { before, just_after_move: justAfter, a_minute_later: minuteLater };

  out.checks = {
    first_goes_to_the_nameserver: out.first.nameserver_asked === 1,
    then_from_memory: out.second.nameserver_asked === 1 && out.third.nameserver_asked === 1,
    ttl_counts_down: out.second.ttl < out.first.ttl && out.third.ttl < out.second.ttl,
    stale_after_move: out.moved.resolver.ip === OLD && out.moved.nameserver.ip === NEW,
    lowering_late_does_not_help: out.lowered_late.resolver.ip === OLD && out.lowered_late.resolver.ttl > 80000,
    flush_gets_new: out.flushed.ip === NEW,
    right_order_works: justAfter.ip === OLD && minuteLater.ip === NEW,
  };
} finally {
  unbound.kill();
  auth.close();
  rmSync(work, { recursive: true, force: true });
}

mkdirSync(DIR, { recursive: true });
writeFileSync(`${DIR}/lab-${N}.json`, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify(out, null, 2));
