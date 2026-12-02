import type { ReactNode } from "react";
import { Easing, interpolate } from "remotion";
import lab from "../../../curriculum/vertical/77-dns-ttl/runs/lab-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT } from "../../shared/vertical/palette";
import { STEMS, wordAt } from "./lines";

/**
 * The picture for VR77, drawn so the cause can be watched.
 *
 * Top to bottom, the way a request travels: six customers, the two internet
 * providers they ask (A looked the shop up before the move, B after), our DNS,
 * and the two servers. Every request is a dot that runs that route.
 *
 * Each provider keeps the shop's address on a sticky note with a timer. A's
 * note says the old address, so A's customers are sent to the old server, which
 * Egg switched off. Lowering the TTL at our DNS never reaches A's note. Turning
 * the old server back on and passing its requests to the new one saves A's
 * customers until the note runs out. Last: TTL 60 set the day before, and A's
 * note turns to the new address a minute after the move.
 *
 * Orange is the stale address and what it breaks. Every number is from our
 * lab, `runs/lab-01.json`.
 *
 * Layout, top down: mark 190, headline 248, customers 410, providers 520 to
 * 720, our DNS 790 to 900, servers 990 to 1170, captions on the baseline 1460.
 */
const S = (n: number) => STEMS[n - 1].startS;
export const B = {
  off: wordAt("off", S(2)),
  changed: wordAt("changed", S(3)),
  provider: wordAt("provider", S(4)),
  once: wordAt("once", S(4)),
  writes: wordAt("writes", S(4)),
  ttl4: wordAt("ttl", S(4)),
  n86400: wordAt("86400", S(5)),
  day5: wordAt("day", S(5)),
  yesterday: wordAt("yesterday", S(6)),
  tomorrow: wordAt("tomorrow", S(6)),
  sixty7: wordAt("60", S(7)),
  late: wordAt("late", S(8)),
  copy8: wordAt("copy", S(8)),
  stillSays: wordAt("still", S(8)),
  turn: wordAt("turn", S(10)),
  pass: wordAt("pass", S(10)),
  back11: wordAt("back", S(11)),
  set12: wordAt("set", S(12)),
  before12: wordAt("before", S(12)),
  forgotten: wordAt("forgotten", S(12)),
  minute: wordAt("minute", S(12)),
};
export const MOVED = B.changed; // the record flips at our DNS
export const ASK_AT = B.once - 0.4; // the provider's one question, shown again
export const TTL_LOWERED = B.sixty7 - 0.1;
export const OLD_ON = B.turn;
export const FORWARD = B.pass;
export const RIGHT_WAY = S(12) - 0.1;
/** In the replay, the move happens as he says "a day before" is over. */
export const MOVE_2 = wordAt("before", S(12)) + 0.6;

const EASE = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.45, 0, 0.55, 1) } as const;
const OUT = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) } as const;
const BACK = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.34, 1.4, 0.64, 1) } as const;
export const ease = (t: number, a: number, len: number) => interpolate(t, [a, a + len], [0, 1], EASE);
export const rise = (t: number, a: number, len = 0.3) => interpolate(t, [a, a + len], [0, 1], OUT);
const pop = (t: number, a: number, len = 0.35) => interpolate(t, [a, a + len], [0, 1], BACK);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

export const INK = "#F2F2F4";
export const DIM = "#8B8B93";
const PANEL = "#15171D";
const EDGE = "#2A2C34";
const PAPER = "#EFEDE6";
const PAPER_INK = "#1B1C22";
export const MONO = { fontFamily: theme.monoFamily, fontVariantLigatures: "none" } as const;
const n = (v: number) => v.toLocaleString("en-US");
const OLD = lab.conditions.old_ip;
const NEW = lab.conditions.new_ip;

// Places ---------------------------------------------------------------------------
const A_X = 311; // provider A's centre
const B_X = 769; // provider B's centre
const DEVICE_Y = 430;
const PROV_TOP = 530;
const PROV_H = 236;
const PROV_W = 430;
const DNS_Y = 812;
const DNS_H = 170;
const SRV_TOP = 1022;
const OLD_X = 311;
const NEW_X = 769;
const DEVICES = [
  { x: 160, side: "A" },
  { x: 311, side: "A" },
  { x: 462, side: "A" },
  { x: 618, side: "B" },
  { x: 769, side: "B" },
  { x: 920, side: "B" },
] as const;

