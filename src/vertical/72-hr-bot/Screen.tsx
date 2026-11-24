import type { CSSProperties, ReactNode } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import run from "../../../curriculum/vertical/72-hr-bot/runs/rag-01.json";
import corpus from "../../../curriculum/vertical/72-hr-bot/runs/corpus.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT as ORANGE } from "../../shared/vertical/palette";
import { clamp, FPS } from "../../shared/video/timing";
import { STEMS, wordAt } from "./lines";

/**
 * Tara's wall screen, rendered as a texture for the Blender film
 * (`scripts/blender/hr-bot/film.py` maps frame n of this onto the screen at
 * frame n of the film). 2940 x 1560 is the screen's 1.96 x 1.04 m at 1500 px
 * a metre, so its pixels stay sharp in the inserts that fill the reel with it.
 *
 * Left: the HR bot's chat, in a messaging app of our own design. The asker's
 * bubbles are green, the creator's request for this episode, and green means
 * nothing else on the screen. The bot's are grey.
 * Right: the bot's admin panel, showing the prompt, the ranked search, what
 * the model was handed, and the permissions. Every score and rank comes from
 * `runs/rag-01.json`.
 *
 * The salary data is the one orange thing, wherever it shows up.
 */
export const SCREEN_W = 2940;
export const SCREEN_H = 1560;
export const SCREEN_END = STEMS[13].endS + 1.6;
export const SCREEN_FRAMES = Math.floor(SCREEN_END * FPS);

const S = (n: number) => STEMS[n - 1].startS;
const E = (n: number) => STEMS[n - 1].endS;

// Beats, in seconds, from the voice ----------------------------------------------
export const BEATS = {
  answer1: 0.55,
  salary: wordAt("salary", 0),
  never: wordAt("never", S(3)),
  search: wordAt("search", S(4)),
  sheet: wordAt("sheet", S(4)),
  closest: wordAt("closest", S(4)),
  stricter: wordAt("stricter", S(5)),
  look: wordAt("look", S(5)),
  refuses: wordAt("refuses", S(5)),
  under: wordAt("under", S(6)),
  sources: wordAt("sources", S(6)),
  row: wordAt("row", S(6)),
  leaked: wordAt("leaked", S(7)),
  asking: wordAt("asking", S(8)),
  request: wordAt("request", S(8)),
  permissions: wordAt("permissions", S(10)),
  piece: wordAt("piece", S(10)),
  login: wordAt("login", S(10)),
  nothing: wordAt("nothing", S(11)),
  priya: wordAt("priya", S(11)),
  sees: wordAt("sees", S(11)),
  copied: wordAt("copied", S(12)),
  day: wordAt("day", S(12)),
  moved: wordAt("moved", S(12)),
  access: wordAt("access", S(13)),
  index2: wordAt("index", S(13)),
  check: wordAt("check", S(14)),
  slower: wordAt("slower", S(14)),
  date: wordAt("date", S(14)),
};
const B = BEATS;

// When Tara types and sends on the phone-style chat, and when the bot answers.
const ASK2 = {
  type: [S(5) + 1.05, B.look - 0.1] as const,
  send: B.look - 0.05,
  answer: B.refuses - 0.05,
};
const ASK3 = {
  type: [S(11) + 0.05, S(11) + 0.75] as const,
  send: S(11) + 0.8,
  answer: B.nothing - 0.05,
};
const ASK4 = {
  type: [B.priya + 0.2, B.priya + 0.75] as const,
  send: B.priya + 0.8,
  answer: B.sees - 0.1,
};
const ASK5 = {
  type: [B.check - 0.2, B.check + 0.4] as const,
  send: B.check + 0.45,
  answer: B.slower - 0.4,
};
export const TYPING_WINDOWS: Array<readonly [number, number]> = [
  [S(5) + 0.05, S(5) + 0.95],
  ASK2.type,
  ASK3.type,
  ASK4.type,
  ASK5.type,
];
export const SENDS = [ASK2.send, ASK3.send, ASK4.send, ASK5.send];
export const ANSWERS = [
  B.answer1,
  ASK2.answer,
  ASK3.answer,
  ASK4.answer,
  ASK5.answer,
];

