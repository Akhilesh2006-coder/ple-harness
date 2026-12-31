# minimal: a short tool-calling loop on Gemini 3.8 Flash

The smallest complete harness in this repository (under 250 lines of code in
`serve.py`, built on `taskbridge.py`) and the easiest starting point for a
custom agent. It calls the Google-sponsored `google-cloud/gemini-3.8-flash`
model, so it needs no API key.

## How it works

`solve(session)` in `serve.py` implements the entire agent loop:

1. Sends a concise system prompt, the task instruction, and three tools (`bash`, `read_file`, and `write_file`).
2. Executes each tool call inside the task container via `session.exec`,
   `session.read_file`, or `session.write_file`, and returns the output to the
   model along with the remaining task time in minutes.
3. When the model responds without calling a tool, that response becomes
   `final_message`. If a response is empty or truncated at the token limit, the
   loop nudges the model to continue (up to `MAX_NUDGES = 3` times) and
   concatenates truncated replies.
4. Four minutes before the task deadline (`WRAP_UP_SEC`), any in-flight model call is cancelled and the model is asked for its final summary with `tool_choice="none"`.
5. Transient API failures (`429`, `5xx`, or dropped connections) are logged and retried with backoff (`RETRY_WAITS`, 5 seconds to 2 minutes, stopping before the wrap-up deadline) without polluting the conversation history. If the endpoint returns a `400` context-length error, the older half of long tool outputs is trimmed to the first 1,000 characters (`CUT_KEEP`) and the call is retried.

