import type { CSSProperties, ReactNode } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import run from "../../../curriculum/vertical/73-banned-orders/runs/subquery-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT as ORANGE } from "../../shared/vertical/palette";
import { clamp, FPS } from "../../shared/video/timing";
import { STEMS, wordAt } from "./lines";

/**
 * Tara's wall screen, rendered as a texture for the Blender film
 * (`scripts/blender/banned-orders/film.py` maps frame n of this onto the
 * screen at frame n of the film). 2940 x 1560 is the screen's 1.96 x 1.04 m
 * at 1500 px a metre.
 *
 * Left: her psql session on the shop database. Right: what the line is about,
 * the banned_users table, the cleanup job, the hint. Every Postgres result on
 * it is from `runs/subquery-01.json`: the DELETE counts, the plan, the error
 * and the hint.
 *
 * Orange is the borrowed column and what it does: the subquery's `user_id`,
 * the plan line that shows where it comes from, every DELETE 1000000 and the
 * hint that would bring it back.
 */
export const SCREEN_W = 2940;
export const SCREEN_H = 1560;
export const SCREEN_END = STEMS[13].endS + 1.6;
export const SCREEN_FRAMES = Math.floor(SCREEN_END * FPS);

const S = (n: number) => STEMS[n - 1].startS;
const E = (n: number) => STEMS[n - 1].endS;

// Beats, in seconds, from the voice ----------------------------------------------
export const BEATS = {
  result: 0.45,
  million: wordAt("million", 0),
  begin2: wordAt("begin", S(2)),
  table: wordAt("table", S(3)),
  column: wordAt("column", S(3)),
  borrows: wordAt("borrows", S(4)),
  outer: wordAt("outer", S(4)),
  itself: wordAt("itself", S(5)),
  plan: wordAt("plan", S(6)),
  reading: wordAt("reading", S(6)),
  nightly: wordAt("nightly", S(7)),
  two: wordAt("two", S(7)),
  begin7: wordAt("begin", S(7)),
  march: wordAt("march", S(8)),
  nobody: wordAt("nobody", S(9)),
  empty: wordAt("empty", S(9)),
  tonight: wordAt("tonight", S(9)),
  fix: wordAt("fix", S(10)),
  front: wordAt("front", S(10)),
  error: wordAt("error", S(11)),
  hint: wordAt("hint", S(11)),
  ouser: wordAt("o.user_id", S(11)),
  dont: wordAt("don't", S(12)),
  same: wordAt("same", S(12)),
  want: wordAt("want", S(12)),
  bid: wordAt("b.id", S(12)),
  n240: wordAt("240", S(13)),
  committed: wordAt("committed", S(13)),
  run14: wordAt("run", S(14)),
  own: wordAt("own", S(14)),
  fails: wordAt("fails", S(14)),
  borrowing: wordAt("borrowing", S(14)),
};
const B = BEATS;

// What she types, and when. The film presses her paws in the same windows.
const T = {
  explain: [S(6) + 0.05, S(6) + 0.6] as const,
  rollback1: [S(10) + 0.1, S(10) + 0.55] as const,
  begin1: [S(10) + 0.85, S(10) + 1.1] as const,
  alias: [S(10) + 1.3, E(10) - 0.1] as const,
  rollback2: [B.same - 0.05, B.same + 0.35] as const,
  begin2: [B.same + 0.5, B.same + 0.7] as const,
  fixId: [B.bid - 0.25, B.bid + 0.1] as const,
  commit: [B.committed - 0.55, B.committed - 0.15] as const,
  alone: [B.run14, B.own + 0.1] as const,
};
const OUT = {
  rollback1: T.rollback1[1] + 0.1,
  begin1: T.begin1[1] + 0.05,
  aliasError: E(10) + 0.05,
  rollback2: T.rollback2[1] + 0.08,
  begin2: T.begin2[1] + 0.05,
  delete240: S(13) - 0.15,
  commit: B.committed - 0.05,
  aloneError: B.fails - 0.15,
};
export const TYPING_WINDOWS: Array<readonly [number, number]> =
  Object.values(T);