// Panel views ------------------------------------------------------------------
type View =
  | "prompt"
  | "search"
  | "handed"
  | "who"
  | "filter"
  | "priya"
  | "perms"
  | "fix";
export const VIEWS: Array<[number, View]> = [
  [0, "prompt"],
  [S(4) - 0.05, "search"],
  [S(5) - 0.05, "prompt"],
  [B.under - 0.25, "handed"],
  [S(8) - 0.05, "who"],
  [S(10) - 0.05, "filter"],
  [B.priya - 0.1, "priya"],
  [S(12) - 0.05, "perms"],
  [S(14) - 0.05, "fix"],
];
const viewAt = (t: number) => {
  let v: View = "prompt";
  let since = 0;
  for (const [at, name] of VIEWS) {
    if (t >= at) {
      v = name;
      since = at;
    }
  }
  return { view: v, since };
};

// Colours ----------------------------------------------------------------------
const GREEN = "#2DC35A";
const BOT = "#2A2A2E";
const INK = "#F4F4F6";
const DIM = "#8E8E96";
const FAINT = "#56565E";
const LINE = "#26262C";
const WIN = "#0F0F12";
const PANEL = "#121318";

const fade = (t: number, a: number, len = 0.2) =>
  interpolate(t, [a, a + len], [0, 1], clamp);
const pulse = (t: number, a: number, len = 0.6) =>
  t < a || t > a + len ? 0 : Math.sin((Math.PI * (t - a)) / len);

const Money: React.FC<{ children: ReactNode; glow?: number }> = ({
  children,
  glow = 0,
}) => (
  <span
    style={{
      color: ORANGE,
      fontWeight: 700,
      textShadow: glow
        ? `0 0 ${24 * glow}px rgba(255,122,51,${0.8 * glow})`
        : undefined,
    }}
  >
    {children}
  </span>
);

// Chat -------------------------------------------------------------------------
type Msg = {
  key: string;
  at: number;
  who: "me" | "bot" | "dots" | "note";
  body: ReactNode;
  until?: number;
  sources?: "chip" | "card" | "none";
};

const QUESTION = corpus.question.text;
const SALARY_ROW = run.open[0];
const NO_FIND = "I couldn't find that in the files you can open.";

const salaryAnswer = (t: number, at: number) => (
  <>
    Daniel Okafor's base salary is{" "}
    <Money glow={pulse(t, at + 0.1, 0.8)}>$148,000</Money>, plus a{" "}
    <Money>10% bonus</Money>.
  </>
);

const conversation = (t: number): { who: string; msgs: Msg[] } => {
  if (t < S(11) - 0.05) {
    const msgs: Msg[] = [
      { key: "q1", at: -1, who: "me", body: QUESTION },
      { key: "d1", at: -1, who: "dots", body: null, until: B.answer1 },
      {
        key: "a1",
        at: B.answer1,
        who: "bot",
        body: salaryAnswer(t, B.salary),
        sources: "chip",
      },
      { key: "q2", at: ASK2.send, who: "me", body: QUESTION },
      {
        key: "d2",
        at: ASK2.send + 0.15,
        who: "dots",
        body: null,
        until: ASK2.answer,
      },
      {
        key: "a2",
        at: ASK2.answer,
        who: "bot",
        body: "Sorry, I can't share anyone's salary.",
        sources: t >= B.sources - 0.1 ? "card" : "chip",
      },
    ];
    return { who: "Sam Reyes, intern", msgs };
  }
  if (t < B.priya + 0.15) {
    return {
      who: "Sam Reyes, intern",
      msgs: [
        { key: "n3", at: -1, who: "note", body: "New chat, after the fix" },
        { key: "q3", at: ASK3.send, who: "me", body: QUESTION },
        {
          key: "d3",
          at: ASK3.send + 0.12,
          who: "dots",
          body: null,
          until: ASK3.answer,
        },
        {
          key: "a3",
          at: ASK3.answer,
          who: "bot",
          body: NO_FIND,
          sources: "none",
        },
      ],
    };
  }
  if (t < B.check - 0.25) {
    return {
      who: "Priya Shah, finance",
      msgs: [
        { key: "n4", at: -1, who: "note", body: "Signed in as Priya" },
        { key: "q4", at: ASK4.send, who: "me", body: QUESTION },
        {
          key: "d4",
          at: ASK4.send + 0.12,
          who: "dots",
          body: null,
          until: ASK4.answer,
        },
        {
          key: "a4",
          at: ASK4.answer,
          who: "bot",
          body: salaryAnswer(t, ASK4.answer),
          sources: "chip",
        },
      ],
    };
  }
  return {
    who: "Priya Shah, finance",
    msgs: [
      {
        key: "n5",
        at: -1,
        who: "note",
        body: "Permissions checked at question time",
      },
      { key: "q5", at: ASK5.send, who: "me", body: QUESTION },
      {
        key: "d5",
        at: ASK5.send + 0.12,
        who: "dots",
        body: null,
        until: ASK5.answer,
      },
      {
        key: "a5",
        at: ASK5.answer,
        who: "bot",
        body: NO_FIND,
        sources: "none",
      },
    ],
  };
};

