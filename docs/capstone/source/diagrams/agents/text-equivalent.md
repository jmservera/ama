---
title: Runtime Agent Graph
description: Accessible text equivalent, evidence locators and limits for the agent, grounding and information-source graph on main page 15
ms.date: 2026-12-02
ms.topic: concept
---

## View And Reproduction

The graph shows the runtime agents of the Zava Forward demonstrator, the task
helpers beneath them, the sources that ground their answers and the other
information they read. It is drawn as editable native PowerPoint shapes on
S13 (main page 15), so the delivered deck holds no new image, catalog entry or
package member. The Mermaid source is [agent-graph.mmd](./agent-graph.mmd);
GitHub renders the same graph below.

```mermaid
flowchart LR
  subgraph SRC["Information sources"]
    LAW[("Law store<br/>16 sources, 1,313 provisions")]
    CASE[("Case information<br/>SQL, role-scoped")]
    DOCS[("Documents<br/>Blob uploads")]
    DM{{"Decision model<br/>Microsoft Decision 1.1"}}
  end
  EMP["Employee assistant"] --> STK["Stock prioritisation agent"]
  EMP --> ASM["Assessment preparation agent"]
  EMP --> FND["Funding evidence agent"]
  EMP --> WRK["Works and resident coordination agent"]
  EMP --> QLT["Quality evidence agent"]
  STK --> PRI["Priority suggestion"]
  ASM --> RDD["Read with AI"]
  ASM --> GAP["Check Documents for Gaps"]
  FND --> FDR["Draft application with AI"]
  WRK --> BRF["Briefing, message, summary"]
  QLT --> QES["Quality evidence suggestion"]
  LAW -. "cited provisions" .-> EMP
  CASE --> EMP
  CASE --> RES["Resident assistant"]
  DOCS --> RDD
  DOCS --> GAP
  DM --> GAP
  EMP -. spans .-> TEL[("Telemetry in Foundry")]
  RES -. spans .-> TEL
```

## Nodes And Names

| Node | Repository name and locator | Status label |
| --- | --- | --- |
| Employee assistant | Employee chat; `chat_routing.route_question` in `src/core` selects a specialist by explicit skill or bounded keywords, otherwise the General agent | Built; demo profile |
| Stock prioritisation agent | `AGENT_NAMES["stock-prioritisation"]` | Built |
| Assessment preparation agent | `assessment-preparation` | Built |
| Funding evidence agent | `funding-evidence` | Built |
| Works and resident coordination agent | `works-resident-coordination` | Built |
| Quality evidence agent | `quality-evidence`; live model leg not proved | Built; partly proved |
| General agent | Fallback when no specialist fits or the role does not permit one | Built |
| Resident assistant | Separate permissioned entry point; reads only the signed-in resident's own record | Built; unchanged by reference grounding |
| Priority suggestion, Read with AI, Funding draft, Briefing, Message, Summary | `LEGACY` tasks in `ai_registry.py` (`priority`, `read_document`, `funding_draft`, `briefing`, `message`, `summary`) | Built; role-scoped; release-gated |
| Check Documents for Gaps | `gap_check` task, one yes/no question per evidence kind to Microsoft Decision 1.1 | Built; abstains to a person |

The pairing of a helper with the nearest specialist is an explanatory grouping
for the slide. In the code the helpers are separate registered tasks with
their own roles and release records; a nested span does not make them
independently autonomous agents. Coding and research agents that helped build
the product are not part of this runtime graph.

## Sources And Grounding

| Source | What the agents use it for | Evidence and limit |
| --- | --- | --- |
| Law store | Official provisions cited by the five specialists and Employee chat; the saved document opens from a reference citation | `reference_grounding.py` in `src/core`; at most three provisions and 6,000 characters per turn. Counting `law-source-register.json` with `split_provisions` over the repository snapshots gives 16 sources and 1,313 provisions, and pull request #2709 reports the live store seeded with the same counts. The live count was not queried while authoring |
| Case information | Role-scoped case facts and workflow rules | Checked in code; grounding does not change permissions |
| Documents | Read with AI and the gap check read the permitted uploaded file | Held or intact material stays withheld unless an approved exception applies |
| Decision model | Typed probability per document-gap question | One recorded direct-client call, 44 tokens; accuracy and price unmeasured ([gap-check record](../../../../reference/research/issue-2618-gap-check-2026-11-30.md)) |
| Telemetry | Execution path, timing, outcome and available usage in Foundry | Traces do not prove an answer is correct or establish invoice cost |

References never establish resident consent, a case fact, an award or an
approval, and legal interpretation stays with a named human owner.