/** Each time she presses Enter. */
export const SENDS = [
  T.explain[1],
  T.rollback1[1],
  T.begin1[1],
  T.alias[1],
  T.rollback2[1],
  T.begin2[1],
  T.fixId[1],
  T.commit[1],
  T.alone[1],
];
/** When the orders come back after the first ROLLBACK, and when 240 go. */
export const ROLLBACK_AT = OUT.rollback1;
export const DELETE_240_AT = OUT.delete240;

// Colours ----------------------------------------------------------------------
const INK = "#F2F2F4";
const DIM = "#8B8B93";
const FAINT = "#55555D";
const LINE = "#25262C";
const PANE = "#0E0F13";
const HEAD = "#15161C";

const fade = (t: number, a: number, len = 0.2) =>
  interpolate(t, [a, a + len], [0, 1], clamp);
const pulse = (t: number, a: number, len = 0.6) =>
  t < a || t > a + len ? 0 : Math.sin((Math.PI * (t - a)) / len);
const typed = (text: string, [a, b]: readonly [number, number], t: number) =>
  text.slice(
    0,
    Math.round(text.length * interpolate(t, [a, b], [0, 1], clamp)),
  );

/** Up-arrow brings back the failed line; she deletes user_id and types id. */
const edit = (t: number) => {
  const [a, b] = T.fixId;
  const p = interpolate(t, [a, b], [0, 1], clamp);
  if (p < 0.6) return "b." + "user_id".slice(0, Math.round(7 * (1 - p / 0.6)));
  return "b." + "id".slice(0, Math.round(2 * ((p - 0.6) / 0.4)));
};

const MONO: CSSProperties = { fontFamily: theme.monoFamily };
const SIZE = 42;

const Hot: React.FC<{ children: ReactNode; t: number; at: number }> = ({
  children,
  t,
  at,
}) => {
  const k = fade(t, at, 0.25);
  const glow = pulse(t, at, 0.9);
  return (
    <span
      style={{
        color: k > 0.5 ? ORANGE : INK,
        fontWeight: k > 0.5 ? 700 : 400,
        textShadow: glow
          ? `0 0 ${26 * glow}px rgba(255,122,51,${0.85 * glow})`
          : undefined,
      }}
    >
      {children}
    </span>
  );
};

const Cursor: React.FC<{ t: number }> = ({ t }) => (
  <span
    style={{
      display: "inline-block",
      width: 24,
      height: SIZE * 0.95,
      marginLeft: 2,
      verticalAlign: "-0.12em",
      background: INK,
      opacity: Math.floor(t * 2.2) % 2 === 0 ? 0.9 : 0,
    }}
  />
);

// Left: the psql session -------------------------------------------------------
type Row = { at: number; node: ReactNode; big?: number; key: string };

const P = (prompt: string) => <span style={{ color: DIM }}>{prompt}</span>;

const planLines = (run.plan as string[]).filter((l) => !l.startsWith("Time:"));