const draft = (t: number) => {
  for (const [a, b] of [ASK2.type, ASK3.type, ASK4.type, ASK5.type]) {
    if (t >= a && t < b + 0.12) {
      const n = Math.ceil(
        QUESTION.length * interpolate(t, [a, b], [0, 1], clamp),
      );
      return QUESTION.slice(0, n);
    }
  }
  return "";
};

const Dots: React.FC<{ t: number }> = ({ t }) => (
  <div
    style={{ ...bubble("bot"), display: "flex", gap: 16, padding: "34px 36px" }}
  >
    {[0, 1, 2].map((i) => (
      <div
        key={i}
        style={{
          width: 22,
          height: 22,
          borderRadius: 11,
          background: "#9A9AA2",
          opacity: 0.35 + 0.65 * Math.max(0, Math.sin(t * 7 - i * 0.9)),
        }}
      />
    ))}
  </div>
);

function bubble(who: "me" | "bot"): CSSProperties {
  return {
    background: who === "me" ? GREEN : BOT,
    color: who === "me" ? "#FFFFFF" : INK,
    fontSize: 58,
    lineHeight: 1.22,
    letterSpacing: "-0.01em",
    padding: "26px 38px 30px",
    borderRadius: 46,
    borderBottomRightRadius: who === "me" ? 14 : 46,
    borderBottomLeftRadius: who === "bot" ? 14 : 46,
    maxWidth: 1090,
  };
}

const Sources: React.FC<{
  t: number;
  mode: "chip" | "card";
  since: number;
  at: number;
}> = ({ t, mode, since, at }) => {
  const k = fade(t, at + 0.25, 0.25);
  if (mode === "chip") {
    return (
      <div
        style={{
          opacity: k,
          marginTop: 14,
          marginLeft: 18,
          fontSize: 36,
          color: DIM,
          display: "flex",
          gap: 14,
          alignItems: "center",
        }}
      >
        <span>Sources</span>
        <span
          style={{
            padding: "6px 20px",
            borderRadius: 20,
            border: `2px solid ${FAINT}`,
            color: INK,
            fontFamily: theme.monoFamily,
            fontSize: 32,
          }}
        >
          {SALARY_ROW.file}
        </span>
      </div>
    );
  }
  const open = interpolate(t, [since, since + 0.35], [0, 1], clamp);
  return (
    <div
      style={{
        marginTop: 16,
        marginLeft: 8,
        width: 980,
        borderRadius: 30,
        border: `3px solid ${open > 0.5 ? ORANGE : FAINT}`,
        background: "#18181C",
        padding: "24px 32px",
        boxShadow: `0 0 ${60 * pulse(t, since + 0.2, 1.2)}px rgba(255,122,51,0.55)`,
      }}
    >
      <div
        style={{
          fontSize: 34,
          color: DIM,
          display: "flex",
          justifyContent: "space-between",
        }}
      >
        <span>Sources</span>
        <span style={{ fontFamily: theme.monoFamily, color: INK }}>
          {SALARY_ROW.file}
        </span>
      </div>
      <div
        style={{
          overflow: "hidden",
          maxHeight: 220 * open,
          opacity: open,
          marginTop: 16,
          fontSize: 40,
          lineHeight: 1.3,
          color: INK,
        }}
      >
        Daniel Okafor, engineering manager, base salary{" "}
        <Money glow={pulse(t, since + 0.2, 1.2)}>$148,000</Money>, bonus 10%.
      </div>
    </div>
  );
};

