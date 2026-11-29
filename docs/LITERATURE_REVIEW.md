# Preliminary literature and patent review of the research concepts (directive section 6)

**Status: preliminary, not systematic.** Date of the searches: 2026-11-29. This document does **not** confirm
that any concept is novel, and it is not legal advice or a freedom-to-operate opinion. The directive (section 6)
forbids calling a concept a novel invention until a systematic literature and patent review confirms it; this
review is the first step toward that, and its conclusion is that **none of the seven concepts can be called novel
on current evidence**.

## ملخص بالعربية

راجعنا الأفكار البحثية السبع في القسم 6 من التوجيه (الذاكرة الحيّة، محرك المستقبل الافتراضي، جواز الاستمرارية
الرقمي، المهارات الحاملة للدليل، الجهاز المناعي الرقمي، دَين الاستمرارية، اختبار الأعطال المركّبة) مقابل الأبحاث
المنشورة وبراءات الاختراع التي وجدناها بالبحث. النتيجة الصادقة:

* **لا يمكن وصف أي فكرة منها بأنها اختراع جديد.** لكل فكرة أعمال سابقة قريبة جدًا، بعضها منذ السبعينيات والتسعينيات
  (أنظمة صيانة الحقيقة 1979، الكود الحامل للبرهان 1997، الأنظمة المناعية الحاسوبية 1994، اختبار الأعطال المتعددة 2011).
* اسمان يتعارضان مع مصطلحات قائمة: "الجهاز المناعي الرقمي" (مصطلح Gartner منذ 2022) و"جواز المنتج الرقمي"
  (لائحة الاتحاد الأوروبي 2024/1781). يُفضَّل الإبقاء على الأسماء داخليًا مع ذكر هذا التعارض.
* ما قد يكون مساهمة هو **الجمع** بين هذه الأجزاء في منصة واحدة تعمل دون إنترنت مع موافقة بشرية وأدلة قابلة للتحقق،
  و**القياس** عليها. وهذا نفسه غير مؤكد، ويحتاج تقييمًا بنموذج حقيقي ومراجعة منهجية كاملة ومحاميًا مختصًا بالبراءات.
* هذه مراجعة أولية بالبحث بالكلمات المفتاحية، وليست مراجعة منهجية، ولم نحلّل مطالبات البراءات.

## Method

* Keyword web searches (general web, and Google Patents restricted searches) plus the reviewer's own knowledge of
  the literature. The exact queries are listed at the end. Results were read at the level of abstracts, search
  snippets and bibliographic records; full texts and patent claims were **not** analysed.
* Not done (needed for a systematic review): a registered protocol, database searches (ACM DL, IEEE Xplore, Scopus,
  arXiv; Google Patents, Espacenet, USPTO full text) with inclusion/exclusion criteria, two independent reviewers,
  citation chasing, claim charts by a patent professional. Candidate patent classes to search (to be confirmed by
  a professional): CPC G06F 11/36 (testing and debugging software), G06F 11/07 (responding to faults),
  G06F 8/65 (software updates), G06N 5/02 (knowledge representation).
* Bibliographic details below were checked against at least one bibliographic record; where sources disagreed
  (page ranges, counts), the disagreement is noted or the detail omitted.

## The platform as a whole