// What each part says at time t ------------------------------------------------------

/** Provider A's note: the old address until the right-way demo flips it. */
const noteA = (t: number) => {
  if (t >= RIGHT_WAY) {
    const flipped = t >= B.minute;
    return { ip: flipped ? NEW : OLD, timer: flipped ? `${lab.right_order.a_minute_later.ttl} s` : `${lab.right_order.before.ttl} s`, stale: !flipped && t >= MOVE_2 };
  }
  // The measured countdown: 86,400 when written, 86,395 and 86,390 five and ten seconds on.
  const written = B.writes;
  let ttl = lab.first.ttl;
  if (t >= written + 1.6) ttl = lab.second.ttl;
  if (t >= written + 3.2) ttl = lab.third.ttl;
  if (t >= TTL_LOWERED) ttl = lab.lowered_late.resolver.ttl;
  return { ip: OLD, timer: `${n(ttl)} s`, stale: true };
};
const dnsRecord = (t: number) => {
  if (t >= RIGHT_WAY) return { ip: t >= MOVE_2 ? NEW : OLD, ttl: lab.right_order.before.ttl };
  // The move happened an hour before the story starts: our DNS already says the new address.
  return { ip: NEW, ttl: t >= TTL_LOWERED ? lab.lowered_late.nameserver.ttl : lab.moved.nameserver.ttl };
};
/** Is the old server on? On at the start of the story (before the move), off after, on again when Potato says so. */
const oldOn = (t: number) => (t >= OLD_ON ? 1 : 0);

// Pieces ------------------------------------------------------------------------------

const Device: React.FC<{ x: number; failed: number; ok: number }> = ({ x, failed, ok }) => (
  <div style={{ position: "absolute", left: x - 46, top: DEVICE_Y - 40 }}>
    <div
      style={{
        width: 92,
        height: 60,
        borderRadius: 8,
        border: `3px solid ${failed > 0.5 ? ACCENT : "#C9C8C2"}`,
        background: failed > 0.5 ? "rgba(255,122,51,0.15)" : ok > 0.5 ? "rgba(242,242,244,0.12)" : "transparent",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontSize: 34,
        fontWeight: 800,
        color: failed > 0.5 ? ACCENT : INK,
      }}
    >
      {failed > 0.5 ? "!" : ok > 0.5 ? "✓" : ""}
    </div>
    <div style={{ width: 112, height: 8, marginLeft: -10, borderRadius: 4, background: "#C9C8C2", marginTop: 3 }} />
  </div>
);

const Note: React.FC<{ ip: string; timer: string; stale: boolean; glow: number; scale?: number }> = ({ ip, timer, stale, glow, scale = 1 }) => (
  <div
    style={{
      width: 350,
      padding: "12px 18px",
      borderRadius: 10,
      background: PAPER,
      color: PAPER_INK,
      boxShadow: `0 6px 0 rgba(0,0,0,0.35)${glow > 0.01 ? `, 0 0 0 ${4 * glow}px ${ACCENT}` : ""}`,
      transform: `rotate(-1.5deg) scale(${scale})`,
      ...MONO,
    }}
  >
    <div style={{ fontSize: 24, color: "#6B6A66" }}>shop.test</div>
    <div style={{ fontSize: 38, fontWeight: 800, color: stale ? "#D9541A" : PAPER_INK }}>{ip}</div>
    <div style={{ fontSize: 32, marginTop: 2 }}>⏱ {timer}</div>
  </div>
);

const Provider: React.FC<{ x: number; name: string; children: ReactNode; dim: number }> = ({ x, name, children, dim }) => (
  <div
    style={{
      position: "absolute",
      left: x - PROV_W / 2,
      top: PROV_TOP,
      width: PROV_W,
      height: PROV_H,
      borderRadius: 22,
      background: PANEL,
      border: `2px solid ${EDGE}`,
      opacity: 1 - 0.6 * dim,
    }}
  >
    <div style={{ position: "absolute", top: 12, left: 20, ...MONO, fontSize: 25, color: DIM, whiteSpace: "nowrap" }}>{name}</div>
    <div style={{ position: "absolute", top: 58, left: 40 }}>{children}</div>
  </div>
);