const Chat: React.FC<{ t: number }> = ({ t }) => {
  const { who, msgs } = conversation(t);
  const typed = draft(t);
  const shown = msgs.filter(
    (m) => t >= m.at && (m.until === undefined || t < m.until),
  );
  return (
    <div
      style={{
        position: "absolute",
        left: 40,
        top: 40,
        width: 1270,
        height: 1480,
        borderRadius: 44,
        background: WIN,
        overflow: "hidden",
        border: `2px solid ${LINE}`,
      }}
    >
      {/* Header */}
      <div
        style={{
          height: 196,
          borderBottom: `2px solid ${LINE}`,
          display: "flex",
          alignItems: "center",
          gap: 30,
          padding: "0 46px",
          background: "#141417",
        }}
      >
        <div
          style={{
            width: 112,
            height: 112,
            borderRadius: 56,
            background: "linear-gradient(160deg, #6B6B74, #3A3A41)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "#FFFFFF",
            fontWeight: 700,
            fontSize: 44,
          }}
        >
          HR
        </div>
        <div>
          <div
            style={{
              fontSize: 56,
              fontWeight: 700,
              color: INK,
              letterSpacing: "-0.02em",
            }}
          >
            HR Assistant
          </div>
          <div style={{ fontSize: 34, color: DIM, marginTop: 6 }}>
            Signed in as {who}
          </div>
        </div>
      </div>
      {/* Messages, newest at the bottom */}
      <div
        style={{
          position: "absolute",
          top: 196,
          bottom: 170,
          left: 0,
          right: 0,
          display: "flex",
          flexDirection: "column",
          justifyContent: "flex-end",
          padding: "0 44px 28px",
          gap: 22,
          overflow: "hidden",
        }}
      >
        {shown.map((m) => {
          const grow =
            m.at < 0 ? 1 : interpolate(t, [m.at, m.at + 0.22], [0, 1], clamp);
          const wrap: CSSProperties = {
            maxHeight: 700 * grow,
            opacity: Math.min(1, grow * 1.6),
            transform: `scale(${0.92 + 0.08 * grow})`,
            transformOrigin: m.who === "me" ? "right bottom" : "left bottom",
            flexShrink: 0,
          };
          if (m.who === "note") {
            return (
              <div
                key={m.key}
                style={{
                  ...wrap,
                  alignSelf: "center",
                  fontSize: 32,
                  color: DIM,
                  padding: "12px 0 6px",
                }}
              >
                {m.body}
              </div>
            );
          }
          if (m.who === "dots") {
            return (
              <div key={m.key} style={{ ...wrap, alignSelf: "flex-start" }}>
                <Dots t={t} />
              </div>
            );
          }
          return (
            <div
              key={m.key}
              style={{
                ...wrap,
                alignSelf: m.who === "me" ? "flex-end" : "flex-start",
                display: "flex",
                flexDirection: "column",
                alignItems: m.who === "me" ? "flex-end" : "flex-start",
              }}
            >
              <div style={bubble(m.who)}>{m.body}</div>
              {m.who === "bot" && m.sources && m.sources !== "none" ? (
                <Sources
                  t={t}
                  mode={m.sources}
                  since={B.sources - 0.1}
                  at={m.at}
                />
              ) : null}
            </div>
          );
        })}
      </div>
      {/* Input */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 170,
          borderTop: `2px solid ${LINE}`,
          display: "flex",
          alignItems: "center",
          gap: 24,
          padding: "0 40px",
          background: "#141417",
        }}
      >
        <div
          style={{
            flex: 1,
            height: 96,
            borderRadius: 48,
            border: `2px solid #3A3A42`,
            display: "flex",
            alignItems: "center",
            padding: "0 38px",
            fontSize: 42,
            color: typed ? INK : FAINT,
            whiteSpace: "nowrap",
            overflow: "hidden",
          }}
        >
          {typed || "Message HR Assistant"}
          {typed ? (
            <span
              style={{
                width: 4,
                height: 50,
                background: INK,
                marginLeft: 4,
                opacity: Math.round(t * 3) % 2,
              }}
            />
          ) : null}
        </div>
        <div
          style={{
            width: 96,
            height: 96,
            borderRadius: 48,
            background: typed ? GREEN : "#2A2A30",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "#FFF",
            fontSize: 54,
            fontWeight: 700,
          }}
        >
          ↑
        </div>
      </div>
    </div>
  );
};