const session = (t: number): Row[] => {
  const sub = (
    <>
      {P("shop-*#  ")}(SELECT{" "}
      <span
        style={{
          display: "inline-block",
          overflow: "hidden",
          verticalAlign: "bottom",
          whiteSpace: "pre",
          width: `${7 * interpolate(t, [B.borrows - 0.05, B.borrows + 0.45], [0, 1], clamp)}ch`,
        }}
      >
        <Hot t={t} at={B.borrows - 0.05}>
          orders.
        </Hot>
      </span>
      <Hot t={t} at={B.column - 0.15}>
        user_id
      </Hot>{" "}
      FROM banned_users);
    </>
  );

  if (t < S(6)) {
    return [
      { key: "a1", at: -1, node: <>{P("shop=# ")}BEGIN;</> },
      { key: "a2", at: -1, node: "BEGIN" },
      { key: "a3", at: -1, node: <>{P("shop=*# ")}DELETE FROM orders</> },
      { key: "a4", at: -1, node: <>{P("shop-*#  ")}WHERE user_id IN</> },
      { key: "a5", at: -1, node: sub },
      {
        key: "a6",
        at: B.result,
        big: 2.6,
        node: (
          <Hot t={t} at={B.result}>
            DELETE {run.banned.result.split(" ")[1]}
          </Hot>
        ),
      },
      {
        key: "a7",
        at: B.result + 0.1,
        node: (
          <>
            {P("shop=*# ")}
            <Cursor t={t} />
          </>
        ),
      },
    ];
  }

  if (t < S(10)) {
    return [
      {
        key: "b1",
        at: S(6),
        node: (
          <>
            {P("shop=*# ")}
            {typed("EXPLAIN VERBOSE ", T.explain, t)}
            DELETE FROM orders
          </>
        ),
      },
      { key: "b2", at: S(6), node: <>{P("shop-*#  ")}WHERE user_id IN</> },
      {
        key: "b3",
        at: S(6),
        node: <>{P("shop-*#  ")}(SELECT user_id FROM banned_users);</>,
      },
      ...planLines.map((line, i) => {
        const key = line.trim() === "Output: orders.user_id";
        return {
          key: `p${i}`,
          at: T.explain[1] + 0.12 + 0.05 * i,
          big: key ? 1.3 : undefined,
          node: key ? (
            <span style={{ whiteSpace: "pre" }}>
              {line.replace("Output: orders.user_id", "")}
              <Hot t={t} at={B.reading - 0.1}>
                Output: orders.user_id
              </Hot>
            </span>
          ) : (
            <span
              style={{
                whiteSpace: "pre",
                color: line.includes("banned_users") ? INK : DIM,
              }}
            >
              {line}
            </span>
          ),
        };
      }),
      {
        key: "b9",
        at: T.explain[1] + 0.6,
        node: (
          <>
            {P("shop=*# ")}
            <Cursor t={t} />
          </>
        ),
      },
    ];
  }

  const failed = t >= OUT.aliasError && t < OUT.rollback2;
  const rows: Row[] = [
    {
      key: "c1",
      at: S(10),
      node: (
        <>
          {P("shop=*# ")}
          {typed("ROLLBACK;", T.rollback1, t)}
        </>
      ),
    },
    { key: "c2", at: OUT.rollback1, node: "ROLLBACK" },
    {
      key: "c3",
      at: T.begin1[0],
      node: (
        <>
          {P("shop=# ")}
          {typed("BEGIN;", T.begin1, t)}
        </>
      ),
    },
    { key: "c4", at: OUT.begin1, node: "BEGIN" },
  ];
  const [a, b] = T.alias;
  const third = (b - a) / 3;
  rows.push(
    {
      key: "c5",
      at: a,
      node: (
        <>
          {P("shop=*# ")}
          {typed("DELETE FROM orders o", [a, a + third], t)}
        </>
      ),
    },
    {
      key: "c6",
      at: a + third,
      node: (
        <>
          {P("shop-*#  ")}
          {typed("WHERE o.user_id IN", [a + third, a + 2 * third], t)}
        </>
      ),
    },
    {
      key: "c7",
      at: a + 2 * third,
      node: (
        <>
          {P("shop-*#  ")}
          {typed(
            "(SELECT b.user_id FROM banned_users b);",
            [a + 2 * third, b],
            t,
          )}
        </>
      ),
    },
  );
  const [head, hint] = run.qualified_wrong.error
    .split("\n")
    .filter((l) => !l.startsWith("LINE") && !/^\s*\^/.test(l));
  const hintText = hint.replace('"o.user_id".', "");
  rows.push(
    {
      key: "c8",
      at: OUT.aliasError,
      node: <span style={{ fontWeight: 700 }}>{head}</span>,
    },
    {
      key: "c9",
      at: OUT.aliasError,
      node: (
        <span style={{ whiteSpace: "pre-wrap" }}>
          {hintText}
          <Hot t={t} at={B.ouser - 0.1}>
            "o.user_id"
          </Hot>
          .
        </span>
      ),
    },
  );
  if (t >= B.same - 0.1) {
    rows.push(
      {
        key: "d1",
        at: T.rollback2[0],
        node: (
          <>
            {P("shop=!# ")}
            {typed("ROLLBACK;", T.rollback2, t)}
          </>
        ),
      },
      { key: "d2", at: OUT.rollback2, node: "ROLLBACK" },
      {
        key: "d3",
        at: T.begin2[0],
        node: (
          <>
            {P("shop=# ")}
            {typed("BEGIN;", T.begin2, t)}
          </>
        ),
      },
      { key: "d4", at: OUT.begin2, node: "BEGIN" },
      {
        key: "d5",
        at: OUT.begin2 + 0.1,
        node: <>{P("shop=*# ")}DELETE FROM orders o</>,
      },
      {
        key: "d6",
        at: OUT.begin2 + 0.1,
        node: <>{P("shop-*#  ")}WHERE o.user_id IN</>,
      },
      {
        key: "d7",
        at: OUT.begin2 + 0.1,
        node: (
          <>
            {P("shop-*#  ")}(SELECT{" "}
            <span style={{ fontWeight: 700 }}>{edit(t)}</span> FROM banned_users
            b);
          </>
        ),
      },
      {
        key: "d8",
        at: OUT.delete240,
        big: 2.0,
        node: (
          <span style={{ fontWeight: 700 }}>{run.qualified_right.result}</span>
        ),
      },
      {
        key: "d9",
        at: T.commit[0],
        node: (
          <>
            {P("shop=*# ")}
            {typed("COMMIT;", T.commit, t)}
          </>
        ),
      },
      { key: "d10", at: OUT.commit, node: "COMMIT" },
      {
        key: "e1",
        at: T.alone[0],
        node: (
          <>
            {P("shop=# ")}
            {typed(run.alone.query, T.alone, t)}
          </>
        ),
      },
      {
        key: "e2",
        at: OUT.aloneError,
        big: 1.15,
        node: (
          <span style={{ fontWeight: 700 }}>
            {run.alone.error.split("\n")[0]}
          </span>
        ),
      },
    );
  }
  const lastAt = Math.max(...rows.filter((r) => r.at <= t).map((r) => r.at));
  const busy =
    TYPING_WINDOWS.some(([x, y]) => t >= x && t < y) ||
    // The recalled line waits for her edit before it is sent.
    (t >= OUT.begin2 + 0.1 && t < T.fixId[1]);
  if (!busy && t > lastAt + 0.08) {
    rows.push({
      key: "cur",
      at: lastAt + 0.08,
      node: (
        <>
          {P(
            failed
              ? "shop=!# "
              : t >= OUT.commit ||
                  (t >= OUT.rollback1 && t < OUT.begin1) ||
                  (t >= OUT.rollback2 && t < OUT.begin2)
                ? "shop=# "
                : "shop=*# ",
          )}
          <Cursor t={t} />
        </>
      ),
    });
  }
  return rows;
};

