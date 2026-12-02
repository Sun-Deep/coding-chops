import type { CSSProperties, ReactNode } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import run from "../../../curriculum/vertical/75-half-price/runs/sale-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT as ORANGE } from "../../shared/vertical/palette";
import { clamp, FPS } from "../../shared/video/timing";
import { STEMS, wordAt } from "./lines";

/**
 * The tablet on Egg and Potato's counter, rendered as a texture for the
 * Blender film (`scripts/blender/half-price/film.py` maps frame n of this onto
 * the screen at frame n of the film). 2944 x 1840 is the screen's 1.84 x 1.15 m
 * at 1600 px a metre.
 *
 * Left: Egg's psql session on the shop database. Right: what the line is
 * about. Every Postgres result on it is from `runs/sale-01.json`.
 *
 * Orange is a price the UPDATE halved and what halved it: UPDATE 2250, the
 * brackets Postgres reads, the halved prices, the money the orders lost.
 */
export const SCREEN_W = 2944;
export const SCREEN_H = 1840;
export const SCREEN_END = STEMS[11].endS + 1.6;
export const SCREEN_FRAMES = Math.floor(SCREEN_END * FPS);

const S = (n: number) => STEMS[n - 1].startS;

// Beats, in seconds, from the voice ----------------------------------------------
export const BEATS = {
  result: 0.45,
  category: wordAt("category", S(3)),
  or3: wordAt("or", S(3) + 1.0),
  and3: wordAt("and", S(3) + 2.5),
  and4: wordAt("and", S(4)),
  or4: wordAt("or", S(4)),
  multiply: wordAt("multiply", S(4)),
  add: wordAt("add", S(4)),
  so4: wordAt("so", S(4) + 4),
  every4: wordAt("every", S(4) + 5),
  nikebags4: wordAt("nike", S(4) + 6.5),
  changed5: wordAt("changed", S(5)),
  people: wordAt("people", S(5)),
  ill: wordAt("i'll", S(5)),
  dont: wordAt("don't", S(6)),
  already6: wordAt("already", S(6)),
  halves: wordAt("halves", S(6)),
  n130: wordAt("130", S(7)),
  n3250: wordAt("3250", S(7)),
  put: wordAt("put", S(8)),
  backup: wordAt("backup", S(8)),
  back9: wordAt("back", S(9)),
  changed9: wordAt("changed", S(9)),
  n360: wordAt("360", S(9)),
  n41: wordAt("41", S(10)),
  keep: wordAt("keep", S(11)),
  losing: wordAt("losing", S(11)),
  good: wordAt("good", S(12)),
  where12: wordAt("anywhere", S(12)),
  brackets12: wordAt("brackets", S(12)),
};
const B = BEATS;

// What she types, and when. The film presses her mitts in the same windows.
const T = {
  again1: [B.ill + 0.07, B.ill + 0.67] as const,
  again2: [B.ill + 0.77, B.dont - 0.06] as const,
  restore: [B.put + 0.62, B.put + 4.62] as const,
  sale: [B.put + 5.02, B.changed9 - 0.43] as const,
};
const OUT = {
  cancel: B.put + 0.12,
  clear: B.put + 0.42,
  restore: T.restore[1] + 0.1,
  sale: T.sale[1] + 0.1,
};
export const TYPING_WINDOWS: Array<readonly [number, number]> = [
  T.again1,
  T.again2,
  [OUT.cancel - 0.12, OUT.cancel + 0.05],
  [OUT.clear - 0.1, OUT.clear + 0.05],
  T.restore,
  T.sale,
];
/** Each time she presses Enter: the first line she retypes, then each run. */
export const SENDS = [T.again1[1], T.restore[1], T.sale[1]];
/** When the restore puts every tag back, and when the sale turns the Nike ones. */
export const RESTORE_AT = OUT.restore;
export const SALE_AT = OUT.sale;

/** Every order placed at half price, one every 0.45 s from when she says people are buying. */
export const ORDER_TIMES = run.orders.list.map((_, i) => B.people + 0.1 + 0.45 * i);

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

