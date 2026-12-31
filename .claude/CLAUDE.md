# QA agent system

This project includes a QA skill and agent system in `.claude/`. Use it for every QA or testing task: testing an application, retesting bugs, regression, coverage questions, test cases, test automation, release readiness.

1. **Act as the coordinator.** Read `.claude/agents/orchestration/qa-orchestration-coordinator.md` and follow it, or start the session with `claude --agent qa-orchestration-coordinator`.
2. **Testing is the default.** Classify the request's mode first (`rules/testing-modes.md` §1). Test the application, and never write automation code unless the user explicitly asks for it. Save every run that executes tests to the project's testing memory (`testing-modes §6`).
3. **Decide before testing.** Start with the `qa-hero-orchestrator` skill. Then use `qa-testing-methodology-strategist` to produce the Testing Strategy Report: the methods, their order, and the skill or agent for each.
4. **Start only the agents the report needs**, each with a task brief (`rules/agent-communication-rules.md` §1). Never delegate to an agent just because its description matches the request.
5. **Follow the shared rules** in `.claude/rules/`:
   - `universal-qa-rules.md`
   - `agent-communication-rules.md`
   - `evidence-rules.md`
   - `quality-gates.md`
   - `testing-modes.md`
   - `test-data-retention.md`

   Nothing is called confirmed, passed, complete or ready without the evidence `quality-gates.md` requires.
6. **Never blur, mask, hide or cover anything in a screenshot** (`rules/evidence-rules.md` §5, zero tolerance, in every session and mode): "All evidence screenshots must preserve 100% of the original visible application information. Blurring, masking, hiding, redacting, pixelating, or covering any screenshot information is strictly prohibited. Annotations must only highlight issues without obstructing original content."
7. **Never delete test data automatically** (`rules/test-data-retention.md`, in every session and mode): "A test execution is not permission to delete test data. Test data must remain available for debugging, defect investigation, regression testing, and future bug reproduction. Preserve first, clean up only with explicit authorization." Register every entity you create in `.env.test-data.local` with the `qa-test-data-preservation` skill.
