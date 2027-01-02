import { mkdir, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const token = process.env.GITHUB_TOKEN;

if (!token) {
  console.log('GITHUB_TOKEN is not set; skipping GitHub data fetch.');
  process.exit(0);
}

const config = JSON.parse(await (await import('node:fs/promises')).readFile(resolve(root, 'profile/config.json'), 'utf8'));
const query = `
query ProfileData($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    login
    name
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100, orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        url
        description
        stargazerCount
        primaryLanguage { name color }
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount color } }
      }
    }
  }
}`;

const now = new Date();
const from = new Date(now);
from.setUTCFullYear(from.getUTCFullYear() - 1);
const response = await fetch('https://api.github.com/graphql', {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${token}`,
    'Content-Type': 'application/json',
    'User-Agent': 'hoangnhanx-profile-cards'
  },
  body: JSON.stringify({
    query,
    variables: { login: config.identity.username, from: from.toISOString(), to: now.toISOString() }
  })
});

if (!response.ok) throw new Error(`GitHub GraphQL returned ${response.status}: ${await response.text()}`);
const result = await response.json();
if (result.errors?.length) throw new Error(result.errors.map(error => error.message).join('\n'));
const user = result.data?.user;
if (!user) throw new Error(`GitHub user not found: ${config.identity.username}`);

const repositories = user.repositories.nodes;
const languageBytes = new Map();
let stars = 0;
for (const repository of repositories) {
  stars += repository.stargazerCount;
  for (const edge of repository.languages.edges) {
    const current = languageBytes.get(edge.node.name) ?? { name: edge.node.name, color: edge.node.color, size: 0 };
    current.size += edge.size;
    languageBytes.set(edge.node.name, current);
  }
}

const contributions = user.contributionsCollection;
const days = contributions.contributionCalendar.weeks.flatMap(week => week.contributionDays);
let currentStreak = 0;
for (let index = days.length - 1; index >= 0; index--) {
  if (days[index].contributionCount === 0) {
    if (index === days.length - 1) continue;
    break;
  }
  currentStreak++;
}
let longestStreak = 0;
let streak = 0;
let longestEndDate = null;
for (const day of days) {
  streak = day.contributionCount ? streak + 1 : 0;
  if (streak > longestStreak) {
    longestStreak = streak;
    longestEndDate = day.date;
  }
}

const data = {
  fetchedAt: now.toISOString(),
  login: user.login,
  followers: user.followers.totalCount,
  stats: {
    commits: contributions.totalCommitContributions,
    pullRequests: contributions.totalPullRequestContributions,
    issues: contributions.totalIssueContributions,
    stars,
    repositories: user.repositories.totalCount,
    contributions: contributions.contributionCalendar.totalContributions,
    currentStreak,
    longestStreak,
    longestStreakEndDate: longestEndDate
  },
  calendar: days,
  languages: [...languageBytes.values()].sort((a, b) => b.size - a.size),
  repositories: repositories.map(repository => ({
    name: repository.name,
    url: repository.url,
    description: repository.description,
    stars: repository.stargazerCount,
    language: repository.primaryLanguage?.name ?? 'Other'
  }))
};

const output = resolve(root, 'profile/data/github.json');
await mkdir(dirname(output), { recursive: true });
await writeFile(output, `${JSON.stringify(data, null, 2)}\n`);
console.log(`Saved GitHub profile data to ${output}`);
