// Fills card.template.svg with live GitHub data, writes card.svg + card-dark.svg.
// Run: ACCESS_TOKEN=... USER_NAME=... [HELLO_WORLD_DATE=YYYY-MM-DD] npx tsx scripts/update.ts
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

const STATS = `query($login: String!, $from: DateTime!) {
  user(login: $login) {
    id
    followers { totalCount }
    contributionsCollection(from: $from) { totalCommitContributions }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      nodes { stargazerCount }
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

// tsx runs .ts as CommonJS here, so no top-level await
async function main() {
  const now = new Date();
  const year = now.getUTCFullYear();
  const s = (await gql(STATS, { login, from: `${year}-01-01T00:00:00Z` })).user;
  const c = (await gql(COMMITS, { login, id: s.id })).user;

  const commits = c.repositories.nodes
    .flatMap((r: any) =>
      (r.defaultBranchRef?.target?.history?.nodes ?? []).map((n: any) => ({ repo: r.name, ...n })))
    .filter((x: any) => !x.messageHeadline.startsWith("Merge "))
    .sort((a: any, b: any) => b.committedDate.localeCompare(a.committedDate))
    .slice(0, 5);

  const data: Record<string, string> = {
    uptime: hello ? uptime(hello) : "[KEVIN: datum]",
    since: hello ?? "[KEVIN: datum]",
    repos: String(s.repositories.totalCount),
    year: String(year),
    commits: s.contributionsCollection.totalCommitContributions.toLocaleString("en-US"),
    stars: String(s.repositories.nodes.reduce((sum: number, r: any) => sum + r.stargazerCount, 0)),
    followers: String(s.followers.totalCount),
    updated: now.toISOString().slice(0, 10),
  };
  for (let i = 0; i < 5; i++) {
    const x = commits[i];
    const repo = x ? cut(x.repo, 18) : "";
    data[`c${i + 1}_repo`] = esc(repo);
    data[`c${i + 1}_msg`] = x ? esc(cut(x.messageHeadline, 50 - repo.length)) : "";
    data[`c${i + 1}_date`] = x ? x.committedDate.slice(5, 10) : "";
  }

  const svg = readFileSync("card.template.svg", "utf8").replace(/\{\{(\w+)\}\}/g, (_, k) => {
    if (!(k in data)) throw new Error(`no value for {{${k}}}`);
    return data[k];
  });
  writeFileSync("card.svg", svg);
  // dark copy for <picture>: make the dark-mode block unconditional
  writeFileSync("card-dark.svg", svg.replace("@media (prefers-color-scheme:dark){", "@media all{"));
  console.log(data);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