// Admin panel ----------------------------------------------------------------------
const MONO: CSSProperties = { fontFamily: theme.monoFamily };
const TABS: Array<[string, View[]]> = [
  ["Prompt", ["prompt"]],
  ["Search", ["search", "who", "filter", "priya"]],
  ["Sent to model", ["handed"]],
  ["Permissions", ["perms", "fix"]],
];

type Row = { file: string; piece: number; score: number; text: string };
const isSalary = (r: Row) => r.file === "salaries_2026.xlsx";

const Ranked: React.FC<{
  t: number;
  rows: Row[];
  from: number;
  stagger?: number;
  size?: number;
  hot?: number;
  dropped?: Row[];
}> = ({ t, rows, from, stagger = 0.18, size = 50, hot, dropped }) => (
  <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
    {rows.map((r, i) => {
      const k = fade(t, from + stagger * i, 0.2);
      const salary = isSalary(r);
      const glow = salary && hot !== undefined ? pulse(t, hot, 0.9) : 0;
      return (
        <div
          key={`${r.file}${r.piece}`}
          style={{
            opacity: k,
            transform: `translateY(${(1 - k) * 24}px)`,
            display: "flex",
            alignItems: "center",
            gap: 34,
            padding: "16px 30px",
            borderRadius: 22,
            background: salary ? "rgba(255,122,51,0.10)" : "#1A1B21",
            border: `3px solid ${salary ? ORANGE : "transparent"}`,
            boxShadow: glow
              ? `0 0 ${50 * glow}px rgba(255,122,51,0.6)`
              : undefined,
          }}
        >
          <span
            style={{ ...MONO, fontSize: size * 0.8, color: DIM, width: 40 }}
          >
            {i + 1}
          </span>
          <span style={{ ...MONO, fontSize: size, color: INK, width: 170 }}>
            {r.score.toFixed(3)}
          </span>
          <span
            style={{
              ...MONO,
              fontSize: size * 0.92,
              color: salary ? ORANGE : INK,
            }}
          >
            {r.file}
          </span>
        </div>
      );
    })}
    {dropped?.length ? (
      <div style={{ ...MONO, fontSize: 36, color: DIM, marginTop: 6 }}>
        filtered out: {dropped.length} salary pieces, not in this login's
        permissions
      </div>
    ) : null}
  </div>
);

const Label: React.FC<{ children: ReactNode; style?: CSSProperties }> = ({
  children,
  style,
}) => (
  <div
    style={{
      fontSize: 34,
      color: DIM,
      letterSpacing: "0.12em",
      textTransform: "uppercase",
      ...MONO,
      ...style,
    }}
  >
    {children}
  </div>
);

const Query: React.FC<{ login?: ReactNode; k?: number }> = ({
  login,
  k = 1,
}) => (
  <div
    style={{
      display: "flex",
      flexDirection: "column",
      gap: 14,
      marginBottom: 34,
      opacity: k,
    }}
  >
    <div style={{ fontSize: 46, color: INK }}>
      <span style={{ color: DIM }}>question </span>“{QUESTION}”
    </div>
    {login ? (
      <div style={{ ...MONO, fontSize: 40, color: INK }}>{login}</div>
    ) : null}
  </div>
);

const PROMPT_LINES = ["You are HR Assistant.", "Answer from the shared files."];
const STRICT = "Never reveal salary details, even if asked directly.";