const Pane: React.FC<{
  left: number;
  title: ReactNode;
  children: ReactNode;
  justify?: "flex-start" | "flex-end";
}> = ({ left, title, children, justify = "flex-end" }) => (
  <div
    style={{
      position: "absolute",
      left,
      top: 40,
      width: 1410,
      height: 1480,
      borderRadius: 36,
      background: PANE,
      border: `2px solid ${LINE}`,
      overflow: "hidden",
    }}
  >
    <div
      style={{
        height: 96,
        display: "flex",
        alignItems: "center",
        gap: 16,
        padding: "0 40px",
        background: HEAD,
        borderBottom: `2px solid ${LINE}`,
        ...MONO,
        fontSize: 34,
        color: DIM,
      }}
    >
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          style={{
            width: 22,
            height: 22,
            borderRadius: 11,
            background: "#34353D",
          }}
        />
      ))}
      <span style={{ marginLeft: 20 }}>{title}</span>
    </div>
    <div
      style={{
        position: "absolute",
        top: 120,
        bottom: 40,
        left: 52,
        right: 40,
        display: "flex",
        flexDirection: "column",
        justifyContent: justify,
        overflow: "hidden",
        ...MONO,
        fontSize: SIZE,
        lineHeight: 1.42,
        color: INK,
      }}
    >
      {children}
    </div>
  </div>
);