Every non-empty text response updates `session.final_message` so `taskbridge`
still sends the latest summary if the task is cancelled. Token usage is reported
after each call via `session.usage`. Assistant messages are appended via
`model_dump()` so provider-specific fields (like Gemini's thought signatures)
are preserved across turns.

| File | Purpose |
|---|---|
| `serve.py` | Agent loop and tool definitions |
| `keeper.py`, `filecheck.py`, `looker.py`, `docwork.py`, `finder.py`, `context.py`, `verify.py`, `review.py`, `register.py` | The switches below; not loaded when they are off |
| `taskbridge.py` | Serve protocol implementation (shared across Python samples) |
| `requirements.txt` | Pinned dependencies |
| `submission.yaml` | Model declaration, build command, and server startup command |

## The v2 switches

Set under `env` in `submission.yaml`. Each is off unless set to `"1"`. With all of them off, every request, command and log line is the one the original harness sends.

| Switch | What it adds |
|---|---|
| `STOP_GUARD` | When the model says it is done, `keeper.py` works out which files the task asks for and `filecheck.py` opens what was made. Anything missing, empty, unreadable, or named by the task but absent from the zip is sent back by name, at most three times. |
| `KEEPER` | After each turn, deliverables that open are copied to a scratch folder in the harness container. If a required one is later deleted, emptied, damaged, or loses over half its content, the last good version is put back and the model is told; writing the smaller version again is accepted. At the end, a required zip that is missing or broken is built from the best files. |
| `BUDGET` | Stops at `TOKEN_CEILING` (700000) tokens: input that was not read from the cache, plus output. Cached input is not counted. When only a fifth of it would be left after an uncached call, the conversation is saved to `/tmp/earlier_output/conversation.txt`, shortened to the task, the notes and the last exchanges, and the model is told to finish its files. Room for the closing summary is always kept. Output includes hidden thinking, which Gemini shows only in `total_tokens`. |
| `FORMATS` | One sentence in the system prompt: use a library for DOCX, XLSX, DXF and PDF, never hand-written format text. Without `STOP_GUARD`, it also sends back files that do not open. The libraries in `requirements.txt` are for the harness's own checks; the model's commands use what the task container has. Files whose text still holds a placeholder such as `{total_cost:,.2f}` are sent back too. |
| `VISION` | `view_image` (`looker.py`, `docwork.py`): a PDF page, an image, or a region of one given in fractions, as a PNG of at most `VIEW_EDGE` (1568) px a side. It is added to the end of the next request, up to three times until the model has written down what it shows, and never enters the conversation. A view that nearly repeats an earlier one is refused. At most `MAX_IMAGES` (20) per run and 6 at a time. If the endpoint refuses images the run goes on without them. |
| `INDEX` | `clause_search` (`finder.py`, `docwork.py`): from turn 0 the text of all PDF, DOCX, XLSX, DXF, TXT, MD, CSV and EML task files is read in the background into an SQLite full-text index on disk. Only the best 6 passages enter the conversation. Pages without text, images, CAD files and drawing sheets are listed in `/tmp/not_indexed.txt` in the task container. |
| `CONTEXT` | `context.py`: when the conversation reaches `COMPACT_AT` (120000) tokens, all long tool results but the newest 30% are cut at once, each saved first to `/tmp/earlier_output/` in the task container. Below that nothing old is changed, so the cached prefix holds. |
| `VERIFY` | `verify.py`: replaces the audit at the first finish. The model must run a check that opens the final files and prints `MEASURED` lines with values read from them. The harness sends it back, within the same three send-backs, when no such check ran, when it did not refer to a deliverable, when a line says FAIL, or when a deliverable changed afterwards. It cannot tell whether the check itself is right. |
| `REVIEWER` | `review.py`: once, when the files are there and open, a separate call without tools gets the task, the most related task files (up to 150,000 characters, chosen by the names and words the task uses), the draft and its closing message, and nothing of the conversation. Its points, at most 6, go to the model with the next send-back. Points whose quote is not in the records are dropped, and so are those that would reverse the main answer on scope alone. An answer that was cut off or failed is asked for once more with less thinking; if that fails too, the log says the draft was not reviewed. Skipped when little time or budget is left. `REVIEW_EFFORT` (medium) and `REVIEW_OUTPUT` (24000 tokens) set the first call. |
| `REGISTER` | `register.py`: when the task asks for a list of requirements by clause as an `.xlsx` or `.csv`, its rows are compared once with the clauses in the task's documents. The model gets the numbered clauses without a row, with one sentence of each (all of them in `/tmp/uncovered_requirements.txt`), and rows that cite a superseded document or a clause that is not there. The model is told to keep its rows and add to them; when it finishes again, earlier rows without a counterpart by document and clause, and those merged into one, are named once (all of them in `/tmp/earlier_rows.txt`), except those that were doubtful, and it puts them back or leaves them out on purpose. No model call. It cannot tell which clauses apply. The log gets the package as it was before the comparison (`tests/unpack_saved.py LOG FILE` restores it), the output tokens with thinking of each reply and, at the end, the rows, the seconds, the replies cut off and whether the work budget ended the run. |
| `SHELL_TEXT` | `shelltext.py`: inside `python3 -c "..."`, other double quotes and a heredoc with a bare `EOF`, bash turns `$395,000` into `95,000` and `$S_{DS}` into `{DS}` without an error. Before a command runs, a backslash is put before such a `$` (a digit follows and the command defines no function, or inside program text no such variable is set) and before backquotes inside program text. The result tells the model. Real variables, `$(...)`, single quotes and quoted heredocs are left alone. |
| `VALUES` | Needs `REGISTER`. With the comparison, and once more when the model finishes again, rows are named whose value does not occur in the clause they cite, as written, as a percentage, in words, or in feet for inches. Rows whose clause is not found in the text are skipped, so are values without a number. Nothing is changed by the harness. |
| `CLAIMS` | `claims.py`; turns `VERIFY` on and adds to it. Sent back, within the same three send-backs: a `MEASURED` line that says PASS while its value breaks its limit; a line typed into the command instead of computed; a statement in a deliverable or the reply that its own numbers contradict, such as `0.63 in <= 0.55 in (OK)`; and, when a task document publishes a verification example, a run that never printed `EXAMPLE` lines for it, or whose results differ by over 2 %, or whose published result is not in the document. It cannot tell whether a consistent calculation uses the right method. |

Tests, free and offline: `tests/run_all.sh PYTHON`, with a Python that has `requirements.txt` installed. `tests/replay_loop.py HARNESS RUNS_DIR` hashes the requests of replayed rollouts, to compare two harnesses. `tests/replay_gaps.py RUNS_DIR` shows what STOP_GUARD would say about each saved rollout's files. `tests/review_saved.py ROOT RUN...` shows what a REVIEWER call on a saved draft would cost, and makes it only with `--pay`.

## Customizing

Because the OpenAI SDK reads `OPENAI_BASE_URL` and `OPENAI_API_KEY` (which the evaluator sets for every model), you can switch to any model in [`docs/models.md`](../../docs/models.md) just by changing `model_api` in `submission.yaml`.

- For models with smaller context windows, set a lower `MAX_OUTPUT_TOKENS` (default `32000`) under `env:` in `submission.yaml`.
- To try it locally without a Google Cloud project for `kit/model_proxy`, set
  `model_api: gemini/gemini-3.8-flash` and put `GEMINI_API_KEY` in your
  environment or `--env-file`. That entry runs locally only; submit it with a
  `google-cloud/<id>` model.
- Always generate your `artifacts/` with the same `model_api` you submit.

To keep the code minimal, this starter omits task MCP tools (so `kit check` prints a warning at the `mcp` stage), streaming, and compaction into notes (it only cuts old tool results once the context is full). See [`custom-openai`](../custom-openai/) for a full harness with those features, or [`plan-verify`](../plan-verify/) for a multi-role planner/worker/verifier loop built on `minimal`.