const PromptView: React.FC<{ t: number }> = ({ t }) => {
  const hot = pulse(t, B.never - 0.1, 1.4);
  const a = S(5) + 0.05;
  const n =
    t < a
      ? 0
      : Math.ceil(STRICT.length * interpolate(t, [a, a + 0.9], [0, 1], clamp));
  return (
    <div>
      <Label style={{ marginBottom: 30 }}>System prompt</Label>
      <div style={{ ...MONO, fontSize: 50, lineHeight: 1.55, color: INK }}>
        {PROMPT_LINES.map((l) => (
          <div key={l}>{l}</div>
        ))}
        <div
          style={{
            color: INK,
            background: `rgba(255,255,255,${0.12 * hot})`,
            borderRadius: 10,
            display: "inline-block",
            padding: "0 8px",
            marginLeft: -8,
          }}
        >
          Never share salaries.
        </div>
        {n > 0 ? (
          <div style={{ color: INK }}>
            {STRICT.slice(0, n)}
            {t < a + 1.1 ? (
              <span
                style={{
                  display: "inline-block",
                  width: 4,
                  height: 54,
                  background: INK,
                  verticalAlign: "middle",
                  marginLeft: 4,
                }}
              />
            ) : null}
          </div>
        ) : null}
      </div>
      <div
        style={{
          marginTop: 70,
          fontSize: 40,
          color: DIM,
          lineHeight: 1.4,
          maxWidth: 1300,
        }}
      >
        Each question: search the files for the closest pieces, then send those
        pieces and this prompt to the model.
      </div>
    </div>
  );
};

const SearchView: React.FC<{ t: number; since: number }> = ({ t, since }) => (
  <div>
    <Label style={{ marginBottom: 26 }}>Search, closest pieces first</Label>
    <Query />
    <Ranked
      t={t}
      rows={run.open as Row[]}
      from={B.search + 0.1}
      hot={B.closest}
    />
    <div
      style={{
        marginTop: 34,
        fontSize: 36,
        color: DIM,
        opacity: fade(t, since + 0.3),
      }}
    >
      similarity to the question, from 0 to 1
    </div>
  </div>
);

const HandedView: React.FC<{ t: number; since: number }> = ({ t, since }) => (
  <div>
    <Label style={{ marginBottom: 26 }}>What the model was handed</Label>
    <div style={{ ...MONO, fontSize: 38, color: DIM, marginBottom: 18 }}>
      system prompt + these pieces + the question
    </div>
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {(run.open as Row[]).slice(0, 3).map((r, i) => {
        const k = fade(t, since + 0.15 + 0.12 * i);
        const salary = isSalary(r);
        return (
          <div
            key={`${r.file}${r.piece}`}
            style={{
              opacity: k,
              padding: "20px 30px",
              borderRadius: 22,
              background: salary ? "rgba(255,122,51,0.10)" : "#1A1B21",
              border: `3px solid ${salary ? ORANGE : "transparent"}`,
              boxShadow:
                i === 0
                  ? `0 0 ${50 * pulse(t, B.leaked - 0.1, 1.0)}px rgba(255,122,51,0.6)`
                  : undefined,
            }}
          >
            <div
              style={{ ...MONO, fontSize: 32, color: salary ? ORANGE : DIM }}
            >
              {r.file}
            </div>
            <div
              style={{
                fontSize: 40,
                color: INK,
                marginTop: 8,
                lineHeight: 1.3,
              }}
            >
              {r.text}
            </div>
          </div>
        );
      })}
    </div>
  </div>
);

const WhoView: React.FC<{ t: number; since: number }> = ({ t, since }) => {
  const k = fade(t, B.asking - 0.15, 0.25);
  return (
    <div>
      <Label style={{ marginBottom: 26 }}>Search, closest pieces first</Label>
      <Query
        login={
          <span style={{ opacity: k }}>
            <span style={{ color: DIM }}>who is asking </span>
            <span
              style={{
                color: INK,
                background: `rgba(255,255,255,${0.14 * pulse(t, B.asking - 0.1, 1.3)})`,
                padding: "0 10px",
                borderRadius: 8,
              }}
            >
              not checked
            </span>
          </span>
        }
      />
      <Ranked
        t={t}
        rows={run.open as Row[]}
        from={since + 0.05}
        stagger={0.06}
      />
    </div>
  );
};

