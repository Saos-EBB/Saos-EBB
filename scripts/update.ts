// Fills card.template.svg with live GitHub data, writes card.svg + card-dark.svg into OUT_DIR.
// Run: ACCESS_TOKEN=... USER_NAME=... [HELLO_WORLD_DATE=YYYY-MM-DD] npx tsx scripts/update.ts [OUT_DIR]
import { readFileSync, writeFileSync } from "node:fs";

const token = process.env.ACCESS_TOKEN;
const login = process.env.USER_NAME;
const hello = process.env.HELLO_WORLD_DATE; // first Java "Hello World", optional
if (!token || !login) throw new Error("ACCESS_TOKEN and USER_NAME must be set");

async function gql(query: string, variables: object): Promise<any> {
  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { Authorization: `bearer ${token}`, "Content-Type": "application/json" },
    body: JSON.stringify({ query, variables }),
  });
  const json = await res.json();
  if (!res.ok || json.errors) throw new Error(JSON.stringify(json.errors ?? json));
  return json.data;
}

const STATS = `query($login: String!, $from: DateTime!, $yearAgo: DateTime!) {
  user(login: $login) {
    id
    contributionsCollection(from: $from) { totalCommitContributions }
    calendar: contributionsCollection(from: $yearAgo) {
      contributionCalendar { weeks { contributionDays { contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
    }
  }
}`;

// newest pushed public repos, last 5 commits by me on each default branch
const COMMITS = `query($login: String!, $id: ID!) {
  user(login: $login) {
    repositories(first: 10, ownerAffiliations: OWNER, privacy: PUBLIC,
                 orderBy: { field: PUSHED_AT, direction: DESC }) {
      nodes {
        name
        defaultBranchRef {
          target {
            ... on Commit {
              history(first: 5, author: { id: $id }) {
                nodes { messageHeadline committedDate }
              }
            }
          }
        }
      }
    }
  }
}`;

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const cut = (s: string, n: number) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

function uptime(since: string): string {
  const start = new Date(since + "T00:00:00Z");
  const now = new Date();
  let years = now.getUTCFullYear() - start.getUTCFullYear();
  const anniversary = new Date(start);
  anniversary.setUTCFullYear(start.getUTCFullYear() + years);
  if (anniversary > now) anniversary.setUTCFullYear(start.getUTCFullYear() + --years);
  const days = Math.floor((now.getTime() - anniversary.getTime()) / 86_400_000);
  return `${years}y ${days}d`;
}

function ago(iso: string, now: Date): string {
  const m = Math.max(0, Math.floor((now.getTime() - new Date(iso).getTime()) / 60_000));
  if (m < 60) return `${m}m`;
  if (m < 60 * 24) return `${Math.floor(m / 60)}h`;
  return `${Math.floor(m / 1440)}d`;
}

// "feat(me): foo" -> { type: "feat", msg: "foo" }
function split(headline: string): { type: string; msg: string } {
  const m = headline.match(/^(\w+)(\([^)]*\))?!?:\s*(.+)$/);
  return m ? { type: m[1].toLowerCase(), msg: m[3] } : { type: "", msg: headline };
}

const BADGE: Record<string, string> = { feat: "b-feat", fix: "b-fix", docs: "b-docs" };

// commits grouped by repo (order of newest commit), max 6 lines incl. repo headers
function commitRows(commits: any[], now: Date): string {
  const groups = new Map<string, any[]>();
  for (const c of commits) groups.set(c.repo, [...(groups.get(c.repo) ?? []), c]);
  let out = "", y = 262, lines = 0;
  for (const [repo, cs] of groups) {
    if (lines + 2 > 6) break;
    out += `<text class="repo" x="342" y="${y}">${esc(cut(repo, 40))}</text>\n`;
    y += 24; lines++;
    for (const c of cs) {
      if (lines >= 6) break;
      const { type, msg } = split(c.messageHeadline);
      const time = `<text class="date" x="802" y="${y}" text-anchor="end">${ago(c.committedDate, now)}</text>`;
      if (type) {
        out += `<rect class="${BADGE[type] ?? "b-other"}" x="350" y="${y - 12}" width="46" height="16" rx="3"/>` +
          `<text class="badge" x="373" y="${y}" text-anchor="middle">${esc(type.slice(0, 5).toUpperCase())}</text>` +
          `<text class="msg" x="406" y="${y}">${esc(cut(msg, 45))}</text>${time}\n`;
      } else {
        out += `<text class="msg" x="350" y="${y}">${esc(cut(msg, 52))}</text>${time}\n`;
      }
      y += 24; lines++;
    }
    y += 6;
  }
  return out;
}

