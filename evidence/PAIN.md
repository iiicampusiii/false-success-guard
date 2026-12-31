# PAIN — false success signals

The complaint: a run reports that it succeeded, but the thing it was supposed to do never happened, and nobody is told. The success signal (exit code 0, "Ready", "delivered", no error) comes from a layer that did not perform the work.

Three distinct repos, four issues, all open, all with comment counts and dates.

## 1. anthropics/claude-code #90659 — "Backgrounded Bash commands can report a false "exit code 0" completion when the command actually failed"
URL: https://github.com/anthropics/claude-code/issues/90659
Created: 2026-08-29 · Comments: 7 · State: open

Complainer's own words: "both the task-completion notification's summary AND the tail of the tool's own captured output have, on at least three occasions this session, reported a successful completion ("exit code 0") for a command that had genuinely failed partway through — confirmed by reading the same log's own body, which shows a real error immediately before the false success line."

## 2. openai/codex #50333 — "[Windows][Dots] SSH denybin wrapper returns exit 0 without executing SSH; persists across permission-mode changes"
URL: https://github.com/openai/codex/issues/50333
Created: 2026-10-02 · Comments: 7 · State: open

Complainer's own words: "The wrapper prints literal backslash escape sequences and returns exit code 0, even though the requested remote command did not execute."

## 3. NousResearch/hermes-agent #84207 — "[Bug]: Interrupted turn (exit 130) delivers zero user feedback — silent death until user re-pings; no distinction between deliberate stop and client disconnect"
URL: https://github.com/NousResearch/hermes-agent/issues/84207
Created: 2026-08-12 · Comments: 13 · State: open

Complainer's own words: "the turn ends with reason=interrupted_by_user and no response is delivered to the user (response_len=0). The session appears dead and the user must re-ping it."

## 4. n8n-io/n8n #26797 — "Silent failure with AWS ElastiCache when Redis TLS disabled - pod healthy but app never fully starts"
URL: https://github.com/n8n-io/n8n/issues/26797
Created: 2026-03-09 · Comments: 5 · State: open

Complainer's own words: "the application silently fails to complete initialization while the pod remains reported as healthy. Health checks pass, so Kubernetes never restarts the pod."

## The pain in one sentence
Exit 0 and "healthy" are claims, not proof: the completion notification reported "exit code 0" for a command that genuinely failed, the wrapper returned exit 0 without executing SSH, an interrupted turn delivered zero feedback so the session looked dead, and a pod reported Ready while the app never fully started.