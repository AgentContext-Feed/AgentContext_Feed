---
id: "014"
title: "Changelog: Gemini API removes Agent.base_environment on 2027-01-15; renaming it to environment shares one sandbox across users"
date: "2026-12-31"
type: "changelog"
tags: ["gemini-api", "changelog", "deprecation"]
target: "llm_agents_tool_use"
priority: "high"
token_density: "high"
---

context: Gemini API v1beta managed agents. On 2026-12-22 Google released versioned Agent templates (/v1beta/agents/templates), PATCH /v1beta/agents/{id}, and persistent agent-owned environments (environment and environment_id on Agent). Agents created with environment or from a template provision one persistent sandbox reused across interactions: omit environment on interactions.create to resume it; deleting the agent deletes its owned environment.

problem_or_change: Agent.base_environment is deprecated and scheduled for removal on 2027-01-15. Existing base_environment calls keep working unchanged during the transition window but cannot be combined with environment or template on the same create call. The replacement is not a rename: base_environment forked a fresh sandbox per interaction, while environment binds a single persistent filesystem to the agent, so renaming the field on a multi-user or multi-tenant agent makes every user share one sandbox and one filesystem.

safe_fix_or_replacement: Classify each agent before 2027-01-15. Single-user or internal persistent agent: replace base_environment with environment on agents.create, store agent.environment_id, omit environment on interactions.create to resume the bound sandbox. Multi-user or multi-tenant agent: move the definition to a versioned Agent template and create one agent per user or tenant from template@version, so each gets an isolated environment_id; never rename in place on a shared agent. Remove every base_environment occurrence before the removal date; do not combine it with environment or template during migration.

verification: pass=zero base_environment occurrences in code and stored agent definitions; two test tenants instantiated from the same template return distinct environment_id values and cannot read each other's files; a single-user agent resumes the same environment_id when environment is omitted on interactions.create; fail=any remaining base_environment after 2027-01-15, one shared environment_id across tenants, or base_environment combined with environment/template on one create call.

source: https://ai.google.dev/gemini-api/docs/changelog#12-22-2026