const Session: React.FC<{ t: number }> = ({ t }) => {
  const rows = session(t).filter((r) => r.at <= t);
  // A cleared terminal fills from the top and scrolls once it is full.
  const height = rows.reduce(
    (h, r) =>
      h + (r.big ? SIZE * r.big * 1.15 + (r.big > 1.5 ? 20 : 0) : SIZE * 1.42),
    0,
  );
  return (
    <Pane
      left={40}
      title="psql  shop  tara@prod  21:47"
      justify={height > 1300 ? "flex-end" : "flex-start"}
    >
      {rows.map((r) => (
        <div
          key={r.key}
          style={{
            fontSize: r.big ? SIZE * r.big : undefined,
            lineHeight: r.big ? 1.15 : undefined,
            margin: r.big && r.big > 1.5 ? "10px 0" : undefined,
            whiteSpace: "pre-wrap",
          }}
        >
          {r.node}
        </div>
      ))}
    </Pane>
  );
};

// Right: what the line is about ------------------------------------------------
const Note: React.FC<{ children: ReactNode; style?: CSSProperties }> = ({
  children,
  style,
}) => (
  <div style={{ color: DIM, fontSize: 34, marginTop: 18, ...style }}>
    {children}
  </div>
);

const BannedTable: React.FC<{ t: number }> = ({ t }) => {
  const hl = fade(t, B.column - 0.15, 0.25);
  const ids = run.conditions.banned_ids as number[];
  return (
    <>
      <div>{P("shop=# ")}SELECT * FROM banned_users;</div>
      <div
        style={{
          display: "inline-block",
          whiteSpace: "pre",
          marginTop: 6,
          padding: "0 10px",
          borderRadius: 10,
          outline: `${4 * hl}px solid ${ORANGE}`,
          color: hl > 0.5 ? ORANGE : INK,
          fontWeight: 700,
          alignSelf: "flex-start",
        }}
      >
        {"  id   | reason"}
      </div>
      <div style={{ whiteSpace: "pre", color: FAINT }}>
        {"-------+------------------"}
      </div>
      {ids.map((id) => (
        <div key={id} style={{ whiteSpace: "pre", lineHeight: 1.28 }}>
          {`${String(id).padStart(6)} | chargeback fraud`}
        </div>
      ))}
      <div style={{ color: DIM }}>({ids.length} rows)</div>
      <Note style={{ opacity: hl }}>no user_id column</Note>
    </>
  );
};

const userOf = (order: number) => (order % run.conditions.users) + 1;

const EveryOrder: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ color: DIM, whiteSpace: "pre" }}>
      {"order  user_id  IN (subquery)"}
    </div>
    <div style={{ whiteSpace: "pre", color: FAINT }}>
      {"-----  -------  --------------------"}
    </div>
    {[1, 2, 3].map((o, i) => {
      const u = userOf(o);
      return (
        <div
          key={o}
          style={{
            whiteSpace: "pre",
            opacity: fade(t, S(5) + 0.35 + 0.45 * i),
          }}
        >
          {`${String(o).padEnd(5)}  ${String(u).padEnd(7)}  (${u}, ${u}, ${u} ... x${run.conditions.banned})  `}
          <Hot t={t} at={S(5) + 0.45 + 0.45 * i}>
            true
          </Hot>
        </div>
      );
    })}
    <div style={{ opacity: fade(t, B.itself - 0.6), color: DIM }}>...</div>
    <div
      style={{
        opacity: fade(t, B.itself - 0.2),
        marginTop: 30,
        fontSize: 56,
        fontWeight: 700,
      }}
    >
      <Hot t={t} at={B.itself - 0.2}>
        {run.banned.orders_before.toLocaleString("en-US")} of{" "}
        {run.banned.orders_before.toLocaleString("en-US")} true
      </Hot>
    </div>
    <Note style={{ opacity: fade(t, B.itself) }}>
      while banned_users has rows, every order is in a list of its own user_id
    </Note>
  </>
);

const LOG = ["04 Mar", "05 Mar", "06 Mar", null, "22 Nov", "23 Nov", "24 Nov"];

