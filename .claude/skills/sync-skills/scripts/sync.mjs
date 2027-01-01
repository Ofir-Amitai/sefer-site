#!/usr/bin/env node
/**
 * Pull-only: SupportCloudial/cloudial-skills → local skills (additive by default).
 *
 * Default: never overwrite existing local skill files. New hub skills (and
 * missing files inside existing skills) are copied. Overlaps where hub differs
 * are reported as needsMerge for the agent to merge (project-primary).
 *
 * Usage: node sync.mjs [--project <dir>] [--replace]
 * Env: CLOUDIAL_SKILLS_PATH = local hub checkout (skills/ or repo root)
 */
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  cpSync,
  existsSync,
  lstatSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  rmSync,
  statSync,
} from "node:fs";
import { homedir } from "node:os";
import { dirname, join, relative, resolve } from "node:path";

const HUB_REPO = "https://github.com/SupportCloudial/cloudial-skills.git";
const HUB_BRANCH = "main";
const CACHE = join(homedir(), ".claude", "cloudial-skills-cache");

function die(msg, code = 1) {
  console.error(msg);
  process.exit(code);
}

function parseArgs(argv) {
  let project = process.cwd();
  let replace = false;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--project" && argv[i + 1]) {
      project = resolve(argv[++i]);
    } else if (argv[i] === "--replace") {
      replace = true;
    }
  }
  return { project, replace };
}

function skillNames(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((n) => {
    try {
      return (
        statSync(join(dir, n)).isDirectory() &&
        existsSync(join(dir, n, "SKILL.md"))
      );
    } catch {
      return false;
    }
  });
}

function runGit(args, opts = {}) {
  return spawnSync("git", args, {
    encoding: "utf8",
    stdio: ["ignore", "pipe", "pipe"],
    ...opts,
  });
}

function resolveHubSkillsDir() {
  const envPath = process.env.CLOUDIAL_SKILLS_PATH;
  if (envPath) {
    const p = resolve(envPath);
    const candidates = [p, join(p, "skills")];
    for (const asSkills of candidates) {
      if (skillNames(asSkills).length) {
        return { dir: asSkills, source: `CLOUDIAL_SKILLS_PATH:${asSkills}` };
      }
    }
    die(
      `CLOUDIAL_SKILLS_PATH set but no skills found at ${p} (expected skills/ or hub root).`,
    );
  }

  mkdirSync(join(homedir(), ".claude"), { recursive: true });
  const gitDir = join(CACHE, ".git");
  let r;
  if (existsSync(gitDir)) {
    r = runGit(["-C", CACHE, "fetch", "--depth", "1", "origin", HUB_BRANCH]);
    if (r.status !== 0) {
      return { error: "auth", detail: (r.stderr || r.stdout || "").trim() };
    }
    r = runGit(["-C", CACHE, "reset", "--hard", `origin/${HUB_BRANCH}`]);
    if (r.status !== 0) {
      return { error: "auth", detail: (r.stderr || r.stdout || "").trim() };
    }
  } else {
    if (existsSync(CACHE)) rmSync(CACHE, { recursive: true, force: true });
    r = runGit([
      "clone",
      "--depth",
      "1",
      "--branch",
      HUB_BRANCH,
      HUB_REPO,
      CACHE,
    ]);
    if (r.status !== 0) {
      return { error: "auth", detail: (r.stderr || r.stdout || "").trim() };
    }
  }

  const dir = join(CACHE, "skills");
  if (!existsSync(dir)) die(`Hub clone missing skills/: ${dir}`);
  return { dir, source: `${HUB_REPO}@${HUB_BRANCH}` };
}

/** Project skill roots in order of preference. */
function projectRoots(project) {
  return [
    { kind: "claude", dir: join(project, ".claude", "skills") },
    { kind: "agents", dir: join(project, ".agents", "skills") },
  ];
}

function userSkills() {
  return join(homedir(), ".claude", "skills");
}

/** Prefer existing project roots: .claude/skills > .agents/skills. Create under .claude if needed. */
function resolveDest(project, name) {
  const roots = projectRoots(project);
  const userSkill = join(userSkills(), name);

  const hits = roots
    .map((r) => ({ path: join(r.dir, name), kind: r.kind }))
    .filter((h) => existsSync(h.path));

  const skipped = [];
  if (existsSync(userSkill)) skipped.push({ path: userSkill, kind: "user" });

  if (hits.length) {
    skipped.push(...hits.slice(1));
    return { ...hits[0], existed: true, skippedDuplicates: skipped };
  }

  const root = roots.find((r) => existsSync(r.dir)) ?? roots[0];
  mkdirSync(root.dir, { recursive: true });
  return {
    path: join(root.dir, name),
    kind: root.kind,
    existed: false,
    skippedDuplicates: skipped,
  };
}

function walkFiles(root) {
  const out = [];
  if (!existsSync(root)) return out;
  const stack = [root];
  while (stack.length) {
    const cur = stack.pop();
    for (const name of readdirSync(cur)) {
      const p = join(cur, name);
      const st = statSync(p);
      if (st.isDirectory()) stack.push(p);
      else if (st.isFile()) out.push(p);
    }
  }
  return out;
}

