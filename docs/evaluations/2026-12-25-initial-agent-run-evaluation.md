# Initial Job Agent Run — Evaluation Record

**Date:** 25 December 2026  
**Experiment:** Baseline run using the initial personal profile  
**Repository:** IEC-Job-Agent  
**Status:** First run completed; evaluation recorded before profile improvements

## 1. Purpose

This document records the first end-to-end run of the mentor-provided Job Agent starter project. It preserves the initial profile, the job selected by the agent, the generated application draft, the tracker entry, and the issues identified during manual comparison. This is the baseline against which a later improved-profile run can be compared.

## 2. Profile used for the baseline run

The following profile was used as supplied for this experiment:

- **Name:** Muhammad Muzamil
- **Location:** Lahore, Pakistan (looking for remote work)
- **Target:** Full Stack developer jobs
- **Skills listed:** JavaScript, React-JS, Expressjs, MongoDB, NodeJS, Tailwind-CSS
- **Project listed:** StudyDesk LMS Portal/Software built with MERN Stack
- **Experience stated:** 1 year Frontend and 6 months Backend Experience
- **Languages:** Urdu, English

This is a record of what the profile stated at the time of the run, not an independent verification of employment history, skill proficiency, or project completion status.

## 3. Execution record

**Command used:**

```powershell
uv run agent.py
```

**Default user request:**

> Find one job that fits my profile and draft an application for it.

The terminal trace showed this tool sequence:

1. `read_profile({})` — the agent read the profile.
2. `search_jobs({'keyword': 'full stack'})` — the agent searched jobs using the keyword “full stack”.
3. `save_application(...)` — the agent saved an application draft for LetHub.

The terminal's displayed search result was truncated. Its visible portion showed a Full-Stack AI Engineer result at Pavago, while the subsequent save operation and final answer identified a LetHub role. Because the search-result preview was truncated, this record does not assume that LetHub was absent from the complete search results.

## 4. Job selected by the agent

| Field | Agent's result |
|---|---|
| Company | LetHub |
| Job title | Intermediate Full-Stack Software Developer |
| Level | Mid-level / Intermediate |
| Source | Himalayas |
| Job URL | https://himalayas.app/companies/lethub/jobs/intermediate-full-stack-software-developer |
| Tracker status | draft |
| Tracker date | 2026-12-25 |

**Agent's stated reasons for selection:**

- JavaScript, React-JS, Expressjs, NodeJS, MongoDB and Tailwind-CSS were present in the profile.
- The StudyDesk LMS MERN project was treated as relevant full-stack project experience.
- The role was described as remote and suitable for a Lahore-based candidate seeking remote work.

## 5. Generated application draft

The agent created:

`applications/lethub-intermediate-full-stack-software-developer.md`

The saved draft stated that the applicant had one year of frontend experience and six months of backend experience, referenced the StudyDesk LMS MERN project, and expressed interest in LetHub's Intermediate Full-Stack Software Developer role.

It also stated:

> While I have solid fundamentals in React, Node and MongoDB, I am quick to learn new frameworks such as Angular or Django if required.

This is retained as the original experimental output. It has not been treated as a final, verified job application and was not sent to the employer.

## 6. Application tracker entry

The agent created/updated:

`applications/tracker.csv`

Recorded row:

| Date | Company | Job | URL | Status |
|---|---|---|---|---|
| 2026-12-25 | LetHub | Intermediate Full-Stack Software Developer | https://himalayas.app/companies/lethub/jobs/intermediate-full-stack-software-developer | draft |

The tracker status is **draft**. No application submission was performed.

## 7. Manual comparison against the job requirements

The LetHub job description lists these requirements:

