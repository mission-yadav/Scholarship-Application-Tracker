# AI usage log

Tool used: **Claude Code** (model: Claude Opus 5.6), 26 December 2026.

## Prompt

The project was requested with one prompt. Attached to it were screenshots of the assigned
problem statement and USN row, the instruction sheet and the report format:

> make this project according to these instructions [instruction.pdf] [AI Skill Lab Report
> format.docx] then make this report using latex and strictly follow the format and store it on
> desktop

Claude Code split the work into the steps of the problem statement (requirements, database,
application, testing, documentation, Git) and committed after each one.

## Errors in the AI-generated code and their fixes

| # | Error | How it was found | Fix |
|---|-------|------------------|-----|
| 1 | Parallel requests failed with `sqlite3.ProgrammingError: SQLite objects created in a thread can only be used in that same thread`. All 42 tests written until then passed. | Load test with 16 threads against a real server | Open the per-request connection with `check_same_thread=False` |
| 2 | The API sent `201 Created` before the row was committed, so an immediate read could return 404. | Code review, then a test with a delayed commit | `Depends(connection, scope="function")` |
| 3 | After saving a change, ticking "Yes, delete it" closed the delete panel. | Walkthrough in a real browser | Keep a permanent container for the success message |
| 4 | Streamlit accepted connections from the whole network. | Reading the start-up output | `server.address = "127.0.0.1"` |
| 5 | The provider's application count was displayed outside its card. | Looking at a screenshot | Show the count inside the metric |

Errors 1 to 3 have regression tests. Each was run against the old code to confirm that it fails there.