// tsx runs .ts as CommonJS here, so no top-level await
async function main() {
  const now = new Date();
  const year = now.getUTCFullYear();
  const yearAgo = new Date(now.getTime() - 364 * 86_400_000).toISOString();
  const s = (await gql(STATS, { login, from: `${year}-01-01T00:00:00Z`, yearAgo })).user;
  const days: number[] = s.calendar.contributionCalendar.weeks
    .flatMap((w: any) => w.contributionDays.map((d: any) => d.contributionCount));
  const c = (await gql(COMMITS, { login, id: s.id })).user;

  const commits = c.repositories.nodes
    .flatMap((r: any) =>
      (r.defaultBranchRef?.target?.history?.nodes ?? []).map((n: any) => ({ repo: r.name, ...n })))
    .sort((a: any, b: any) => b.committedDate.localeCompare(a.committedDate))
    .slice(0, 6);

  const sum = (a: number[]) => a.reduce((x, y) => x + y, 0);
  const week = sum(days.slice(-7));
  const prev = sum(days.slice(-14, -7));
  let streak = 0;
  for (let i = days.length - 1 - (days[days.length - 1] === 0 ? 1 : 0); i >= 0 && days[i] > 0; i--) streak++;
  const last30 = days.slice(-30);
  const max = Math.max(1, ...last30);
  const spark = last30.map((n, i) => {
    const h = n ? Math.max(2, Math.round((n / max) * 34)) : 0;
    return `<rect class="sp" x="${(592 + i * 7.4).toFixed(1)}" y="${100 - h}" width="5" height="${h}" rx="1"/>`;
  }).join("");

  const data: Record<string, string> = {
    uptime: hello ? uptime(hello) : "[KEVIN: datum]",
    since: hello ?? "[KEVIN: datum]",
    repos: String(s.repositories.totalCount),
    year: String(year),
    commits: s.contributionsCollection.totalCommitContributions.toLocaleString("en-US"),
    week: String(week),
    trend: prev ? `${week >= prev ? "▲" : "▼"} ${Math.abs(Math.round((week / prev - 1) * 100))}%` : "",
    streak: String(streak),
    spark,
    commit_rows: commitRows(commits, now),
    updated: now.toISOString().slice(0, 16).replace("T", " "),
  };

  const svg = readFileSync("card.template.svg", "utf8").replace(/\{\{(\w+)\}\}/g, (_, k) => {
    if (!(k in data)) throw new Error(`no value for {{${k}}}`);
    return data[k];
  });
  const out = process.argv[2] ?? ".";
  writeFileSync(`${out}/card.svg`, svg);
  // dark copy for <picture>: make the dark-mode block unconditional
  writeFileSync(`${out}/card-dark.svg`, svg.replace("@media (prefers-color-scheme:dark){", "@media all{"));
  // raw values for panel.py
  writeFileSync(`${out}/card.json`, JSON.stringify({
    uptime: data.uptime, since: data.since, repos: data.repos, year: data.year, commits: data.commits,
    week: data.week, trend: data.trend, streak: data.streak, updated: data.updated,
    latest: commits.slice(0, 5).map((c: any) => ({ repo: c.repo, msg: c.messageHeadline, ago: ago(c.committedDate, now) })),
  }, null, 1));
  console.log({ ...data, spark: "…", commit_rows: "…" });
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