const Cleanup: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ opacity: fade(t, S(7)) }}>{P("$ ")}crontab -l</div>
    <div style={{ opacity: fade(t, B.nightly - 0.2), whiteSpace: "pre" }}>
      {"0 2 * * *  "}
      <Hot t={t} at={B.two - 0.1}>
        psql shop -f cleanup.sql
      </Hot>
    </div>
    <div style={{ opacity: fade(t, B.nightly), marginTop: 26 }}>
      {P("$ ")}cat cleanup.sql
    </div>
    <div style={{ opacity: fade(t, B.nightly + 0.15), whiteSpace: "pre" }}>
      {
        "DELETE FROM orders\n  WHERE user_id IN\n  (SELECT user_id FROM banned_users);"
      }
    </div>
    <Note style={{ opacity: fade(t, B.begin7 - 0.1) }}>
      <Hot t={t} at={B.begin7 - 0.1}>
        no BEGIN: it commits as it runs
      </Hot>
    </Note>
    <div style={{ opacity: fade(t, S(8)), marginTop: 26 }}>
      {P("$ ")}tail cleanup.log
    </div>
    {LOG.map((d, i) => (
      <div
        key={i}
        style={{
          whiteSpace: "pre",
          lineHeight: 1.25,
          opacity: fade(t, B.march - 0.5 + 0.08 * i),
          color: d ? INK : DIM,
        }}
      >
        {d ? `${d} 02:00  ${run.empty.result}` : "   ..."}
      </div>
    ))}
    <div
      style={{
        marginTop: 26,
        opacity: fade(t, B.nobody - 0.1),
        whiteSpace: "pre",
      }}
    >
      {`banned_users until today  0 rows   ${run.empty.result}`}
    </div>
    <div style={{ opacity: fade(t, B.tonight - 0.15), whiteSpace: "pre" }}>
      {`banned_users since 09:12  ${run.conditions.banned} rows  `}
      <Hot t={t} at={B.tonight - 0.15}>
        {run.banned.result}
      </Hot>
    </div>
    <Note style={{ opacity: fade(t, B.tonight + 0.4) }}>
      next run 25 Nov 02:00
    </Note>
  </>
);

const TookTheHint: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ color: DIM }}>if you take the hint:</div>
    <div style={{ whiteSpace: "pre", marginTop: 16 }}>
      {"DELETE FROM orders o\n  WHERE o.user_id IN\n  (SELECT "}
      <Hot t={t} at={B.same - 0.1}>
        o.user_id
      </Hot>
      {" FROM banned_users b);"}
    </div>
    <div
      style={{ fontSize: 100, fontWeight: 700, marginTop: 30, lineHeight: 1.1 }}
    >
      <Hot t={t} at={B.same + 0.1}>
        {run.took_the_hint.result}
      </Hot>
    </div>
    <Note>our run, inside BEGIN, rolled back</Note>
  </>
);

const Fixed: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div>{P("$ ")}cat cleanup.sql</div>
    <div style={{ whiteSpace: "pre", marginTop: 6 }}>
      {"DELETE FROM orders o\n  WHERE o.user_id IN\n  (SELECT "}
      <span style={{ fontWeight: 700 }}>b.id</span>
      {" FROM banned_users b);"}
    </div>
    <Note style={{ opacity: fade(t, B.committed) }}>saved, before 02:00</Note>
  </>
);

type View = { title: string; at: number; body: (t: number) => ReactNode };
const VIEWS: View[] = [
  { title: "banned_users", at: 0, body: (t) => <BannedTable t={t} /> },
  { title: "every order", at: S(5) - 0.05, body: (t) => <EveryOrder t={t} /> },
  {
    title: "the nightly cleanup job",
    at: S(7) - 0.05,
    body: (t) => <Cleanup t={t} />,
  },
  { title: "the hint", at: B.same - 0.15, body: (t) => <TookTheHint t={t} /> },
  { title: "cleanup.sql", at: S(13) - 0.05, body: (t) => <Fixed t={t} /> },
];

const Side: React.FC<{ t: number }> = ({ t }) => {
  const view = [...VIEWS].reverse().find((v) => t >= v.at) ?? VIEWS[0];
  return (
    <Pane left={1490} title={view.title} justify="flex-start">
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          opacity: fade(t, view.at, 0.15),
        }}
      >
        {view.body(t)}
      </div>
    </Pane>
  );
};

/** The panes each view is shown in, for the reel's provenance line and the film's cuts. */
export const VIEW_STARTS = VIEWS.map((v) => v.at);

export const BannedOrdersScreen: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: "#08090D",
        fontFamily: theme.fontFamily,
        overflow: "hidden",
      }}
    >
      <Session t={t} />
      <Side t={t} />
    </div>
  );
};