const MONO: CSSProperties = { fontFamily: theme.monoFamily, fontVariantLigatures: "none" };
const SIZE = 64;

const Hot: React.FC<{ children: ReactNode; t: number; at: number; until?: number }> = ({
  children,
  t,
  at,
  until = 1e9,
}) => {
  const k = fade(t, at, 0.25) * (1 - fade(t, until, 0.25));
  const glow = pulse(t, at, 0.9);
  return (
    <span
      style={{
        color: k > 0.5 ? ORANGE : "inherit",
        fontWeight: k > 0.5 ? 700 : undefined,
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
      width: 28,
      height: SIZE * 0.95,
      marginLeft: 2,
      verticalAlign: "-0.12em",
      background: INK,
      opacity: Math.floor(t * 2.2) % 2 === 0 ? 0.9 : 0,
    }}
  />
);

const P = (prompt: string) => <span style={{ color: DIM }}>{prompt}</span>;

/** The light band under the line she is reading out. */
const Band: React.FC<{ t: number; from: number; to: number; children: ReactNode }> = ({
  t,
  from,
  to,
  children,
}) => {
  const k = fade(t, from - 0.1, 0.15) * (1 - fade(t, to - 0.1, 0.15));
  return (
    <span
      style={{
        background: `rgba(255,255,255,${0.13 * k})`,
        borderRadius: 10,
        padding: "0 8px",
        margin: "0 -8px",
      }}
    >
      {children}
    </span>
  );
};

/** A bracket Postgres puts in, which she never typed. */
const Ghost: React.FC<{ t: number; ch: string }> = ({ t, ch }) => {
  const k = fade(t, B.so4 - 0.1, 0.3);
  return (
    <span
      style={{
        display: "inline-block",
        overflow: "hidden",
        verticalAlign: "bottom",
        width: `${k}ch`,
        color: ORANGE,
        fontWeight: 700,
      }}
    >
      {ch}
    </span>
  );
};

// Left: the psql session -------------------------------------------------------
type Row = { at: number; node: ReactNode; big?: number; key: string };

const session = (t: number): Row[] => {
  if (t < OUT.clear) {
    const group = (k: ReactNode) => (
      <Hot t={t} at={B.nikebags4 - 0.05}>
        {k}
      </Hot>
    );
    const bold = (word: string, at: number) => (
      <span style={{ fontWeight: t >= at - 0.05 ? 700 : 400 }}>{word}</span>
    );
    const rows: Row[] = [
      { key: "a1", at: -1, node: <>{P("shop=# ")}UPDATE products</> },
      { key: "a2", at: -1, node: <>{P("shop-#  ")}SET price = price * 0.5</> },
      {
        key: "a3",
        at: -1,
        node: (
          <>
            {P("shop-#  ")}
            <Band t={t} from={B.category} to={B.or3}>
              WHERE{" "}
              <Hot t={t} at={B.every4 - 0.05}>
                category = 'shoes'
              </Hot>
            </Band>
          </>
        ),
      },
      {
        key: "a4",
        at: -1,
        node: (
          <>
            {P("shop-#  ")}
            <Band t={t} from={B.or3} to={B.and3}>
              {bold("OR", B.or4)} <Ghost t={t} ch="(" />
              {group("category = 'bags'")}
            </Band>
          </>
        ),
      },
      {
        key: "a5",
        at: -1,
        node: (
          <>
            {P("shop-#  ")}
            <Band t={t} from={B.and3} to={S(3) + 6.0}>
              {group(<>{bold("AND", B.and4)} brand = 'Nike'</>)}
              <Ghost t={t} ch=")" />;
            </Band>
          </>
        ),
      },
      {
        key: "a6",
        at: B.result,
        big: 2.3,
        node: (
          <Hot t={t} at={B.result}>
            {run.wrong.result}
          </Hot>
        ),
      },
    ];
    // She starts the same UPDATE again, and stops when he says don't.
    const cursorHere = (on: boolean) => (on ? <Cursor t={t} /> : null);
    if (t < T.again1[0]) {
      rows.push({ key: "c0", at: B.result + 0.1, node: <>{P("shop=# ")}<Cursor t={t} /></> });
    } else {
      rows.push({
        key: "c1",
        at: T.again1[0],
        node: (
          <>
            {P("shop=# ")}
            {typed("UPDATE products", T.again1, t)}
            {cursorHere(t < T.again2[0])}
          </>
        ),
      });
      if (t >= T.again2[0]) {
        rows.push({
          key: "c2",
          at: T.again2[0],
          node: (
            <>
              {P("shop-#  ")}
              {typed("SET price = price * 0.5", T.again2, t)}
              {t >= OUT.cancel ? "^C" : <Cursor t={t} />}
            </>
          ),
        });
      }
      if (t >= OUT.cancel) {
        rows.push({ key: "c3", at: OUT.cancel, node: <>{P("shop=# ")}<Cursor t={t} /></> });
      }
    }
    return rows;
  }

  // Cleared: the restore, then the sale with brackets.
  const lines = (text: string[], [a, b]: readonly [number, number], first: string): Row[] => {
    const total = text.reduce((n, l) => n + l.length, 0);
    let done = a;
    return text.map((l, i) => {
      const len = ((b - a) * l.length) / total;
      const span = [done, done + len] as const;
      done += len;
      return {
        key: `${first}${i}`,
        at: span[0],
        node: (
          <>
            {P(i === 0 ? "shop=# " : "shop-#  ")}
            {typed(l, span, t)}
          </>
        ),
      };
    });
  };
  const restore = ["UPDATE products p", "SET price = b.price", "FROM products_backup b", "WHERE p.id = b.id", "AND p.price <> b.price;"];
  const sale = ["UPDATE products", "SET price = price * 0.5", "WHERE (category = 'shoes'", "OR category = 'bags')", "AND brand = 'Nike';"];
  const rows: Row[] = [
    ...lines(restore, T.restore, "r"),
    { key: "r9", at: OUT.restore, big: 1.6, node: <span style={{ fontWeight: 700 }}>{run.restore.result}</span> },
    ...lines(sale, T.sale, "s"),
    {
      key: "s9",
      at: OUT.sale,
      big: 2.3,
      node: (
        <Hot t={t} at={OUT.sale}>
          {run.right.result}
        </Hot>
      ),
    },
  ].filter((r) => r.at <= t + 0.001 || r.key === "r0");
  const typing = (t >= T.restore[0] && t < T.restore[1]) || (t >= T.sale[0] && t < T.sale[1]);
  if (!typing) {
    const lastAt = Math.max(OUT.clear, ...rows.filter((r) => r.at <= t).map((r) => r.at));
    rows.push({
      key: "cur2",
      at: lastAt + 0.08,
      node: (
        <>
          {P("shop=# ")}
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
  size?: number;
}> = ({ left, title, children, size = SIZE }) => (
  <div
    style={{
      position: "absolute",
      left,
      top: 40,
      width: 1412,
      height: 1760,
      borderRadius: 40,
      background: PANE,
      border: `2px solid ${LINE}`,
      overflow: "hidden",
    }}
  >
    <div
      style={{
        height: 104,
        display: "flex",
        alignItems: "center",
        gap: 16,
        padding: "0 44px",
        background: HEAD,
        borderBottom: `2px solid ${LINE}`,
        ...MONO,
        fontSize: 40,
        color: DIM,
      }}
    >
      {[0, 1, 2].map((i) => (
        <span key={i} style={{ width: 24, height: 24, borderRadius: 12, background: "#34353D" }} />
      ))}
      <span style={{ marginLeft: 20 }}>{title}</span>
    </div>
    <div
      style={{
        position: "absolute",
        top: 136,
        bottom: 44,
        left: 56,
        right: 44,
        display: "flex",
        flexDirection: "column",
        justifyContent: "flex-start",
        overflow: "hidden",
        ...MONO,
        fontSize: size,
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
  return (
    <Pane left={40} title="psql  shop  egg  Fri 06:02">
      {rows.map((r) => (
        <div
          key={r.key}
          style={{
            fontSize: r.big ? SIZE * r.big : undefined,
            lineHeight: r.big ? 1.15 : undefined,
            margin: r.big ? "14px 0" : undefined,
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
const R = 60;
const Note: React.FC<{ children: ReactNode; style?: CSSProperties }> = ({ children, style }) => (
  <div style={{ color: DIM, fontSize: 44, marginTop: 24, ...style }}>{children}</div>
);
const money = (v: string | number) =>
  `$${Number(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const n = (v: number) => v.toLocaleString("en-US");
const pad = (s: string, w: number) => s.padEnd(w);
const lpad = (s: string, w: number) => s.padStart(w);

const PriceNow: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ whiteSpace: "pre", color: DIM }}>{`${pad("", 16)}${lpad("was", 8)}${lpad("now", 8)}`}</div>
    <div style={{ whiteSpace: "pre", color: FAINT }}>{"-".repeat(32)}</div>
    {run.wrong.sample.map((r, i) => (
      <div key={r.id} style={{ whiteSpace: "pre", lineHeight: 1.34, opacity: fade(t, 0.5 + 0.12 * i, 0.15) }}>
        {`${pad(r.category === "bags" ? `${r.brand} bag` : r.brand, 16)}${lpad(r.was, 8)}`}
        <Hot t={t} at={0.55 + 0.12 * i}>{lpad(r.now, 8)}</Hot>
      </div>
    ))}
    <div style={{ color: DIM, marginTop: 6 }}>...</div>
    <div style={{ fontSize: 92, fontWeight: 700, marginTop: 30, opacity: fade(t, 1.7) }}>
      <Hot t={t} at={1.7}>
        {n(run.wrong.halved_total)} prices halved
      </Hot>
    </div>
  </>
);

const filter = run.plan.find((l) => l.includes("Filter:"))!.trim();
const [fHead, fRest] = [filter.slice(0, filter.indexOf(" OR ")), filter.slice(filter.indexOf(" OR ") + 1)];
const fInner = fRest.slice(3, fRest.length - 1);
const dimText = (s: string) =>
  s.split("::text").flatMap((part, i, all) => (i < all.length - 1 ? [part, <span key={i} style={{ color: FAINT }}>::text</span>] : [part]));

const HowItReads: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ color: DIM, fontSize: 48 }}>{P("shop=# ")}EXPLAIN UPDATE ...</div>
    <div style={{ whiteSpace: "pre-wrap", fontSize: 56, lineHeight: 1.36, marginTop: 22 }}>
      <div>{dimText(fHead)}</div>
      <div style={{ paddingLeft: "2ch" }}>
        OR{" "}
        <Hot t={t} at={B.so4 - 0.1}>
          <span style={{ fontSize: 66 }}>(</span>
        </Hot>
        <Hot t={t} at={B.nikebags4 - 0.05}>{dimText(fInner.slice(1, fInner.indexOf(" AND ")))}</Hot>
      </div>
      <div style={{ paddingLeft: "4ch" }}>
        <Hot t={t} at={B.nikebags4 - 0.05}>{dimText(fInner.slice(fInner.indexOf(" AND ") + 1, fInner.length - 1))}</Hot>
        <Hot t={t} at={B.so4 - 0.1}>
          <span style={{ fontSize: 66 }}>)</span>
        </Hot>
        )
      </div>
    </div>
    <div style={{ marginTop: 90, fontSize: 112, fontWeight: 700, whiteSpace: "pre", opacity: fade(t, B.multiply - 0.1) }}>
      {"2 + 3 × 4"}
    </div>
    <div style={{ fontSize: 112, fontWeight: 700, whiteSpace: "pre", opacity: fade(t, B.add - 0.05) }}>
      {"= 2 + "}
      <Hot t={t} at={B.add - 0.05}>(</Hot>
      {"3 × 4"}
      <Hot t={t} at={B.add - 0.05}>)</Hot>
      {" = 14"}
    </div>
    <Note style={{ opacity: fade(t, B.add + 0.3) }}>AND goes first, like ×</Note>
  </>
);

const Orders: React.FC<{ t: number }> = ({ t }) => {
  const placed = ORDER_TIMES.filter((x) => x <= t).length;
  const shown = run.orders.list.slice(0, placed).slice(-8);
  return (
    <>
      <div style={{ whiteSpace: "pre", opacity: fade(t, B.changed5 - 0.1) }}>
        {"changed  "}
        <Hot t={t} at={B.changed5 - 0.1}>
          <span style={{ fontSize: 88 }}>{n(run.wrong.halved_total)}</span>
        </Hot>
      </div>
      <div style={{ whiteSpace: "pre", opacity: fade(t, B.changed5 + 0.25) }}>
        {"meant    "}
        <span style={{ fontSize: 88, fontWeight: 700 }}>{n(run.catalogue.nike_shoes + run.catalogue.nike_bags)}</span>
      </div>
      <div style={{ marginTop: 40, color: DIM, opacity: fade(t, B.people - 0.1) }}>orders since 06:02</div>
      {shown.map((o) => (
        <div key={o.id} style={{ whiteSpace: "pre", fontSize: 56, lineHeight: 1.34 }}>
          {`#${lpad(String(o.id), 2)}  ${pad(o.brand, 12)}${lpad(o.was, 7)}  `}
          <Hot t={t} at={-1}>{lpad(o.paid, 6)}</Hot>
        </div>
      ))}
      <div style={{ marginTop: 22, fontSize: 84, fontWeight: 700, opacity: fade(t, B.people - 0.1) }}>
        {placed} {placed === 1 ? "order" : "orders"}
      </div>
    </>
  );
};

const Again: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ color: DIM }}>if she runs it with brackets now:</div>
    <div style={{ whiteSpace: "pre", fontSize: 50, marginTop: 14, lineHeight: 1.36 }}>
      {"UPDATE products\nSET price = price * 0.5\nWHERE (category = 'shoes'\n  OR category = 'bags')\n  AND brand = 'Nike';"}
    </div>
    <div style={{ marginTop: 56, color: DIM }}>one Nike shoe, product {run.catalogue.hero.id}</div>
    <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 10 }}>
      <div style={{ fontSize: 128, fontWeight: 700, whiteSpace: "pre", opacity: fade(t, S(6) + 0.2) }}>
        {money(run.catalogue.hero.price)}
        <span style={{ fontSize: 40, color: DIM, fontWeight: 400 }}>{"   last night"}</span>
      </div>
      <div style={{ fontSize: 128, fontWeight: 700, whiteSpace: "pre", opacity: fade(t, B.already6 - 0.1) }}>
        <Hot t={t} at={B.already6 - 0.1}>{money(run.wrong.hero_price)}</Hot>
        <span style={{ fontSize: 40, color: DIM, fontWeight: 400 }}>{"   now"}</span>
      </div>
      <div style={{ fontSize: 160, fontWeight: 700, whiteSpace: "pre", opacity: fade(t, B.halves - 0.05) }}>
        <Hot t={t} at={B.halves - 0.05}>{money(run.again.hero_price)}</Hot>
        <span style={{ fontSize: 40, color: DIM, fontWeight: 400 }}>{"   run again"}</span>
      </div>
    </div>
    <Note style={{ opacity: fade(t, B.halves + 0.3) }}>our run: {run.again.result}, rolled back</Note>
  </>
);

const Backup: React.FC<{ t: number }> = ({ t }) => {
  const stage = t < OUT.restore ? 0 : t < OUT.sale ? 1 : 2;
  const c = run.catalogue;
  const rows: Array<[string, number[]]> = [
    ["shoes, other brands", [c.other_brand_shoes, 0, 0]],
    ["Nike shoes", [c.nike_shoes, 0, c.nike_shoes]],
    ["Nike bags", [c.nike_bags, 0, c.nike_bags]],
  ];
  return (
    <>
      <div style={{ color: DIM }}>prices that differ from last night's backup</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 22, marginTop: 40 }}>
        {rows.map(([label, values]) => {
          const v = values[stage];
          const at = [0, OUT.restore, OUT.sale][stage];
          return (
            <div key={label} style={{ display: "flex", justifyContent: "space-between", fontSize: 72 }}>
              <span>{label}</span>
              <span style={{ fontWeight: 700 }}>
                {v > 0 ? <Hot t={t} at={stage === 2 ? at : -1}>{n(v)}</Hot> : <span style={{ opacity: 0.4 + 0.6 * fade(t, at, 0.2) }}>0</span>}
              </span>
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 70, fontSize: 76, fontWeight: 700, opacity: fade(t, OUT.restore) }}>
        {stage === 1 ? "every price is back" : stage === 2 ? `the sale: ${n(run.right.halved_on_sale)}, all Nike` : ""}
      </div>
      <Note style={{ opacity: fade(t, OUT.sale + 0.4) }}>
        other brands halved: {run.right.halved_off_sale}
      </Note>
    </>
  );
};

const Lost: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ color: DIM }}>orders placed at half price before the fix</div>
    <div style={{ fontSize: 200, fontWeight: 700, marginTop: 20, opacity: fade(t, B.n41 - 0.1) }}>{run.orders.placed}</div>
    <div style={{ display: "flex", flexDirection: "column", gap: 20, marginTop: 40, fontSize: 70 }}>
      <div style={{ display: "flex", justifyContent: "space-between", opacity: fade(t, B.n41 + 0.4) }}>
        <span>list price</span>
        <span>{money(run.orders.full_price)}</span>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", opacity: fade(t, B.n41 + 0.7) }}>
        <span>they paid</span>
        <span>{money(run.orders.paid)}</span>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 104, fontWeight: 700, marginTop: 20, opacity: fade(t, B.losing - 0.1) }}>
        <span>lost</span>
        <Hot t={t} at={B.losing - 0.1}>{money(run.orders.lost)}</Hot>
      </div>
    </div>
    <Note style={{ opacity: fade(t, B.keep) }}>the shop keeps every order</Note>
  </>
);

const Rule: React.FC<{ t: number }> = ({ t }) => (
  <>
    <div style={{ whiteSpace: "pre", fontSize: 84, fontWeight: 700, lineHeight: 1.45, marginTop: 120 }}>
      {"WHERE "}
      <span style={{ fontSize: 90, opacity: 0.5 + 0.5 * fade(t, B.brackets12 - 0.1) }}>(</span>
      {"category = 'shoes'\n   OR category = 'bags'"}
      <span style={{ fontSize: 90, opacity: 0.5 + 0.5 * fade(t, B.brackets12 - 0.1) }}>)</span>
      {"\n  AND brand = 'Nike'"}
    </div>
    <Note style={{ fontSize: 52, marginTop: 60, opacity: fade(t, B.where12) }}>an OR in a WHERE gets brackets</Note>
  </>
);

type View = { title: string; at: number; body: (t: number) => ReactNode };
const VIEWS: View[] = [
  { title: "products: price now", at: 0, body: (t) => <PriceNow t={t} /> },
  { title: "how Postgres reads the WHERE", at: S(4) - 0.05, body: (t) => <HowItReads t={t} /> },
  { title: "the shop", at: S(5) - 0.05, body: (t) => <Orders t={t} /> },
  { title: "running it again", at: S(6) - 0.05, body: (t) => <Again t={t} /> },
  { title: "against last night's backup", at: S(8) - 0.05, body: (t) => <Backup t={t} /> },
  { title: "the orders", at: S(10) - 0.05, body: (t) => <Lost t={t} /> },
  { title: "the sale", at: S(12) - 0.05, body: (t) => <Rule t={t} /> },
];

const Side: React.FC<{ t: number }> = ({ t }) => {
  const view = [...VIEWS].reverse().find((v) => t >= v.at) ?? VIEWS[0];
  return (
    <Pane left={1492} title={view.title} size={R}>
      <div style={{ display: "flex", flexDirection: "column", opacity: fade(t, view.at, 0.15) }}>{view.body(t)}</div>
    </Pane>
  );
};

/** When each right-pane view starts, for the reel's provenance line and the film's cuts. */
export const VIEW_STARTS = VIEWS.map((v) => v.at);

export const HalfPriceScreen: React.FC = () => {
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
