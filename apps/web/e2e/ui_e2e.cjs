// Real browser against a real `yemendev serve`: every value the UI shows is checked against the API.
// Run through scripts/ui_e2e.py, which prepares a fresh data dir, two human tokens, a broken sample
// project and a human-authored plan, then starts the server.
const { chromium } = require("playwright");
const fs = require("fs");
const [, , base, aliceTok, bobTok, pid, shots, planFile] = process.argv;
const log = (...a) => console.log(...a);
const api = async (tok, path, opts = {}) => {
  const r = await fetch(base + "/api/v1" + path, { ...opts, headers: { Authorization: "Bearer " + tok, "Content-Type": "application/json" } });
  return r.json();
};
const fails = [];
const check = (cond, msg) => { if (!cond) fails.push(msg); log((cond ? "PASS " : "FAIL ") + msg); };

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const problems = [];
  page.on("console", (m) => { if (m.type() === "error" || /Content Security Policy/i.test(m.text())) problems.push(m.text()); });
  page.on("pageerror", (e) => problems.push("pageerror: " + e.message));
  const external = [];
  page.on("request", (r) => { if (!r.url().startsWith(base)) external.push(r.url()); });

  // 1. login form in Arabic, RTL by default
  await page.goto(base + "/");
  await page.waitForSelector("form.login");
  check(await page.evaluate(() => document.documentElement.dir) === "rtl", "default language is Arabic (dir=rtl)");
  await page.fill("input[type=password]", "ydv_not_a_real_token");
  await page.click("form.login button.primary");
  await page.waitForSelector("form.login .error");
  check((await page.textContent("form.login .error")).includes("غير صالح"), "invalid token shows Arabic error");
  await page.screenshot({ path: shots + "/01-login-ar.png" });

  await page.fill("input[type=password]", aliceTok);
  await page.click("form.login button.primary");
  await page.waitForSelector(".stats .stat");
  const st = await api(aliceTok, "/system/status");
  const statText = await page.textContent(".stats");
  const nf = new Intl.NumberFormat("ar");
  check(statText.includes(nf.format(st.counts.projects)) && statText.includes(nf.format(st.counts.evidence_records)), `dashboard numbers match API (projects=${st.counts.projects}, evidence=${st.counts.evidence_records})`);
  check((await page.textContent("main")).includes(st.sandbox.isolation_effective), `dashboard shows effective sandbox backend '${st.sandbox.isolation_effective}'`);
  const res = st.resources;
  const resCard = page.locator("main .card", { hasText: "استهلاك الموارد" });
  check(await resCard.locator("tbody tr").count() === 6 && (await resCard.textContent()).includes(nf.format(st.resources.cpus)),
    `dashboard shows measured resource usage (db ${res.database_bytes} B, ${res.cpus} CPUs)`);
  const readyCard = page.locator("main .card", { hasText: "جاهزية الاستعادة" });
  const readyApi = await api(aliceTok, "/continuity/readiness");
  await readyCard.locator(".badge").first().waitFor();
  check((await readyCard.locator(".badge").first().textContent()) === readyApi.overall, `dashboard readiness '${readyApi.overall}' = API`);
  await page.screenshot({ path: shots + "/02-dashboard-ar.png", fullPage: true });

  // 2. language switch
  await page.click("header button:has-text('English')");
  check(await page.evaluate(() => [document.documentElement.dir, document.documentElement.lang].join()) === "ltr,en", "switching to English sets dir=ltr lang=en");
  await page.screenshot({ path: shots + "/03-dashboard-en.png", fullPage: true });
  await page.click("header button:has-text('العربية')");
  check(await page.evaluate(() => document.documentElement.dir) === "rtl", "switching back restores RTL");

  // 3. project: scan, graph
  await page.goto(base + "/app/#/projects/" + pid);
  await page.waitForSelector(".tabs");
  await page.click("button.primary:has-text('فحص')");
  await page.waitForSelector(".stats .stat");
  const graph = await api(aliceTok, `/projects/${pid}/graph`);
  const modulesShown = await page.locator(".stat", { hasText: "الوحدات" }).locator(".stat-v").textContent();
  check(modulesShown === nf.format(graph.nodes.length), `scan shows ${modulesShown} modules = API graph ${graph.nodes.length}`);
  await page.screenshot({ path: shots + "/04-project-scan-ar.png", fullPage: true });
  await page.click("button[role=tab]:has-text('رسم التبعيات')");
  await page.waitForSelector(".graph svg .node");
  const nodes = await page.locator(".graph svg .node").count();
  check(nodes === graph.nodes.length, `graph renders ${nodes} nodes = API ${graph.nodes.length}`);
  // regression: node boxes were drawn with the SVG default fill (black) because the CSS never matched
  const fills = await page.locator(".graph svg rect.node").evaluateAll((els) => els.map((e) => getComputedStyle(e).fill));
  check(fills.every((f) => f !== "rgb(0, 0, 0)" && f !== "black"), `graph nodes are styled, none drawn black (${[...new Set(fills)].join(" | ")})`);
  const target = graph.critical_modules[0] || graph.nodes[0];
  await page.locator(".graph svg g[role=button]", { has: page.locator(`title:text-is("${target}")`) }).click();
  await page.waitForSelector("main [data-testid=impact]");
  const imp = await api(aliceTok, `/projects/${pid}/impact?module=${encodeURIComponent(target)}`);
  const impRows = await page.locator("main [data-testid=impact] table tbody tr").count();
  check(impRows === imp.impacted.length && await page.locator(".graph svg rect.node.hit").count() === imp.impacted.filter((x) => graph.nodes.includes(x.module)).length,
    `failure propagation from '${target}': ${impRows} module(s) = API, highlighted in the graph`);
  await page.screenshot({ path: shots + "/05-graph-ar.png", fullPage: true });

  // 3b. every other project tab renders real data without an error box
  const tabs = { "المخاطر": `/projects/${pid}/risks`, "فحص المناعة": `/projects/${pid}/immune`, "دَين الاستمرارية": `/projects/${pid}/continuity-debt`, "الأعضاء": `/projects/${pid}/members`,
    "الثغرات": `/projects/${pid}/vulnerabilities`, "قائمة المكوّنات": `/projects/${pid}/sbom`, "سجلات الذاكرة": `/projects/${pid}/memory?limit=500`,
    "السجل": `/tasks?project_id=${pid}`, "نقاط الاستعادة": `/projects/${pid}/checkpoints`, "البنية": `/projects/${pid}/architecture` };
  for (const [label, path] of Object.entries(tabs)) {
    await page.click(`button[role=tab]:has-text('${label}')`);
    await page.waitForFunction(() => !document.querySelector("main [role=status]"));
    await page.waitForTimeout(150);
    const res = await fetch(base + "/api/v1" + path, { headers: { Authorization: "Bearer " + aliceTok } });
    check(res.ok && await page.locator("main .error").count() === 0, `tab '${label}' renders (API ${res.status})`);
  }
  const debt = await api(aliceTok, `/projects/${pid}/continuity-debt`);
  await page.click("button[role=tab]:has-text('دَين الاستمرارية')");
  await page.waitForSelector("main .notice");
  check((await page.textContent("main .notice")).includes("تجريبي") && (await page.locator("main table tbody tr").count()) === debt.components.length, `continuity debt marked experimental, ${debt.components.length} components`);
  await page.screenshot({ path: shots + "/05b-debt-ar.png", fullPage: true });
  const sbom = await api(aliceTok, `/projects/${pid}/sbom`);
  await page.click("button[role=tab]:has-text('قائمة المكوّنات')");
  await page.waitForSelector("main .stat");
  check((await page.locator("main .stat-v").textContent()) === nf.format(sbom.components.length), `SBOM tab shows ${sbom.components.length} components = API`);
  const mem = await api(aliceTok, `/projects/${pid}/memory?limit=500`);
  await page.click("button[role=tab]:has-text('سجلات الذاكرة')");
  await page.waitForFunction((n) => document.querySelectorAll("main table tbody tr").length === n || (n === 0 && document.querySelector("main p.empty")), mem.length, { timeout: 10000 }).catch(() => {});
  check((await page.locator("main table tbody tr").count()) === mem.length && mem.length > 0, `memory tab lists ${mem.length} records = API`);
  const word = String(mem[0].subject).split(/[^\p{L}\p{N}_]+/u).filter(Boolean)[0];
  await page.fill("main input[type=search]", word);
  await page.click("main form[role=search] button");
  await page.waitForSelector("main [data-testid=memory-search] li, main p.empty");
  const hits = await api(aliceTok, `/projects/${pid}/memory/search?q=${encodeURIComponent(word)}`);
  check(await page.locator("main [data-testid=memory-search] li").count() === hits.length && hits.length > 0 && await page.locator("main [data-testid=memory-search] mark").count() > 0,
    `memory search for '${word}': ${hits.length} result(s) = API, matches highlighted`);
  const vul = await api(aliceTok, `/projects/${pid}/vulnerabilities`);
  await page.click("button[role=tab]:has-text('الثغرات')");
  await page.waitForSelector("main .stat");
  check((await page.locator("main .stat").first().locator(".stat-v").textContent()) === nf.format(vul.checked) && (await page.textContent("main")).includes(vul.database.note),
    `vulnerability tab: ${vul.checked} checked, database state shown honestly ("${vul.database.note}")`);
  await page.screenshot({ path: shots + "/05e-vulns-ar.png", fullPage: true });
  const arch = await api(aliceTok, `/projects/${pid}/architecture`);
  await page.click("button[role=tab]:has-text('البنية')");
  await page.waitForSelector("main [data-testid=architecture] table tbody tr");
  check(await page.locator("main [data-testid=architecture] table").first().locator("tbody tr").count() === arch.components.length && arch.components.length > 0,
    `architecture tab: ${arch.components.length} component(s) = architect agent (${arch.components.map((c) => c.name).join(",")})`);
  await page.click("main [data-testid=test-gaps] button:has-text('اقتراح اختبارات استيراد')");
  await page.click("dialog[open] button.primary");
  await page.waitForSelector("main [data-testid=test-gaps] p:has-text('وحدات غير مختبرة')", { timeout: 120000 });
  const gen = await api(aliceTok, `/projects/${pid}/generated-tests`, { method: "POST" });
  check((await page.textContent("main [data-testid=test-gaps]")).includes(`وحدات غير مختبرة: ${nf.format(gen.untested_modules.length)}`)
    && await page.locator("main [data-testid=test-gaps] .plain-list li").count() === gen.proposed.length + gen.import_failures.length,
    `test gaps: ${gen.untested_modules.length} untested module(s), ${gen.proposed.length} validated import test(s) proposed = API`);
  await page.click("main [data-testid=lsp] button:has-text('تشغيل خادم اللغة')");
  await page.click("dialog[open] button.primary");
  await page.waitForSelector("main [data-testid=lsp-summary]", { timeout: 120000 });
  const lsp = await api(aliceTok, `/projects/${pid}/static-analysis`, { method: "POST" });
  const lspRows = await page.locator("main [data-testid=lsp] table tbody tr").count();
  check((await page.textContent("main [data-testid=lsp-summary]")).includes(`${lsp.server} ${lsp.server_version}`)
    && lspRows === Math.min(lsp.diagnostics.length, 500) && lsp.files_analysed > 0
    && lsp.diagnostics.some((d) => d.path === "calc/report.py" && d.message === "'os' imported but unused")
    && (await page.textContent("main [data-testid=lsp] table")).includes("'os' imported but unused"),
    `language server (${lsp.server} ${lsp.server_version}, ${lsp.backend}): ${lsp.files_analysed} file(s), ${lsp.diagnostics.length} diagnostic(s) = API`);
  await page.click("button[role=tab]:has-text('ماذا لو')");
  await page.waitForSelector("main select");
  await page.selectOption("main select", graph.nodes[0]);
  await page.click("main button:has-text('تشغيل السيناريو')");
  await page.click("dialog[open] button.primary");
  await page.waitForSelector("main .card .badge", { timeout: 300000 });
  const cf = await page.locator("main .card .badge").getAttribute("class");
  check(await page.locator("main .error").count() === 0 && /good|bad/.test(cf), `what-if scenario on '${graph.nodes[0]}' ran in the sandbox and rendered a coloured verdict (${cf})`);
  await page.screenshot({ path: shots + "/05c-whatif-ar.png", fullPage: true });
  for (const [route, needle] of [["#/agents", "planning"], ["#/skills", null], ["#/continuity", "signed file bundles"], ["#/research", "RESEARCH_PLAN"]]) {
    await page.goto(base + "/app/" + route);
    await page.waitForSelector("main h1");
    await page.waitForFunction(() => !document.querySelector("main [role=status]"));
    await page.waitForTimeout(200);
    const txt = await page.textContent("main");
    check(await page.locator("main .error").count() === 0 && (!needle || txt.includes(needle)), `page ${route} renders${needle ? ` (contains '${needle}')` : ""}`);
  }
  await page.goto(base + "/app/#/agents");
  await page.waitForSelector("main table tbody tr");
  const agents = await api(aliceTok, "/agents");
  check(await page.locator("main table").first().locator("tbody tr").count() === agents.length, `AI control lists ${agents.length} agents = API`);
  await page.screenshot({ path: shots + "/05d-agents-ar.png", fullPage: true });
  // research centre: published reports listed exactly; a comparison shows every arm and B as not run
  const reports = await api(aliceTok, "/research/benchmarks");
  await page.goto(base + "/app/#/research");
  await page.waitForSelector("main table tbody tr");
  check((await page.locator("main table").first().locator("tbody tr").count()) === reports.length && reports.length > 0, `research lists ${reports.length} stored reports = API`);
  const cmpRow = reports.find((r) => r.kind === "compare");
  if (cmpRow) {
    await page.click(`main button.link:has-text('${cmpRow.name}')`);
    await page.waitForSelector("main [data-testid=report] table tbody tr");
    const arms = Object.keys(cmpRow.summary);
    const card = page.locator("main [data-testid=report]");
    check((await card.locator("table").first().locator("tbody tr").count()) === arms.length, `comparison shows ${arms.length} arms = report (${arms.join(",")})`);
    const hyps = await api(aliceTok, "/research/hypotheses");
    check(await page.locator("main [data-testid=hypotheses] tbody tr").count() === hyps.length && hyps.some((h) => h.status === "not evaluated") && !hyps.some((h) => /proven/.test(h.status)),
      `research hypotheses: ${hyps.length} = research agent; ${hyps.filter((h) => h.status.startsWith("consistent")).length} consistent, ${hyps.filter((h) => h.status === "not evaluated").length} not evaluated, none "proven"`);
    check(!cmpRow.not_run || !cmpRow.not_run.B || (await card.textContent()).includes("لم يُشغَّل"), "arm B shown as not run, with no numbers");
    await page.screenshot({ path: shots + "/05f-research-compare-ar.png", fullPage: true });
  } else check(false, "a published comparison report exists");
  // continuity centre: readiness checks, then a backup created and verified through the UI
  const ready = await api(aliceTok, "/continuity/readiness");
  await page.goto(base + "/app/#/continuity");
  await page.waitForSelector("main table tbody tr");
  check((await page.locator("main table").first().locator("tbody tr").count()) === ready.checks.length, `readiness shows ${ready.checks.length} checks = API`);
  await page.click("main button:has-text('إنشاء نسخة احتياطية')");
  await page.click("dialog[open] button.primary");
  await page.waitForFunction(() => document.querySelectorAll("main table").length >= 2 && document.querySelector("main table:nth-of-type(2) button"), null, { timeout: 60000 }).catch(() => {});
  await page.waitForSelector("main button:has-text('تحقق')", { timeout: 60000 });
  await page.click("main button:has-text('تحقق')");
  await page.click("dialog[open] .row button >> nth=0");  // the confirm button takes the trigger's kind ("plain")
  await page.waitForSelector("main .badge.good:has-text('سليمة')", { timeout: 120000 });
  const backups = await api(aliceTok, "/continuity/backups");
  check(backups.length === 1 && backups[0].verified_ok === true, `backup created and verified from the UI (API verified_ok=${backups[0] && backups[0].verified_ok})`);
  const ready2 = await api(aliceTok, "/continuity/readiness");
  const vb = ready2.checks.find((c) => c.check === "verified backup");
  await page.waitForFunction((d) => document.querySelector("main table")?.textContent.includes(d), vb.detail, { timeout: 10000 }).catch(() => {});
  check(vb.status === "ok" && (await page.locator("main table").first().textContent()).includes(vb.detail),
    `readiness refreshed after the backup: 'verified backup' ${vb.status} (${vb.detail})`);
  await page.screenshot({ path: shots + "/05g-continuity-ar.png", fullPage: true });
  await page.goto(base + "/app/#/projects/" + pid);
  await page.waitForSelector(".tabs");

  // 4a. start repair without a plan: honest no_action with the recorded reason
  await page.click("button[role=tab]:has-text('نظرة عامة')");
  await page.click("button:has-text('بدء مهمة إصلاح')");
  check(await page.locator("dialog[open]").count() === 1, "sensitive action asks for confirmation first");
  await page.click("dialog[open] button.primary");
  await page.waitForURL(/#\/tasks\/tsk_/, { timeout: 180000 });
  const nid = page.url().split("/").pop();
  await page.waitForSelector("main .notice");
  const nTask = await api(aliceTok, "/tasks/" + nid);
  const nStep = await api(aliceTok, `/tasks/${nid}/steps/${nTask.current_step || "propose"}`);
  check(nTask.status === "no_action" && (await page.textContent("main .notice")).includes(nStep.output.reason), `no-plan task shows recorded stop reason: "${nStep.output.reason}"`);
  // it ran in the background: the page followed it by itself and shows the queue and the trace
  const nTrace = await api(aliceTok, `/tasks/${nid}/trace`);
  await page.waitForFunction((n) => document.querySelectorAll("main table.timeline-table tbody tr").length >= n, Math.min(nTrace.events.length, 150), { timeout: 10000 }).catch(() => {});
  const queueCard = await page.locator("main .card", { hasText: "طابور الخلفية" }).textContent();
  check(nTrace.queue.state === "done" && queueCard.includes("done") && nTrace.events.some((e) => e.kind === "queue.run_finished"),
    `no-plan task ran in the background worker (queue ${nTrace.queue.state})`);
  check(await page.locator("main table.timeline-table tbody tr").count() === Math.min(nTrace.events.length, 150),
    `timeline shows the ${nTrace.events.length} trace events`);
  await page.screenshot({ path: shots + "/06-task-no-action-ar.png", fullPage: true });

  // 4b. a human-authored plan (created by alice through the API), advanced from the UI
  const plan = JSON.parse(fs.readFileSync(planFile, "utf8"));
  const created = await api(aliceTok, "/tasks", { method: "POST", body: JSON.stringify({ project_id: pid, plan }) });
  const tid = created.id;
  await page.goto(base + "/app/#/tasks/" + tid);
  await page.waitForSelector("main h1 .badge");
  await page.click("main button.primary:has-text('متابعة')");
  await page.click("dialog[open] button.primary");
  await page.waitForFunction(() => /waiting_approval|no_action|failed/.test(document.querySelector("main h1")?.textContent || ""), null, { timeout: 180000 });
  const task = await api(aliceTok, "/tasks/" + tid);
  check(task.status === "waiting_approval", `task ${tid} is waiting_approval (API: ${task.status})`);
  check((await page.textContent("main h1")).includes(task.status), "task page shows API status");
  const evCount = (await api(aliceTok, `/evidence?task_id=${tid}&limit=500`)).length;
  await page.waitForFunction((n) => document.querySelectorAll("main table.evidence-table tbody tr").length === n, evCount, { timeout: 10000 }).catch(() => {});
  const evRows = await page.locator("main table.evidence-table tbody tr").count();
  check(evRows === evCount, `evidence rows ${evRows} = API ${evCount}`);
  await page.screenshot({ path: shots + "/07-task-waiting-ar.png", fullPage: true });

  // 5. alice authored the plan: the UI must surface the server's refusal of self-approval
  await page.goto(base + "/app/#/approvals");
  await page.waitForSelector("main .card pre.diff");
  await page.click("main .card button.primary:has-text('موافقة')");
  await page.click("dialog[open] button.primary");
  await page.waitForSelector("dialog[open] .error");
  const selfErr = await page.textContent("dialog[open] .error");
  check(/403/.test(selfErr), "self-approval refused and shown in the dialog: " + selfErr.trim());
  await page.screenshot({ path: shots + "/08-self-approval-refused-ar.png" });
  await page.click("dialog[open] button.plain");
  check((await api(aliceTok, "/approvals?status=pending")).length === 1, "approval still pending after refused self-approval");

  await page.click("header button:has-text('تسجيل الخروج')");
  await page.waitForSelector("form.login");
  await page.fill("input[type=password]", bobTok);
  await page.click("form.login button.primary");
  await page.waitForSelector("main .card pre.diff");  // returns to the approvals page
  check((await page.textContent("main .card pre.diff")).includes("add_numbers"), "approval shows the exact change");
  await page.screenshot({ path: shots + "/09-approval-bob-ar.png", fullPage: true });
  await page.click("main .card button.primary:has-text('موافقة')");
  await page.click("dialog[open] button.primary");
  await page.waitForSelector("main p.empty");
  check((await api(bobTok, "/approvals?status=pending")).length === 0, "bob's approval decided through the UI");

  // 6. advance -> applied & verified
  await page.goto(base + "/app/#/tasks/" + tid);
  await page.waitForSelector("main h1 .badge");
  await page.click("main button.primary:has-text('متابعة')");
  await page.click("dialog[open] button.primary");
  await page.waitForFunction(() => /succeeded|rolled_back|failed|no_action/.test(document.querySelector("main h1")?.textContent || ""), null, { timeout: 180000 });
  const done = await api(bobTok, "/tasks/" + tid);
  check(done.status === "succeeded", `task finished: ${done.status}`);
  await page.screenshot({ path: shots + "/10-task-succeeded-ar.png", fullPage: true });
  const cps = await api(bobTok, `/projects/${pid}/checkpoints`);
  await page.goto(base + "/app/#/projects/" + pid);
  await page.waitForSelector(".tabs");
  await page.click("button[role=tab]:has-text('نقاط الاستعادة')");
  await page.waitForSelector("main table tbody tr");
  check(cps.length === 1 && cps[0].task_id === tid && (await page.locator("main table tbody tr").count()) === 1 && (await page.textContent("main table")).includes(cps[0].files[0]),
    `checkpoint of the applied repair shown (${cps.length}, files ${cps.map((c) => c.files).join()})`);
  const qv = await api(bobTok, "/queue?limit=100");
  await page.goto(base + "/app/#/agents");
  await page.waitForSelector("main label:has-text('إظهار المنتهي')");
  await page.check("main label:has-text('إظهار المنتهي') input");
  await page.waitForTimeout(200);
  const queueRows = await page.locator("main h2:has-text('طابور الخلفية') + p + label + table tbody tr").count();
  check(queueRows === qv.entries.length && qv.entries.length > 0, `queue view lists ${queueRows} entries = API ${qv.entries.length}`);
  // recurring schedules: created and disabled from the UI, acting as the signed-in human (bob)
  await page.click("main button:has-text('إضافة جدول')");
  await page.click("dialog[open] button.primary");
  await page.waitForSelector("main table tr:has-text('readiness')");
  const scheds = await api(bobTok, "/schedules");
  check(scheds.length === 1 && scheds[0].kind === "readiness" && scheds[0].created_by === "human:bob" && scheds[0].interval_seconds === 86400,
    `schedule created from the UI acts as bob (API: ${scheds.map((x) => x.kind + "/" + x.created_by).join()})`);
  await page.click("main tr:has-text('readiness') button:has-text('تعطيل')");
  await page.waitForSelector("main tr:has-text('readiness') .badge:has-text('معطّل')");
  check((await api(bobTok, "/schedules"))[0].enabled === false, "schedule disabled from the UI");
  const diags = await api(bobTok, "/diagnostics/recent?limit=5");
  const hyps = diags.reduce((n, d) => n + Math.max(1, d.hypotheses.length), 0);
  check(await page.locator("main h2:has-text('الثقة وعدم اليقين') + p + table tbody tr").count() === hyps && diags.length > 0,
    `AI control shows ${diags.length} diagnoses with confidence = API (${hyps} rows)`);
  check((await page.textContent("main")).includes("لم يُسجَّل أي استدعاء لنموذج") && (await api(bobTok, "/models/usage")).calls === 0,
    "model usage: no calls recorded, stated as such");
  const skills = await api(bobTok, "/skills");
  if (skills.length > 0) {
    await page.goto(base + "/app/#/skills");
    await page.click(`main button.link:has-text('${skills[0].spec.name}')`);
    await page.waitForSelector("main [data-testid=skill-detail]");
    const sd = await api(bobTok, `/skills/${skills[0].id}`);
    check((await page.textContent("main [data-testid=skill-detail]")).includes(sd.spec.languages[0]) && (await page.textContent("main [data-testid=skill-detail]")).includes(nf.format(sd.field_stats.successes)),
      `skill lab shows compatibility, versions and field history of '${sd.spec.name}' (${sd.validations.length} validation run(s))`);
    await page.screenshot({ path: shots + "/10c-skill-detail-ar.png", fullPage: true });
  } else check(false, "the verified repair produced a candidate skill");
  await page.screenshot({ path: shots + "/10b-schedules-ar.png", fullPage: true });

  // 7. security page: integrity check through UI
  await page.goto(base + "/app/#/security");
  await page.click("main button.primary");
  await page.waitForSelector("main p.ok, main div.error");
  check(await page.locator("main p.ok").count() === 1, "integrity verification reports intact chain");
  const denied = await api(bobTok, "/audit?outcome=denied&newest_first=true&limit=20");
  check(await page.locator("main [data-testid=violations] tbody tr").count() === denied.length && denied.some((e) => e.action === "approval.decide"),
    `policy violations: ${denied.length} refused operation(s) = API, including the refused self-approval`);
  await page.click("main details summary:has-text('الصلاحيات')");
  const pol = await api(bobTok, "/policy");
  check(await page.locator("main [data-testid=policy] tbody tr").count() === pol.length, `permissions table lists ${pol.length} actions = API`);
  check((await page.textContent("main")).includes("غير مستوردة"), "security centre states that no advisory database is imported");
  const pv = await api(bobTok, "/system/vulnerabilities");
  await page.click("main button:has-text('فحص اعتماديات المنصة')");
  await page.waitForSelector("main .stats .stat");
  check((await page.locator("main .stats .stat").first().locator(".stat-v").textContent()) === nf.format(pv.checked), `platform dependency check: ${pv.checked} components checked = API`);
  await page.screenshot({ path: shots + "/11-security-ar.png", fullPage: true });

  // dashboard attention cards (after real work happened)
  await page.goto(base + "/app/#/");
  await page.waitForSelector("main [data-testid=current-risks]");
  await page.waitForFunction(() => !document.querySelector("main [data-testid=current-risks] [role=status]"));
  const rk = await api(bobTok, "/risks?limit=6");
  const inc = await api(bobTok, "/incidents?limit=6");
  check(await page.locator("main [data-testid=current-risks] li").count() === rk.risks.length && await page.locator("main [data-testid=incidents] li").count() === inc.length,
    `dashboard: ${rk.risks.length} current risk(s) and ${inc.length} incident(s) = API`);
  await page.screenshot({ path: shots + "/02b-dashboard-attention-ar.png", fullPage: true });

  // 8. mobile width: no horizontal page scroll
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(base + "/app/#/");
  await page.waitForSelector(".stats .stat");
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  check(overflow <= 0, `no horizontal scroll at 390px (overflow=${overflow})`);
  // regression: ids used to wrap one character per line in narrow table cells
  const idHeights = await page.locator("code.id").evaluateAll((els) => els.map((e) => e.getBoundingClientRect().height));
  check(idHeights.length > 0 && idHeights.every((h) => h < 30), `task ids stay on one line on a phone (heights ${idHeights.map(Math.round)})`);
  await page.screenshot({ path: shots + "/12-mobile-ar.png", fullPage: true });

  check(external.length === 0, "no requests leave the origin " + (external.length ? external.join(",") : ""));
  // Exactly the two HTTP errors this script provokes on purpose (bad token -> 401, self-approval -> 403);
  // anything else (another failed request, a JS error, a CSP violation) fails the run.
  const expected = [/status of 401/, /status of 403/];
  const unexpected = problems.filter((m) => { const i = expected.findIndex((re) => re.test(m)); if (i < 0) return true; expected.splice(i, 1); return false; });
  check(unexpected.length === 0 && expected.length === 0, "console: only the two provoked HTTP errors, no JS errors or CSP violations " + unexpected.join(" | "));
  await browser.close();
  log(fails.length ? `\n${fails.length} FAILED` : "\nALL PASSED");
  process.exit(fails.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