function fileHash(path) {
  return createHash("sha256").update(readFileSync(path)).digest("hex");
}

function copySkillReplace(src, dest) {
  mkdirSync(dest, { recursive: true });
  cpSync(src, dest, { recursive: true, force: true });
}

/**
 * Additive sync into an existing skill dir.
 * - Missing hub files → copy
 * - Existing files with different content → leave local; record as differ
 * - Identical content → unchanged
 * Never deletes local-only files.
 */
function syncSkillAdditive(src, dest) {
  const added = [];
  const differ = [];
  const unchanged = [];

  for (const srcFile of walkFiles(src)) {
    const rel = relative(src, srcFile);
    const destFile = join(dest, rel);
    if (!existsSync(destFile)) {
      mkdirSync(dirname(destFile), { recursive: true });
      cpSync(srcFile, destFile);
      added.push(rel.replace(/\\/g, "/"));
      continue;
    }
    if (fileHash(srcFile) === fileHash(destFile)) {
      unchanged.push(rel.replace(/\\/g, "/"));
    } else {
      differ.push(rel.replace(/\\/g, "/"));
    }
  }

  return { added, differ, unchanged };
}

function main() {
  const { project, replace } = parseArgs(process.argv.slice(2));
  const hub = resolveHubSkillsDir();
  if (hub.error === "auth") {
    console.log(
      JSON.stringify(
        {
          ok: false,
          error: "auth",
          message:
            "Cannot read Cloudial hub (GitHub auth or access). Log in, then re-run.",
          detail: hub.detail,
          hints: [
            "Need Read access to SupportCloudial/cloudial-skills",
            "Run: gh auth login",
            "Or: git credential / SSO as needed",
            "Or set CLOUDIAL_SKILLS_PATH to a local hub checkout",
            "Confirm login, then invoke sync-skills again",
          ],
        },
        null,
        2,
      ),
    );
    process.exit(2);
  }

  const mode = replace ? "replace" : "additive";
  const hubNames = skillNames(hub.dir);
  const created = [];
  const updated = [];
  const needsMerge = [];
  const unchangedSkills = [];
  const duplicateWarnings = [];

  for (const name of hubNames) {
    const dest = resolveDest(project, name);
    const srcSkill = join(hub.dir, name);

    if (!dest.existed || replace) {
      copySkillReplace(srcSkill, dest.path);
      (dest.existed ? updated : created).push({
        name,
        path: dest.path,
        kind: dest.kind,
        mode: dest.existed ? "replace" : "create",
      });
    } else {
      const result = syncSkillAdditive(srcSkill, dest.path);
      if (result.differ.length) {
        needsMerge.push({
          name,
          path: dest.path,
          kind: dest.kind,
          hubPath: srcSkill,
          addedFiles: result.added,
          differFiles: result.differ,
        });
      } else if (result.added.length) {
        updated.push({
          name,
          path: dest.path,
          kind: dest.kind,
          mode: "additive-files",
          addedFiles: result.added,
        });
      } else {
        unchangedSkills.push(name);
      }
    }

    for (const d of dest.skippedDuplicates) {
      if (name === "sync-skills" && d.kind === "user") continue;
      duplicateWarnings.push({
        name,
        updated: dest.path,
        skipped: d.path,
      });
    }

    // Refresh personal bootstrap from the **project** copy (not hub), so
    // the additive protocol is what `~/.claude/skills/sync-skills` runs.
    // Skip a symlinked personal copy: it points into a hub checkout.
    if (name === "sync-skills") {
      const userSkill = join(userSkills(), "sync-skills");
      if (
        existsSync(userSkill) &&
        !lstatSync(userSkill).isSymbolicLink() &&
        resolve(userSkill) !== resolve(dest.path)
      ) {
        copySkillReplace(dest.path, userSkill);
      }
    }
  }

  const localProject = new Set(
    projectRoots(project).flatMap((r) => skillNames(r.dir)),
  );
  const hubSet = new Set(hubNames);
  const localOnly = [...localProject].filter((n) => !hubSet.has(n)).sort();

  console.log(
    JSON.stringify(
      {
        ok: true,
        mode,
        source: hub.source,
        project,
        created: created.map((c) => c.name),
        updated: updated.map((u) => u.name),
        needsMerge: needsMerge.map((n) => n.name),
        unchanged: unchangedSkills,
        createdDetail: created,
        updatedDetail: updated,
        needsMergeDetail: needsMerge,
        localOnly,
        duplicateWarnings,
        noteAdditive:
          mode === "additive"
            ? "Existing skill files were not overwritten. For needsMerge skills, merge hub-unique content into local (project-primary). Use --replace only when intentionally wiping local skill files with hub."
            : "Replace mode overwrote hub-overlapping files. Local-only files inside skill folders were kept.",
        noteLocalOnly:
          "These exist only locally (not in Cloudial hub). Delete if unused; keep if you still use them.",
      },
      null,
      2,
    ),
  );
}

main();