The overall loop (observe, analyse, plan, execute under control, verify, record knowledge) is the autonomic
computing loop described by Kephart and Chess ("The Vision of Autonomic Computing", IEEE Computer 36(1):41-50,
2003), usually called MAPE or MAPE-K. Repairing code from failing tests is automatic program repair (e.g. GenProg,
Le Goues et al., IEEE TSE 2012; recent model-based agents such as SWE-agent, NeurIPS 2024, and Agentless, 2024).
Patents also exist on self-healing software (US 7962798 "Methods, systems and media for software self-healing";
US 8924782 and US 9218254 "recovering an application from a fault or attack"; US 10073683, build-violation
detection and self-healing, where a remediation is applied after approval and later treated as self-healing once it
has succeeded often enough - a mechanism close to the platform's skill promotion). A 2026 review, "Engineering
Reliable Coding Agents: Evaluating and Operating the System Around the Model" (arXiv 2608.13867), argues - as this
project does - that reliability depends on the harness, memory and permissions around the model.

**Consequence:** the platform's loop, sandboxed verification, human approval and rollback are established ideas.
Nothing found combines *all* of: offline operation, content-hash-validated project memory, signed portable
knowledge, evidence-carrying skills, human approval bound to a digest, and a compound-failure benchmark - but a
combination of known parts is a weak claim and was not checked against patent claims.

## Concept by concept

### 6.1 Living System Memory

*What the platform does:* memory records with provenance, versions, contradiction links, validity tied to file
content hashes (stale when the file changes), full-text search (`memory/`, `twin/memory_sync.py`).

*Closest prior work:*
* Truth maintenance systems: Doyle, "A Truth Maintenance System", Artificial Intelligence 12(3), 1979 (records the
  reasons for beliefs and revises them when assumptions fail); de Kleer's assumption-based TMS (1986).
* Agent memory: MemGPT (Packer et al., 2023); Zep / Graphiti, "A Temporal Knowledge Graph Architecture for Agent
  Memory" (arXiv 2501.13956, 2025): facts carry validity periods and outdated facts are invalidated, not deleted -
  the same "history kept, current view filtered" policy as the platform's memory.
* Content-hash invalidation: build systems (e.g. "Build systems à la carte", Mokhov, Mitchell and Peyton Jones,
  ICFP 2018). Patent **US 6360358 B1** "Maintenance of code knowledge for up-to-date access thereof": derived code
  information is flagged invalid when the source code changes - very close to the platform's staleness rule.

*Verdict:* not novel as a mechanism. The research question in the directive (does memory stay accurate across long
change sequences?) is still worth measuring; the benchmark's long-horizon and staleness scenarios measure it only on
synthetic fixtures.

### 6.2 Counterfactual Future Engine

*What the platform does:* what-if scenarios (a module unavailable, a dependency removed, a file corrupted)
answered by running the project's tests on a sandboxed copy with the fault injected (`simulation/counterfactual.py`);
network and database outages are exercised only by the benchmark's fault scenarios, not per project.

*Closest prior work:* chaos engineering (Basiri et al., "Chaos Engineering", IEEE Software 33(3), 2016, Netflix);
lineage-driven fault injection (Alvaro, Rosen and Hellerstein, SIGMOD 2015), which reasons from correct outcomes to
the failures that could have prevented them; change impact analysis (Bohner and Arnold, 1996); mutation testing.

*Verdict:* not novel. The platform's version is pre-change, offline and per project; that is an application choice,
not an invention.

### 6.3 Digital Continuity Passport

*What the platform does:* a signed (Ed25519), schema-validated, versioned export of a project's identity,
structure, dependencies, recovery and verification knowledge (`continuity/`).

*Closest prior work:* SBOM formats (CycloneDX, SPDX); supply-chain attestations - in-toto (Torres-Arias et al.,
USENIX Security 2019), SLSA provenance, Sigstore; software catalogue descriptors (e.g. Backstage); runbooks.
Patents on signed manifests (US 7953980 B2, US 8601273 B2), on manifests checked before import (US 9542173 B2) and on
self-describing artifacts with signed dependency digests (US 7451435).

*Name collision:* the EU **Digital Product Passport** (Ecodesign for Sustainable Products Regulation (EU)
2024/1781) is a legal term for physical products. Using "passport" for software invites confusion.

*Verdict:* not novel as a format or mechanism; the content mix (recovery and verification procedures with evidence
references) is a design choice.

### 6.4 Proof-Carrying Skills

*What the platform does:* a skill carries its evidence (validation runs, preconditions, known failure modes,
versions); it is promoted only after verified use and never activated by an agent (`learning/`).

*Closest prior work:* the name follows proof-carrying code (Necula, POPL 1997), where code carries a machine-checkable
safety proof - the platform's skills carry **test evidence, not proofs**, so the name overstates the guarantee.
Skill libraries verified by execution: Voyager (Wang et al., 2023; skills are added only after self-verification);
SkillCraft (arXiv 2603.00718; only skills passing execution and verification are stored); a 2026 survey of agent
skills (arXiv 2605.07358) describes "survival checks" before a skill becomes reusable. Documentation of capabilities
and limits: model cards (Mitchell et al., FAT* 2019). The approval-then-self-healing patent above (US 10073683) is
also close.

*Verdict:* not novel; the name should be read as "evidence-carrying", and documents should say so.

### 6.5 Digital Immune System

*What the platform does:* rules over observed project state and behaviour (secrets, vulnerable dependencies,
dangerous patterns, integrity), findings with evidence, no automatic changes (`immune/`).

*Closest prior work:* Forrest, Perelson, Allen and Cherukuri, "Self-Nonself Discrimination in a Computer", IEEE
Symposium on Security and Privacy 1994; Kephart, "A Biologically Inspired Immune System for Computers" (1994); the
artificial immune systems literature.

*Name collision:* "digital immune system" is a Gartner term (Top Strategic Technology Trends for 2023) for a
combination of observability, testing, chaos engineering, SRE and supply-chain security - broadly what this
subsystem plus the platform's other parts do.

*Verdict:* not novel.

### 6.6 Continuity Debt

*What the platform does:* an experimental score from missing documentation, untested recovery, unverified backups,
unmanaged dependencies, missing ownership and restart knowledge (`immune/continuity_debt.py`), already labelled
experimental.

*Closest prior work:* technical debt (Cunningham, OOPSLA 1992 experience report) and its sub-types (documentation,
architecture, test debt); the truck factor (Avelino et al., "A Novel Approach for Estimating Truck Factors",
ICPC 2016); automated project health scores such as OpenSSF Scorecard (heuristic checks scored 0-10, arXiv
2208.03412), whose authors also stress that heuristics produce false positives and negatives.

*Verdict:* the specific combination of components looks uncommon, but a weighted checklist score is an established
form. It remains an **unvalidated** metric: no study of its reliability or usefulness has been done (the directive's
own condition).

### 6.7 Compound Failure Testing

*What the platform does:* the benchmark injects combinations of failures (crash at 9 points of the repair workflow,
two compound scenarios) and measures recovery, integrity and consistency (`benchmarks/`).

*Closest prior work:* **FATE and DESTINI** (Gunawi et al., NSDI 2011) systematically explore combinations of one, two
and three failures in cloud systems, with declarative recovery specifications - the closest prior work to this
concept. Yuan et al., "Simple Testing Can Prevent Most Critical Failures" (OSDI 2014) found that most production
failures in distributed data systems need multiple input events. Crash-consistency testing (ALICE, OSDI 2014;
CrashMonkey, OSDI 2018), deterministic simulation (FoundationDB), Jepsen. Patents: US 20150161025 A1 (injecting
several faults concurrently at chosen execution points), US 9842045 B2 (failure recovery testing framework for
microservices), US 7000141 B1 (simultaneous failures of groups of elements).

*Verdict:* not novel.

## What this means for the project

1. Documents keep calling these "concepts implemented as foundations", never inventions (RESEARCH_PLAN already does).
2. If a contribution is claimed later, the candidate is the **integration and its measured effect** (offline,
   human-governed, evidence-backed maintenance of real projects), and it needs: real-model evaluation (baseline B,
   blocked here), comparison with the prior systems above on shared tasks, external replication, a systematic review,
   and a patent professional.
3. The names "digital immune system", "passport" and "proof-carrying" collide with existing terms or overstate what is
   guaranteed; keep them as internal names with this caveat, or rename before any publication.

## Search log (2026-11-29)

General web: FATE and DESTINI NSDI 2011 · Zep Graphiti temporal knowledge graph agent memory · patent self-healing
software repair sandbox verification approval rollback · Voyager skill library · Gartner digital immune system ·
EU Digital Product Passport ESPR · "Engineering Reliable Coding Agents" arXiv · Necula proof-carrying code ·
Yuan OSDI 2014 · Forrest self-nonself 1994 · Kephart Chess autonomic computing · in-toto USENIX Security 2019 ·
Doyle truth maintenance system · Avelino truck factor · Basiri chaos engineering · Alvaro lineage-driven fault
injection · patent agent skill library test evidence · OpenSSF Scorecard.
Google Patents only: fault injection multiple simultaneous failures recovery · signed portable manifest
dependencies recovery export import · knowledge base facts invalidated when source file hash changes.