const Server: React.FC<{ x: number; on: number; label: string; dead: number }> = ({ x, on, label, dead }) => (
  <div style={{ position: "absolute", left: x - 150, top: SRV_TOP, width: 300 }}>
    {[0, 1, 2].map((i) => (
      <div
        key={i}
        style={{
          height: 44,
          marginBottom: 8,
          borderRadius: 10,
          background: on > 0.5 ? "#23262E" : "#121318",
          border: `2px solid ${dead > 0.5 ? ACCENT : on > 0.5 ? "#3A3D47" : "#22242A"}`,
          display: "flex",
          alignItems: "center",
          padding: "0 16px",
          gap: 10,
        }}
      >
        <div style={{ width: 12, height: 12, borderRadius: 6, background: on > 0.5 ? "#E6E4DE" : "#2E3038" }} />
        <div style={{ flex: 1, height: 6, borderRadius: 3, background: on > 0.5 ? "#3A3D47" : "#1C1E24" }} />
      </div>
    ))}
    <div style={{ textAlign: "center", ...MONO, fontSize: 25, color: dead > 0.5 ? ACCENT : DIM, whiteSpace: "nowrap", marginTop: 2 }}>{label}</div>
  </div>
);

/** One request: device to provider to (DNS once, in the explain beat) to server. */
const Dot: React.FC<{ pts: Array<[number, number]>; k: number; colour: string; size?: number }> = ({ pts, k, colour, size = 18 }) => {
  if (k <= 0 || k >= 1) return null;
  const seg = pts.length - 1;
  const f = k * seg;
  const i = Math.min(seg - 1, Math.floor(f));
  const u = f - i;
  const x = lerp(pts[i][0], pts[i + 1][0], u);
  const y = lerp(pts[i][1], pts[i + 1][1], u);
  return <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size, borderRadius: size / 2, background: colour, boxShadow: `0 0 12px ${colour}` }} />;
};

// The scene ------------------------------------------------------------------------------

const SPAWN = 0.5; // a new request from each side every half second
const TRIP = 1.6;

/** Is the explain beat on: everything but provider A and our DNS dims while he says who asks whom. */
const focusA = (t: number) => ease(t, S(4) - 0.2, 0.4) * (1 - ease(t, S(5) + 0.3, 0.4));
/** The big timer: the note's TTL taking over the middle of the frame. */
const bigTimer = (t: number) => ease(t, B.n86400 - 0.3, 0.5) * (1 - ease(t, S(6) + 0.4, 0.5));