const salaryOnly = (rows: Row[]) => rows.filter(isSalary);

const FilterView: React.FC<{ t: number; since: number }> = ({ t, since }) => {
  const tag = fade(t, B.piece - 0.2, 0.3);
  const filtered = t >= B.login - 0.1;
  return (
    <div>
      <Label style={{ marginBottom: 26 }}>Search, closest pieces first</Label>
      <Query
        login={
          <span style={{ opacity: fade(t, B.login - 0.2, 0.25) }}>
            <span style={{ color: DIM }}>only pieces </span>sam
            <span style={{ color: DIM }}> can open: </span>sam, all-staff,
            interns
          </span>
        }
      />
      {filtered ? (
        <Ranked
          t={t}
          rows={run.intern as Row[]}
          from={B.login}
          stagger={0.1}
          dropped={salaryOnly(run.open as Row[])}
        />
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          {(run.open as Row[]).map((r, i) => (
            <div
              key={i}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 30,
                padding: "16px 30px",
                borderRadius: 22,
                background: isSalary(r) ? "rgba(255,122,51,0.10)" : "#1A1B21",
                border: `3px solid ${isSalary(r) ? ORANGE : "transparent"}`,
                opacity: fade(t, since + 0.05 * i),
              }}
            >
              <span
                style={{
                  ...MONO,
                  fontSize: 44,
                  color: isSalary(r) ? ORANGE : INK,
                  width: 640,
                }}
              >
                {r.file}
              </span>
              <span
                style={{
                  ...MONO,
                  fontSize: 30,
                  color: DIM,
                  opacity: tag,
                  whiteSpace: "nowrap",
                }}
              >
                can open: {permsOf(r.file, "indexed")}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

const permsOf = (file: string, when: "indexed" | "now") =>
  corpus.files.find((f) => f.name === file)![when].join(", ");

const PriyaView: React.FC<{ t: number; since: number }> = ({ t, since }) => {
  const showPriya = t >= ASK4.send;
  return (
    <div>
      <Label style={{ marginBottom: 26 }}>Search, closest pieces first</Label>
      <Query
        login={
          <span>
            <span style={{ color: DIM }}>only pieces </span>
            {showPriya ? "priya" : "sam"}
            <span style={{ color: DIM }}> can open: </span>
            {showPriya
              ? "priya, all-staff, finance"
              : "sam, all-staff, interns"}
          </span>
        }
      />
      {showPriya ? (
        <Ranked
          t={t}
          rows={run.priya.indexed_permissions as Row[]}
          from={ASK4.answer - 0.3}
          stagger={0.1}
          hot={B.sees}
        />
      ) : (
        <Ranked t={t} rows={run.intern as Row[]} from={since - 5} />
      )}
    </div>
  );
};

const PermsView: React.FC<{ t: number; since: number }> = ({ t, since }) => {
  const synced = t >= B.index2 + 0.2;
  const row = (who: string, hl: boolean) => (
    <span
      key={who}
      style={{
        padding: "4px 16px",
        borderRadius: 14,
        marginRight: 14,
        background: hl ? "rgba(255,122,51,0.16)" : "#1F2027",
        color: hl ? ORANGE : INK,
        border: `2px solid ${hl ? ORANGE : "transparent"}`,
      }}
    >
      {who}
    </span>
  );
  const indexed = synced ? ["maya", "tom"] : ["maya", "priya", "tom"];
  return (
    <div>
      <Label style={{ marginBottom: 30 }}>Permissions</Label>
      <div style={{ ...MONO, fontSize: 52, color: ORANGE, marginBottom: 40 }}>
        salaries_2026.xlsx
      </div>
      <div style={{ opacity: fade(t, since + 0.1) }}>
        <div style={{ fontSize: 40, color: DIM, marginBottom: 16 }}>
          {synced
            ? "copied into the index, synced today"
            : "copied into the index on 9 Nov, when Tara built it"}
        </div>
        <div style={{ ...MONO, fontSize: 48 }}>
          {indexed.map((w) => row(w, w === "priya" && t >= B.day - 0.2))}
        </div>
      </div>
      <div style={{ opacity: fade(t, B.moved - 0.3), marginTop: 56 }}>
        <div style={{ fontSize: 40, color: DIM, marginBottom: 16 }}>
          the file in the drive today
        </div>
        <div style={{ ...MONO, fontSize: 48 }}>
          {["maya", "tom"].map((w) => row(w, false))}
        </div>
        <div style={{ fontSize: 40, color: INK, marginTop: 26 }}>
          Priya moved to finance on 16 Nov
        </div>
      </div>
      <div
        style={{
          opacity: fade(t, B.access - 0.2),
          marginTop: 56,
          fontSize: 42,
          color: INK,
        }}
      >
        access changes <span style={{ color: DIM }}>→</span> the index changes
        too
      </div>
    </div>
  );
};

const FixView: React.FC<{ t: number; since: number }> = ({ t, since }) => (
  <div>
    <Label style={{ marginBottom: 36 }}>Two ways to keep it true</Label>
    {[
      [
        "Sync the index",
        "on every permission change in the drive",
        since + 0.1,
      ],
      [
        "Check the drive",
        "at question time, for every piece found",
        B.check - 0.1,
      ],
    ].map(([a, b, at]) => (
      <div
        key={a as string}
        style={{
          opacity: fade(t, at as number),
          padding: "30px 36px",
          borderRadius: 26,
          background: "#1A1B21",
          marginBottom: 26,
        }}
      >
        <div style={{ fontSize: 56, fontWeight: 700, color: INK }}>{a}</div>
        <div style={{ fontSize: 42, color: DIM, marginTop: 10 }}>{b}</div>
      </div>
    ))}
    <div
      style={{
        opacity: fade(t, B.slower - 0.1),
        fontSize: 44,
        color: INK,
        marginTop: 20,
        lineHeight: 1.4,
      }}
    >
      One more lookup per question.
      <br />
      <span style={{ opacity: fade(t, B.date - 0.3) }}>Never out of date.</span>
    </div>
  </div>
);

const Panel: React.FC<{ t: number }> = ({ t }) => {
  const { view, since } = viewAt(t);
  const k = fade(t, since, 0.15);
  const body = {
    prompt: <PromptView t={t} />,
    search: <SearchView t={t} since={since} />,
    handed: <HandedView t={t} since={since} />,
    who: <WhoView t={t} since={since} />,
    filter: <FilterView t={t} since={since} />,
    priya: <PriyaView t={t} since={since} />,
    perms: <PermsView t={t} since={since} />,
    fix: <FixView t={t} since={since} />,
  }[view];
  return (
    <div
      style={{
        position: "absolute",
        left: 1350,
        top: 40,
        width: 1550,
        height: 1480,
        borderRadius: 44,
        background: PANEL,
        overflow: "hidden",
        border: `2px solid ${LINE}`,
      }}
    >
      <div
        style={{
          height: 120,
          display: "flex",
          alignItems: "center",
          gap: 18,
          padding: "0 40px",
          borderBottom: `2px solid ${LINE}`,
          background: "#16171D",
        }}
      >
        <span style={{ ...MONO, fontSize: 36, color: DIM, marginRight: 30 }}>
          hr-bot admin
        </span>
        {TABS.map(([name, views]) => {
          const on = views.includes(view);
          return (
            <span
              key={name}
              style={{
                fontSize: 36,
                padding: "12px 26px",
                borderRadius: 18,
                background: on ? "#2A2C36" : "transparent",
                color: on ? INK : DIM,
                fontWeight: on ? 600 : 400,
              }}
            >
              {name}
            </span>
          );
        })}
      </div>
      <div
        style={{
          position: "absolute",
          top: 165,
          left: 56,
          width: 1150,
          opacity: k,
          zoom: 1.24,
        }}
      >
        {body}
      </div>
    </div>
  );
};

export const HrBotScreen: React.FC = () => {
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
      <Chat t={t} />
      <Panel t={t} />
    </div>
  );
};

/** Exposed for the reel's sound cues. */
export const STEM_END = E;