| Job requirement | Evidence in the profile used | Baseline assessment |
|---|---|---|
| 3+ years of full-stack web development experience | Profile states 1 year frontend and 6 months backend | Does not demonstrate the stated 3+ years full-stack requirement |
| Angular 6+ web application development | React-JS is listed; Angular is not listed | Not evidenced in the profile |
| JavaScript proficiency | JavaScript is listed | Profile-level match |
| REST API development using Node.js + Express | NodeJS and Expressjs are listed | Related technologies match; depth of REST API experience is not established by this profile |
| Relational databases (MySQL and PostgreSQL) | MongoDB is listed | Relational database experience is not evidenced |
| Linux environment | Not listed | Not evidenced in the profile |

**Important distinction:** “Not evidenced in the profile” does not prove that the applicant has no such experience. It means the submitted profile did not provide that evidence.

The job description also lists AWS, machine-learning models, OpenAI API, NLP, Python and PropTech experience under “Nice to have”. These are preferred extras, not the core mandatory requirements in the listing.

## 8. Issues and limitations identified

### 8.1 Job-fit assessment was too optimistic

The agent called the job a fit largely because several JavaScript/MERN-related technologies matched. It did not adequately weigh the stated 3+ years full-stack experience requirement and the Angular requirement.

### 8.2 Experience requirement was misstated

The agent's final answer described the role as typically expecting “2+ years” of professional experience. The job description reviewed for this evaluation explicitly states **3+ years of full-stack web development experience**. The agent should have reported the written requirement rather than generalizing.

### 8.3 Angular was treated too casually

The agent suggested that Angular could simply be learned if required. However, Angular 6+ web application development is listed as a requirement. The output should have clearly identified it as a significant gap in the profile evidence.

### 8.4 Django was introduced without support from the listing

The generated letter mentions Angular or Django. Django does not appear in the requirements reviewed for this LetHub listing. This makes that sentence generic and less tailored to the actual job.

### 8.5 Some technical matches need stronger evidence

The profile lists Node.js and Express, but does not explicitly describe REST API work. It lists MongoDB, while the role asks for relational databases such as MySQL and PostgreSQL. A technology-name match alone is not proof of equivalent experience.

### 8.6 Search and selection trace is incomplete in the terminal preview

The terminal displayed only a truncated portion of the job-search result. The visible excerpt showed a Pavago role, while the save operation selected LetHub. The complete search result was not preserved in the terminal excerpt, so the precise ranking/selection path cannot be reconstructed from this log alone.

## 9. Baseline conclusion

The first run demonstrates that the starter agent can read a profile, search for jobs, select a result, draft an application, and update a local tracker.

However, the LetHub selection was **not a strong match based on the evidence in the supplied profile**. The main issue was insufficient evaluation of seniority and mandatory technology requirements. The generated letter also included an unsupported Django reference and did not clearly disclose the major gaps.

This is a useful baseline experiment: the agent completed its workflow, but its job-fit reasoning needs improvement.

## 10. Planned follow-up experiment (not yet performed)

The next experiment will be performed only after this baseline record is committed.

Planned changes:

1. Refine the profile's target roles toward entry-level/junior MERN and Node.js opportunities, if that accurately reflects the applicant's intent.
2. Clarify whether the stated frontend/backend experience is professional, freelance, internship, or project-based, without exaggerating it.
3. Clarify the actual status and contribution in the StudyDesk LMS project.
4. Run the agent again with a more specific junior-role request.
5. Compare the second run with this baseline: job seniority, mandatory requirements, missing skills, relevance of the draft, and accuracy of the agent's explanation.
6. Record the second experiment in a separate evaluation file, preserving this first-run record unchanged.

## 11. Source and artifact references

- Job listing selected by the agent: https://himalayas.app/companies/lethub/jobs/intermediate-full-stack-software-developer
- Baseline profile: `profile.md`
- Generated draft: `applications/lethub-intermediate-full-stack-software-developer.md`
- Generated tracker: `applications/tracker.csv`
- Execution command: `uv run agent.py`

**Record integrity:** This document records the first run and its observed limitations. It does not claim that the application was sent, that the job was applied for, or that the profile's stated experience has been independently verified.
