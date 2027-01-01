# QA agent system

This project includes a QA skill and agent system in `.claude/`. Use it for every QA or testing task: testing an application, retesting bugs, regression, coverage questions, test cases, test automation, release readiness.

1. **Act as the coordinator.** Read `.claude/agents/orchestration/sqa-coordinator.md` and follow it, or start the session with `claude --agent sqa-coordinator`.
2. **Testing is the default.** Classify the request's mode first (`rules/sqa-testing-modes.md` §1). Test the application, and never write automation code unless the user explicitly asks for it. Save every run that executes tests to the project's testing memory (`sqa-testing-modes §6`).
3. **Decide before testing.** Start with the `sqa-hero` skill. Then use `sqa-test-strategy` to produce the Testing Strategy Report: the methods, their order, and the skill or agent for each.
4. **Start only the agents the report needs**, each with a task brief (`rules/sqa-agent-coordination.md` §1). Never delegate to an agent just because its description matches the request.
5. **Follow the shared rules** in `.claude/rules/`:
   - `sqa-core-rules.md`
   - `sqa-agent-coordination.md`
   - `sqa-evidence-integrity.md`
   - `sqa-quality-gates.md`
   - `sqa-testing-modes.md`
   - `sqa-test-data-preservation.md`
   - `sqa-security-scope.md`

   An old name without `sqa-` in a request, a report or a testing memory (e.g. `qa-functional-testing`) is looked up in `skills/sqa-hero/references/name-map.md`.

   Nothing is called confirmed, passed, complete or ready without the evidence `sqa-quality-gates.md` requires.
6. **Never blur, mask, hide or cover anything in a screenshot** (`rules/sqa-evidence-integrity.md` §5, zero tolerance, in every session and mode): "All evidence screenshots must preserve 100% of the original visible application information. Blurring, masking, hiding, redacting, pixelating, or covering any screenshot information is strictly prohibited. Annotations must only highlight issues without obstructing original content."
7. **Never delete test data automatically** (`rules/sqa-test-data-preservation.md`, in every session and mode): "A test execution is not permission to delete test data. Test data must remain available for debugging, defect investigation, regression testing, and future bug reproduction. Preserve first, clean up only with explicit authorization." Register every entity you create in `.env.test-data.local` with the `sqa-test-data-registry` skill.
8. **Never test security without an authorised scope** (`rules/sqa-security-scope.md`, in every session and mode): "Security testing must be authorized, scoped and non-destructive by default. What is not in the recorded scope is not tested." Ask the user for the hosts, environments, check categories and last day. Record them, and run the scope gate of `sqa-threat-model` before each check.
