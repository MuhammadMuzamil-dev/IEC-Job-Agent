# Follow-up Experiments and Search Tool Inspection

**Date:** 25 December 2026  
**Repository:** IEC-Job-Agent  
**Branch:** main  
**Purpose:** Record the updated-profile experiments and inspect why the agent struggled to find a suitable junior JavaScript/MERN role.

## 1. Experiment 2 — Updated profile, restrictive search terms

The updated profile was read successfully.

Search calls observed:
- `mern remote pakistan` — no jobs found
- `react remote pakistan` — no jobs found
- `react junior remote` — jobs returned, but the visible example was unrelated (QA / Product Manager)
- `node remote pakistan` — no jobs found
- `javascript remote pakistan` — jobs returned, including a Senior Angular Developer result
- `node junior remote` — no jobs found
- `remote junior javascript` — no jobs found

The agent then returned `Stopped: too many steps.`

### Interpretation

The run exhausted the configured agent loop. In `agent.py`, `run_agent()` defaults to `max_steps=8`. The run used one profile-read call and seven search calls, consuming all eight model/tool-loop iterations before a final response could be produced.

No suitable job was established and no application draft was confirmed for this run.

## 2. Experiment 3 — Updated profile, broad search terms

Prompt strategy: use broad keywords only, search at most three times, reject unrelated QA/Product Manager and senior Angular roles, and do not save an application if no suitable job exists.

Observed tool calls:
- `read_profile({})` — successful
- `search_jobs(keyword="React")`
- `search_jobs(keyword="Node.js")`
- `search_jobs(keyword="JavaScript")`

The agent completed the run and concluded that no suitable junior/entry-level role was found among the returned results. It reported React Native, senior Node.js/backend, and mid/senior JavaScript roles rather than a suitable junior MERN/web-development match.

No application was saved, as instructed.

**Output visibility note:** The terminal preview is not the complete search result. In `agent.py`, the print statement displays only `result[:200]`, but the complete result string is appended to the model's tool message. Therefore, the visible terminal trace alone does not show every job returned.

## 3. Source-code inspection

### `agent.py`

- The system rules ask the model to read the profile, search for jobs, choose the best match, draft a short honest letter, and save it.
- The loop has a default maximum of 8 iterations: `run_agent(question, max_steps=8)`.
- Each loop iteration makes one model request. A tool call is executed and its result is returned to the model for the next iteration.
- Terminal output prints only the first 200 characters of each tool result. This is a display preview, not the full tool payload.
- The model receives the full returned tool result, not merely the 200-character preview.

### `tools.py` — current `search_jobs()` behavior

The function sends a GET request to:

`https://himalayas.app/jobs/api/search`

with:
- `q=keyword`
- `country=PK`

It then:
- excludes job titles containing `18+`;
- keeps only the first 6 returned jobs;
- gives the model each job's title, company, seniority, URL, and only the first 300 characters of its excerpt.

It does not currently pass the full job description or several useful metadata fields to the agent.

## 4. Read-only API verification

A direct read-only request was run from the project environment for `q=React` and `country=PK`.

Observed at the time of this test:
- HTTP status: 200
- Top-level response keys included `comments`, `updatedAt`, `offset`, `limit`, `totalCount`, and `jobs`.
- The response contained 20 job objects for the first page, with `offset=0`, `limit=20`, and `totalCount=115`.
- The first job object included fields such as `title`, `excerpt`, `companyName`, `employmentType`, `seniority`, `locationRestrictions`, `categories`, `description`, `pubDate`, `expiryDate`, `applicationLink`, and `guid`.
- The sample job's full `description` was 2,503 characters, while the current tool sends only up to 300 characters of the excerpt.
- The sample job's `locationRestrictions` was `["Pakistan"]`; its categories identified it as a React Native/mobile role, not a standard MERN web-development role.
- The sample description stated a requirement of 2 years of professional React Native experience.

These are observations from one live API response, not permanent guarantees about the API or the job market. Result counts and listings can change.

## 5. Main findings

1. The second run hit the 8-iteration loop limit because the model attempted too many searches.
2. The third run completed within the loop limit, showing that broad one-word searches return results more reliably than the previous combined search phrases.
3. The search tool is the larger technical limitation: it discards the full description and important metadata before the model evaluates a job.
4. The tool limits each keyword search to 6 jobs even though the API response reports additional matching results.
5. The agent cannot reliably check mandatory requirements, location restrictions, employment type, application links, dates, or technology category when those fields are omitted from the tool output.
6. The prompt cannot recover information that `search_jobs()` never provides to the model.

## 6. Recommended next technical improvement

Before changing the agent prompt again, improve and test `search_jobs()` so its output includes:
- full job description (with a sensible length cap);
- employment type and seniority;
- location restrictions and timezone restrictions;
- categories;
- application link and canonical job URL;
- publication and expiry dates;
- salary fields when available.

Then evaluate whether the result cap and API pagination should be configurable. Only after the tool returns sufficient evidence should the agent rank jobs and decide whether an application draft is justified.

## 7. Current status

- Baseline profile and first-run evaluation: committed and pushed in commit `7be2d67`.
- Updated `profile.md`: present locally from the second experiment; not yet committed in the recorded workflow.
- Experiment 2 and Experiment 3: completed and documented here.
- Source code: inspected only; no source-code modifications made.
- Direct API checks: read-only; no files or application records were changed by those checks.
- No application was saved during Experiment 3.