export const Network: React.FC<{ t: number }> = ({ t }) => {
  const dim = focusA(t);
  const big = bigTimer(t);
  const ra = noteA(t);
  const rec = dnsRecord(t);
  const on = oldOn(t);
  const forwarding = t >= FORWARD ? rise(t, FORWARD, 0.4) * (1 - rise(t, RIGHT_WAY, 0.3)) : 0;
  const rightWay = t >= RIGHT_WAY;

  // Requests: each side spawns a dot every half second; where it ends depends on what the note says when it leaves.
  const dots: ReactNode[] = [];
  const flow = 1 - dim; // the flow pauses while he explains the one question
  for (let s = -TRIP; s < t; s += SPAWN) {
    const k = (t - s) / TRIP;
    if (k >= 1.25) continue;
    const idx = Math.round((s + 10) / SPAWN);
    for (const side of ["A", "B"] as const) {
      const dev = DEVICES[(side === "A" ? 0 : 3) + (idx % 3)];
      const px = side === "A" ? A_X : B_X;
      const note = side === "A" || s >= RIGHT_WAY ? noteA(Math.max(0, s)) : { ip: NEW };
      const target = note.ip === OLD ? OLD_X : NEW_X;
      const pts: Array<[number, number]> = [
        [dev.x, DEVICE_Y + 20],
        [px, PROV_TOP + 30],
        [px, PROV_TOP + PROV_H - 10],
        [target, SRV_TOP - 8],
      ];
      const toOldOff = target === OLD_X && oldOn(s + TRIP * 0.9) === 0;
      if (target === OLD_X && t >= FORWARD && s < RIGHT_WAY) pts.push([NEW_X, SRV_TOP - 8]);
      const colour = toOldOff ? ACCENT : INK;
      dots.push(<Dot key={`${side}${idx}`} pts={pts} k={Math.min(k, 0.999)} colour={colour} size={16} />);
      // A failed request bursts at the dead server.
      if (toOldOff && k >= 1 && k < 1.25) {
        const b = (k - 1) / 0.25;
        dots.push(
          <div
            key={`x${side}${idx}`}
            style={{ position: "absolute", left: OLD_X - 20 - 14 * b, top: SRV_TOP - 28 - 14 * b, width: 40 + 28 * b, height: 40 + 28 * b, borderRadius: "50%", border: `3px solid ${ACCENT}`, opacity: 1 - b }}
          />,
        );
      }
    }
  }

  // Which customers are failing right now: A's, while the old server is off and the note is stale.
  const aFailing = ra.ip === OLD && on === 0 ? 1 : 0;
  const aOk = ra.ip === NEW || (on === 1 && t >= FORWARD + TRIP) ? 1 : 0;

  // The one question A asked our DNS, replayed while he says it.
  const ask = interpolate(t, [ASK_AT, ASK_AT + 1.0], [0, 1], EASE);
  const answer = interpolate(t, [ASK_AT + 1.0, ASK_AT + 2.0], [0, 1], EASE);
  const noteIn = pop(t, B.writes - 0.1, 0.4);
  const showNoteA = t < S(4) || t >= B.writes - 0.1;

  return (
    <>
      {/* The route lines, quiet. */}
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: flow * (1 - big) }}>
        {[A_X, B_X].map((px) => (
          <line key={px} x1={px} y1={PROV_TOP + PROV_H} x2={px === A_X ? (ra.ip === OLD ? OLD_X : NEW_X) : NEW_X} y2={SRV_TOP - 8} stroke="#2C2F38" strokeWidth={3} strokeDasharray="4 10" />
        ))}
        {forwarding > 0 ? (
          <path d={`M ${OLD_X + 150} ${SRV_TOP + 76} C ${OLD_X + 230} ${SRV_TOP + 30}, ${NEW_X - 230} ${SRV_TOP + 30}, ${NEW_X - 150} ${SRV_TOP + 76}`} stroke={INK} strokeWidth={4} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - forwarding} />
        ) : null}
      </svg>
      <div style={{ opacity: 1 - big }}>
        {DEVICES.map((d) => (
          <div key={d.x} style={{ opacity: d.side === "B" ? 1 - 0.7 * dim : 1 }}>
            <Device x={d.x} failed={d.side === "A" ? aFailing : 0} ok={d.side === "A" ? aOk : 1} />
          </div>
        ))}
        {dots}
        <Provider x={A_X} name={rightWay ? "provider A" : "provider A · asked yesterday"} dim={0}>
          {showNoteA ? <Note ip={ra.ip} timer={ra.timer} stale={ra.stale} glow={rise(t, B.stillSays - 0.1, 0.3) * (1 - rise(t, S(9) + 1, 0.4))} scale={t < S(4) ? 1 : 0.6 + 0.4 * noteIn} /> : null}
        </Provider>
        <Provider x={B_X} name={rightWay ? "provider B" : "provider B · asked today"} dim={dim}>
          {rightWay ? <Note ip={ra.ip} timer={ra.timer} stale={ra.stale} glow={0} /> : <Note ip={NEW} timer={`${n(lab.moved.nameserver.ttl)} s`} stale={false} glow={0} />}
        </Provider>
        {/* Our DNS. */}
        <div
          style={{
            position: "absolute",
            left: 540 - 180,
            top: DNS_Y,
            width: 360,
            height: DNS_H,
            borderRadius: 20,
            background: PANEL,
            border: `2px solid ${rise(t, MOVED - 0.1, 0.3) * (1 - rise(t, MOVED + 1.2, 0.4)) > 0.5 || rise(t, TTL_LOWERED, 0.3) * (1 - rise(t, TTL_LOWERED + 1.4, 0.4)) > 0.5 ? INK : EDGE}`,
            ...MONO,
            textAlign: "center",
          }}
        >
          <div style={{ fontSize: 25, color: DIM, marginTop: 12 }}>our DNS</div>
          <div style={{ fontSize: 38, fontWeight: 700, color: INK, whiteSpace: "nowrap" }}>{rec.ip}</div>
          <div style={{ fontSize: 32, color: INK, whiteSpace: "nowrap" }}>TTL {n(rec.ttl)}</div>
        </div>
        <Server x={OLD_X} on={on} dead={aFailing && !rightWay ? 1 : 0} label={`old · ${OLD}${on ? "" : " · off"}`} />
        <Server x={NEW_X} on={1} dead={0} label={`new · ${NEW}`} />
        {/* The one question and its answer: A to our DNS and back. */}
        {ask > 0 && ask < 1 ? <Dot pts={[[A_X, PROV_TOP + PROV_H], [540, DNS_Y]]} k={ask} colour={INK} size={22} /> : null}
        {answer > 0 && answer < 1 ? <Dot pts={[[540, DNS_Y], [A_X, PROV_TOP + PROV_H]]} k={answer} colour={ACCENT} size={22} /> : null}
        {dim > 0.05 ? (
          <div style={{ position: "absolute", left: A_X - PROV_W / 2, top: PROV_TOP + PROV_H + 12, width: PROV_W, textAlign: "center", ...MONO, fontSize: 24, color: DIM, opacity: dim * rise(t, B.writes + 1.6, 0.4), whiteSpace: "nowrap" }}>
            asked our DNS: {lab.third.nameserver_asked} time
          </div>
        ) : null}
        {/* Too late: the new TTL stops at our DNS. */}
        {t >= TTL_LOWERED && t < OLD_ON ? (
          <div
            style={{
              position: "absolute",
              left: 540 - 60,
              top: lerp(DNS_Y - 46, PROV_TOP + PROV_H + 4, interpolate(t, [B.late - 0.1, B.late + 0.5], [0, 0.6], EASE)),
              width: 120,
              textAlign: "center",
              ...MONO,
              fontSize: 30,
              fontWeight: 800,
              color: INK,
              opacity: rise(t, B.late - 0.1, 0.2) * (1 - rise(t, B.late + 0.7, 0.4)),
            }}
          >
            TTL 60
          </div>
        ) : null}
      </div>
      {/* The day the old answer is kept, big in the middle. */}
      {big > 0.01 ? (
        <div style={{ position: "absolute", left: 96, width: 888, top: 560, textAlign: "center", opacity: big }}>
          <div style={{ display: "inline-block" }}>
            <Note ip={OLD} timer={`${n(lab.first.ttl)} s`} stale glow={0} scale={1.35} />
          </div>
          <div style={{ marginTop: 90, fontSize: 120, fontWeight: 800, letterSpacing: "-0.05em", color: ACCENT, opacity: rise(t, B.day5 - 0.2, 0.4) }}>= 24 hours</div>
          <div style={{ ...MONO, fontSize: 28, color: DIM, opacity: rise(t, B.day5 + 0.2, 0.4) }}>86,400 ÷ 3,600</div>
        </div>
      ) : null}
      {/* The right way: TTL 60 the day before, then the note turns a minute after the move. */}
      {rightWay ? (
        <div style={{ position: "absolute", left: A_X - PROV_W / 2, top: PROV_TOP + PROV_H + 12, width: PROV_W, textAlign: "center", ...MONO, fontSize: 26, fontWeight: 700, color: INK, opacity: rise(t, B.forgotten - 0.2, 0.4), whiteSpace: "nowrap" }}>
          {`${Math.round(lab.right_order.a_minute_later.t - lab.right_order.just_after_move.t)} s after the move`}
        </div>
      ) : null}
    </>
  );
};

export const Head: React.FC<{ t: number }> = ({ t }) => {
  const stages: Array<[number, ReactNode]> = [
    [0, <>Half can't reach us</>],
    [B.n86400 - 0.3, <>Saved for a day</>],
    [TTL_LOWERED, <>TTL 60, now?</>],
    [OLD_ON - 0.2, <>Old server back on</>],
    [RIGHT_WAY, <>TTL 60 first, then move</>],
  ];
  const i = stages.reduce((k, [at], j) => (t >= at ? j : k), 0);
  const [at, text] = stages[i];
  const k = i ? rise(t, at, 0.4) : 1;
  return (
    <div
      style={{
        position: "absolute",
        top: 248,
        left: 96,
        width: 888,
        fontSize: i === 4 ? 76 : 88,
        fontWeight: 800,
        letterSpacing: "-0.05em",
        lineHeight: 1,
        whiteSpace: "nowrap",
        color: INK,
        opacity: k,
        transform: `translateY(${(1 - k) * 14}px)`,
      }}
    >
      {text}
    </div>
  );
};
