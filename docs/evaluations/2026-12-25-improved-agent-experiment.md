# Improved Job Agent Experiment — Evaluation

**Date:** 25 December 2026  
**Experiment:** Improved search tool + updated candidate profile  
**Prompt:** Search at most three broad keywords (React, Node.js, JavaScript), prioritize junior/entry-level JavaScript web roles open to Pakistan, reject unrelated/senior roles, assess mandatory/preferred requirements, and save only a reasonably suitable draft.

## 1. Execution trace

The agent successfully:
1. Read the updated `profile.md`.
2. Searched `React`.
3. Searched `Node.js`.
4. Searched `JavaScript`.
5. Called `save_application` for Human Power BG's Full-Stack Node.js & React Developer role.

The enhanced `search_jobs()` output reported:
- React: 115 matching jobs overall; 20 on the returned API page; first 6 passed to the model.
- Node.js: 68 matching jobs overall; 20 on the returned API page; first 6 passed to the model.
- JavaScript: 160 matching jobs overall; 20 on the returned API page; first 6 passed to the model.

These counts are live API observations for this run, not permanent job-market counts. Later API pages were not searched.

## 2. Selected job

- **Company:** Human Power BG
- **Title:** Full-Stack Node.js & React Developer
- **Himalayas URL:** https://himalayas.app/companies/human-power-bg/jobs/full-stack-node-js-react-developer
- **Level:** Mid-level
- **Employment type:** Full Time
- **Location:** Open to candidates from all countries
- **Listed:** 22 August 2026
- **Apply before:** 19 January 2027

### Technology and work requirements stated in the listing

The listing describes work with:
- React / TypeScript
- Apollo GraphQL
- Node.js
- Hasura
- AWS Lambda
- PostgreSQL
- Python
- Airtable

It also calls for fluent English, remote-work readiness, a product-focused mindset, and comfort with low-code tools such as Hasura and Airtable. The page labels the role Mid-level. It does not state a specific minimum number of years in the visible requirements, so no numeric experience threshold is inferred here.

## 3. Profile-to-job comparison

| Requirement / area | Evidence in the profile used | Assessment |
|---|---|---|
| React | React.js listed; 1 year frontend experience stated | Relevant overlap |
| Node.js | Node.js and Express.js listed; 6 months backend experience stated | Relevant overlap |
| JavaScript | Listed | Match |
| Full-stack project exposure | StudyDesk LMS Portal, MERN stack | Relevant project evidence |
| TypeScript | Not listed | Not demonstrated |
| Apollo GraphQL / GraphQL | Not listed | Not demonstrated |
| Hasura | Not listed | Not demonstrated |
| AWS Lambda | Not listed | Not demonstrated |
| PostgreSQL | MongoDB listed, not PostgreSQL | Not demonstrated |
| Python | Not listed in the profile used for this run | Not demonstrated |
| Airtable / low-code tools | Not listed | Not demonstrated |
| Fluent English | Profile lists English, but fluency level is not specified | Needs verification |
| Remote-work readiness | Remote work preference stated | Preference is present; prior remote-work experience is not established |
| Seniority | Listing labels the role Mid-level; profile targets junior/entry-level | Level mismatch |

“Not demonstrated” means the profile supplied to the agent does not evidence the skill; it does not prove the candidate has never used it.

## 4. Application draft and tracker

The agent successfully saved:

`applications/human-power-bg-full-stack-node-js-react-developer.md`

It also appended this tracker entry:

| Date | Company | Job | Status |
|---|---|---|---|
| 2026-12-25 | Human Power BG | Full-Stack Node.js & React Developer | draft |

The draft accurately mentions the listed React, Node.js, Express.js and MERN project experience. However, it does not discuss the role's Mid-level classification or the unlisted technologies (TypeScript, Apollo GraphQL, Hasura, AWS Lambda, PostgreSQL, Python and Airtable). It is an experiment artifact only; it was not sent to the employer.

## 5. Runtime issue after saving

After the `save_application` tool returned success, `agent.py` attempted to print the final answer. Windows PowerShell's active CP1252 output encoding could not encode the non-breaking hyphen character U+2011 in the generated response, causing:

`UnicodeEncodeError: 'charmap' codec can't encode character '\u2011'`

The process therefore exited with code 1 during final terminal printing. This occurred **after** the draft and tracker were saved. The saved artifacts were independently inspected and confirmed to exist.

For future runs in PowerShell, use UTF-8 output:

```powershell
$env:PYTHONIOENCODING = "utf-8"
uv run agent.py "your prompt"
```

This avoids the Windows console encoding issue. Do not repeat this exact run merely to clear the traceback, because the draft already exists and a rerun can append another tracker row.

## 6. Evaluation and conclusion

The enhanced search tool successfully passed more detailed job evidence to the agent, and the agent completed three searches and saved an application draft. However, the selected job was Mid-level rather than junior/entry-level and listed several technologies not evidenced in the candidate profile. It had genuine overlap in React, Node.js and JavaScript, and its location restrictions were worldwide, but it was not a strong match for the stated target seniority.

This experiment demonstrates improvement in tool data quality and successful draft generation, but also shows that the agent's ranking/selection instructions are not sufficiently strict. The next step for this assignment should be to document this result, make one focused improvement to the decision rules or reject this job manually in the evaluation, then prepare the final assignment reflection. No further broad prompt experiments are required.

## 7. Safety and integrity notes

- The draft remains a local draft; no job application was submitted or sent.
- The application tracker has an entry for this job with status `draft`.
- The existing application artifacts were not removed or overwritten.
- The API calls were read-only searches.
- No API key or `.env` value is included in this record.
