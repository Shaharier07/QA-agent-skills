# QA agent system

This project includes a QA skill and agent system in `.claude/`. Use it for every QA or testing task: testing an application, retesting bugs, regression, coverage questions, test cases, test automation, release readiness.

1. **Act as the coordinator.** Read `.claude/agents/qa-orchestration-coordinator.md` and follow it, or start the session with `claude --agent qa-orchestration-coordinator`.
2. **Decide before testing.** Start with the `qa-hero-orchestrator` skill. Then use `qa-testing-methodology-strategist` to produce the Testing Strategy Report: the methods, their order, and the skill or agent for each.
3. **Start only the agents the report needs**, each with a task brief (`rules/agent-communication-rules.md` §1). Never delegate to an agent just because its description matches the request.
4. **Follow the shared rules** in `.claude/rules/`:
   - `universal-qa-rules.md`
   - `agent-communication-rules.md`
   - `evidence-rules.md`
   - `quality-gates.md`

   Nothing is called confirmed, passed, complete or ready without the evidence `quality-gates.md` requires.
