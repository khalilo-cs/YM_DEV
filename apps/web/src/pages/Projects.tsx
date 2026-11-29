import { useState } from "react";
import { api } from "../api";
import { Async, Badge, Code, ConfirmButton, ErrorBox, ShortId, Stat, useApi, useI18n } from "../ui";
import GraphView from "./GraphView";

type Project = { id: string; name: string; root_path: string; created_at: string };

export function ProjectList() {
  const { t, fmtDate } = useI18n();
  const q = useApi<Project[]>("/projects");
  return (
    <section>
      <h1>{t("nav_projects")}</h1>
      <Async q={q} empty={(d) => d.length === 0}>{(d) => (
        <table><thead><tr><th>{t("name")}</th><th>{t("path")}</th><th>{t("created")}</th></tr></thead>
          <tbody>{d.map((p) => (
            <tr key={p.id}><td><a href={`#/projects/${p.id}`}><bdi>{p.name}</bdi></a></td><td><Code>{p.root_path}</Code></td><td>{fmtDate(p.created_at)}</td></tr>
          ))}</tbody></table>
      )}</Async>
    </section>
  );
}

const TABS = ["overview", "architecture", "graph", "risks", "immune", "vulns", "sbom", "memory", "history", "checkpoints", "debt", "whatif", "members"] as const;
type Tab = (typeof TABS)[number];

export function ProjectDetail({ id }: { id: string }) {
  const { t } = useI18n();
  const [tab, setTab] = useState<Tab>("overview");
  const p = useApi<Project>(`/projects/${id}`);
  return (
    <section>
      <Async q={p}>{(proj) => <h1><bdi>{proj.name}</bdi> <small className="muted"><Code>{proj.id}</Code></small></h1>}</Async>
      <div className="tabs" role="tablist">
        {TABS.map((k) => <button key={k} role="tab" aria-selected={tab === k} className={tab === k ? "tab on" : "tab"} onClick={() => setTab(k)}>{t(k)}</button>)}
      </div>
      {tab === "overview" && <Overview id={id} />}
      {tab === "graph" && <GraphView id={id} />}
      {tab === "risks" && <Risks id={id} />}
      {tab === "immune" && <Immune id={id} />}
      {tab === "debt" && <Debt id={id} />}
      {tab === "whatif" && <WhatIf id={id} />}
      {tab === "members" && <Members id={id} />}
      {tab === "architecture" && <Architecture id={id} />}
      {tab === "vulns" && <Vulns id={id} />}
      {tab === "sbom" && <Sbom id={id} />}
      {tab === "memory" && <Memory id={id} />}
      {tab === "history" && <History id={id} />}
      {tab === "checkpoints" && <Checkpoints id={id} />}
    </section>
  );
}

type ScanResult = { files: number; modules: number; languages: Record<string, number>; findings: { kind: string; severity: string; message: string }[] };

function Overview({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const [scan, setScan] = useState<ScanResult | null>(null);
  const [err, setErr] = useState<Error | null>(null);
  const [busy, setBusy] = useState(false);
  const doScan = async () => {
    setBusy(true); setErr(null);
    try { setScan(await api<ScanResult>(`/projects/${id}/scan`, { method: "POST" })); } catch (e) { setErr(e as Error); } finally { setBusy(false); }
  };
  return (
    <div>
      <div className="row">
        <button className="primary" onClick={doScan} disabled={busy}>{busy ? t("scanning") : t("scan")}</button>
        <ConfirmButton label={t("start_repair")} question={t("start_repair_q")} onConfirm={async () => {
          const task = await api<{ id: string }>("/tasks", { method: "POST", body: { project_id: id, queue: {} } });
          location.hash = `#/tasks/${task.id}`;
        }} />
      </div>
      {err && <ErrorBox error={err} />}
      {scan && (
        <>
          <div className="stats">
            <Stat label={t("files")} value={fmtNum(scan.files)} />
            <Stat label={t("modules")} value={fmtNum(scan.modules)} />
            <Stat label={t("languages")} value={Object.entries(scan.languages).map(([k, v]) => `${k}: ${v}`).join(" · ")} />
          </div>
          <h3>{t("findings")}</h3>
          {scan.findings.length === 0 ? <p className="empty">{t("empty")}</p> : (
            <table><tbody>{scan.findings.map((f, i) => <tr key={i}><td><Badge v={f.severity} /></td><td><bdi>{f.kind}</bdi></td><td><bdi>{f.message}</bdi></td></tr>)}</tbody></table>
          )}
        </>
      )}
    </div>
  );
}

type Prediction = { subject: string; event: string; probability: number | null; horizon: string; kind: string; limitations: string[]; recommended_response: string };
type RiskReport = {
  predictions: Prediction[]; anomalies: { metric: string; explanation: string }[];
  risk_scores: { subject: string; kind: string; score: number; explanation: string }[];
  dependency_risks: { subject: string; severity: string; reason: string }[];
  insufficient_evidence: { analysis: string; needed: string; available: string }[]; limitations: string[];
};

function Risks({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const q = useApi<RiskReport>(`/projects/${id}/risks`);
  return (
    <Async q={q}>{(r) => (
      <div>
        <h3>{t("predictions")}</h3>
        {r.predictions.length === 0 ? <p className="empty">{t("empty")}</p> : (
          <table><thead><tr><th>{t("subject")}</th><th>{t("category")}</th><th>{t("probability")}</th><th>{t("horizon")}</th><th>{t("recommended")}</th></tr></thead>
            <tbody>{r.predictions.map((p) => <tr key={p.kind + p.subject + p.event}><td><Code>{p.subject}</Code></td><td><Badge v={p.kind} /></td><td>{p.probability === null ? "—" : fmtNum(p.probability)}</td><td><bdi>{p.horizon}</bdi></td><td><bdi>{p.recommended_response}</bdi></td></tr>)}</tbody></table>
        )}
        <h3>{t("risk_scores")}</h3>
        {r.risk_scores.length === 0 ? <p className="empty">{t("empty")}</p> : (
          <table><tbody>{r.risk_scores.map((s) => <tr key={s.kind + s.subject}><td><Code>{s.subject}</Code></td><td>{fmtNum(s.score)}</td><td><bdi>{s.explanation}</bdi></td></tr>)}</tbody></table>
        )}
        <h3>{t("anomalies")}</h3>
        {r.anomalies.length === 0 ? <p className="empty">{t("empty")}</p> : <ul>{r.anomalies.map((a, i) => <li key={i}><bdi>{a.explanation}</bdi></li>)}</ul>}
        <h3>{t("dependency_risks")}</h3>
        {r.dependency_risks.length === 0 ? <p className="empty">{t("empty")}</p> : <ul>{r.dependency_risks.map((d, i) => <li key={i}><Badge v={d.severity} /> <Code>{d.subject}</Code> <bdi>{d.reason}</bdi></li>)}</ul>}
        {r.insufficient_evidence.length > 0 && (<>
          <h3>{t("insufficient")}</h3>
          <ul className="muted">{r.insufficient_evidence.map((x) => <li key={x.analysis}><bdi>{x.analysis}: {x.available} / {x.needed}</bdi></li>)}</ul>
        </>)}
        <h3>{t("limitations")}</h3><ul className="muted">{r.limitations.map((l) => <li key={l}><bdi>{l}</bdi></li>)}</ul>
      </div>
    )}</Async>
  );
}

type ImmuneReport = { findings: { rule: string; category: string; severity: string; subject: string; detail: string; recommended_action: string }[]; summary: Record<string, number>; limitations: string[] };

function Immune({ id }: { id: string }) {
  const { t } = useI18n();
  const q = useApi<ImmuneReport>(`/projects/${id}/immune`);
  return (
    <Async q={q}>{(r) => (
      <div>
        <div className="stats"><Stat label={t("security_findings")} value={r.summary.security} /><Stat label={t("operational_findings")} value={r.summary.operational} /></div>
        {r.findings.length === 0 ? <p className="empty">{t("empty")}</p> : (
          <table><thead><tr><th>{t("category")}</th><th>{t("severity")}</th><th>{t("subject")}</th><th>{t("details")}</th><th>{t("recommended")}</th></tr></thead>
            <tbody>{r.findings.map((f, i) => <tr key={i}><td><Badge v={f.category} /></td><td><Badge v={f.severity} /></td><td><Code>{f.subject}</Code></td><td><bdi>{f.detail}</bdi></td><td><bdi>{f.recommended_action}</bdi></td></tr>)}</tbody></table>
        )}
        <ul className="muted">{r.limitations.map((l) => <li key={l}><bdi>{l}</bdi></li>)}</ul>
      </div>
    )}</Async>
  );
}

type DebtReport = { status: string; score: number | null; components: { name: string; value: number | null; evidence: string }[] };

function Debt({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const q = useApi<DebtReport>(`/projects/${id}/continuity-debt`);
  return (
    <Async q={q}>{(d) => (
      <div>
        <p className="notice">{t("experimental")}</p>
        <Stat label={t("score")} value={d.score === null ? "—" : fmtNum(d.score)} />
        <table><tbody>{d.components.map((c) => <tr key={c.name}><td><Code>{c.name}</Code></td><td>{c.value === null ? <em>{t("not_measurable")}</em> : fmtNum(c.value)}</td><td><bdi>{c.evidence}</bdi></td></tr>)}</tbody></table>
      </div>
    )}</Async>
  );
}

type CF = { detected: boolean; blind_spot: boolean; newly_failing: string[]; static_precision: number | null; static_recall: number | null; notes: string[] };

function WhatIf({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const graph = useApi<{ nodes: string[] }>(`/projects/${id}/graph`);
  const [mod, setMod] = useState("");
  const [res, setRes] = useState<CF | null>(null);
  return (
    <Async q={graph}>{(g) => (
      <div>
        <label>{t("module_fault")}{" "}
          <select value={mod} onChange={(e) => setMod(e.target.value)}>
            <option value="">—</option>{g.nodes.map((n) => <option key={n} value={n}>{n}</option>)}
          </select>
        </label>{" "}
        <ConfirmButton label={t("run_scenario")} question={t("run_scenario_q")} disabled={!mod} onConfirm={async () => {
          setRes(await api<CF>(`/projects/${id}/counterfactual`, { method: "POST", body: { name: `ui:${mod}`, faults: [{ kind: "module_unavailable", module: mod }] } }));
        }} />
        {res && (
          <div className="card">
            <p>{res.blind_spot ? <Badge v={t("blind_spot")} tone="bad" /> : <Badge v={t("detected")} tone="good" />}</p>
            <p>{t("newly_failing")}: {res.newly_failing.length === 0 ? "—" : res.newly_failing.map((x) => <Code key={x}>{x} </Code>)}</p>
            <p>{t("precision")}: {res.static_precision === null ? "—" : fmtNum(res.static_precision)} · {t("recall")}: {res.static_recall === null ? "—" : fmtNum(res.static_recall)}</p>
            <ul className="muted">{res.notes.map((n) => <li key={n}><bdi>{n}</bdi></li>)}</ul>
          </div>
        )}
      </div>
    )}</Async>
  );
}

function Members({ id }: { id: string }) {
  const { t, fmtDate } = useI18n();
  const q = useApi<{ actor_ref: string; role: string; granted_at: string }[]>(`/projects/${id}/members`);
  return (
    <Async q={q} empty={(d) => d.length === 0}>{(d) => (
      <table><thead><tr><th>{t("name")}</th><th>{t("role")}</th><th>{t("created")}</th></tr></thead>
        <tbody>{d.map((m) => <tr key={m.actor_ref}><td><Code>{m.actor_ref}</Code></td><td><Badge v={m.role} /></td><td>{fmtDate(m.granted_at)}</td></tr>)}</tbody></table>
    )}</Async>
  );
}

export type VulnReport = {
  subject: string; checked: number; database: { advisories: Record<string, number>; newest_advisory_modified: string | null; note: string };
  findings: { component: string; package: string; version: string; advisory_id: string; aliases: string[]; summary: string; severity: string | null; fixed_in: string[] }[];
  not_checkable: { component: string; reason: string }[]; limitations: string[];
};

export function VulnTable({ r }: { r: VulnReport }) {
  const { t, fmtNum } = useI18n();
  return (
    <div>
      <div className="stats"><Stat label={t("checked_components")} value={fmtNum(r.checked)} /><Stat label={t("vulnerabilities")} value={fmtNum(r.findings.length)} />
        <Stat label={t("not_checkable")} value={fmtNum(r.not_checkable.length)} /></div>
      <p className="muted"><bdi>{r.database.note}</bdi></p>
      {r.findings.length === 0 ? <p className="empty">{t("no_known_vulns")}</p> : (
        <table><thead><tr><th>{t("package")}</th><th>{t("advisory")}</th><th>{t("severity")}</th><th>{t("fixed_in")}</th><th>{t("details")}</th></tr></thead>
          <tbody>{r.findings.map((f) => (
            <tr key={f.component + f.advisory_id}><td><Code>{f.package}=={f.version}</Code></td><td><Code>{f.advisory_id}</Code>{f.aliases.length > 0 && <div className="muted small"><Code>{f.aliases.join(", ")}</Code></div>}</td>
              <td>{f.severity ? <Badge v={f.severity} /> : "—"}</td><td>{f.fixed_in.length ? <Code>{f.fixed_in.join(", ")}</Code> : "—"}</td><td><bdi>{f.summary}</bdi></td></tr>
          ))}</tbody></table>
      )}
      {r.not_checkable.length > 0 && <details><summary>{t("not_checkable")} ({r.not_checkable.length})</summary>
        <ul className="muted">{r.not_checkable.map((u) => <li key={u.component}><Code>{u.component}</Code>: <bdi>{u.reason}</bdi></li>)}</ul></details>}
      <ul className="muted">{r.limitations.map((l) => <li key={l}><bdi>{l}</bdi></li>)}</ul>
    </div>
  );
}

function Vulns({ id }: { id: string }) {
  const q = useApi<VulnReport>(`/projects/${id}/vulnerabilities`);
  return <Async q={q}>{(r) => <VulnTable r={r} />}</Async>;
}

type Sbom = { metadata: { component?: { name: string } }; components: { name: string; version?: string; purl: string; scope?: string; licenses?: { license?: { id?: string; name?: string } }[] }[] };

function Sbom({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const q = useApi<Sbom>(`/projects/${id}/sbom`);
  return (
    <Async q={q}>{(b) => (
      <div>
        <p>{t("sbom_note")} <a href={`/api/v1/projects/${id}/sbom`} onClick={(e) => { e.preventDefault(); download(b, `sbom-${id}.cdx.json`); }}>{t("download")}</a></p>
        <Stat label={t("components")} value={fmtNum(b.components.length)} />
        {b.components.length === 0 ? <p className="empty">{t("empty")}</p> : (
          <table><thead><tr><th>{t("name")}</th><th>{t("version")}</th><th>{t("license")}</th><th>purl</th></tr></thead>
            <tbody>{b.components.map((c) => (
              <tr key={c.purl}><td><Code>{c.name}</Code></td><td>{c.version ?? <em className="muted">{t("unpinned")}</em>}</td>
                <td>{(c.licenses ?? []).map((l) => l.license?.id ?? l.license?.name).filter(Boolean).join(", ") || "—"}</td><td><Code>{c.purl}</Code></td></tr>
            ))}</tbody></table>
        )}
      </div>
    )}</Async>
  );
}

function download(data: unknown, name: string) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
  const a = document.createElement("a");
  a.href = url; a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

type MemoryRecord = { id: string; category: string; subject: string; key: string; value: unknown; status: string; confidence: number; source: string; evidence_ids: string[]; created_at: string };
const MEMORY_CATEGORIES = ["", "project_identity", "project_structure", "technical_decision", "requirement", "constraint", "dependency", "verified_fact", "observation", "experience", "failed_experiment", "candidate_skill", "validated_skill", "deprecated_knowledge"];  // memory/model.py MemoryCategory

function Memory({ id }: { id: string }) {
  const { t, fmtDate, fmtNum } = useI18n();
  const [cat, setCat] = useState("");
  const [inactive, setInactive] = useState(false);
  const q = useApi<MemoryRecord[]>(`/projects/${id}/memory?limit=500${cat ? `&category=${cat}` : ""}${inactive ? "&include_inactive=true" : ""}`);
  const [text, setText] = useState("");
  const [term, setTerm] = useState("");
  const found = useApi<(MemoryRecord & { snippet: string; score: number })[]>(
    term ? `/projects/${id}/memory/search?q=${encodeURIComponent(term)}${inactive ? "&include_inactive=true" : ""}` : null);
  return (
    <div>
      <form className="row" role="search" onSubmit={(e) => { e.preventDefault(); setTerm(text.trim()); }}>
        <input type="search" value={text} onChange={(e) => { setText(e.target.value); if (!e.target.value) setTerm(""); }} placeholder={t("search_memory")} aria-label={t("search_memory")} maxLength={200} />
        <button className="plain" type="submit">{t("search")}</button>
        <span className="muted small">{t("search_note")}</span>
      </form>
      {term && <Async q={found} empty={(d) => d.length === 0}>{(d) => (
        <ul className="plain-list" data-testid="memory-search">{d.map((m) => (
          <li key={m.id}><Badge v={m.category} /> <Code>{m.subject}/{m.key}</Code> <Badge v={m.status} /> <span className="muted small">{fmtNum(m.score)}</span>
            <div className="small"><Highlight text={m.snippet} /></div></li>
        ))}</ul>
      )}</Async>}
      <div className="row">
        <label>{t("category")} <select value={cat} onChange={(e) => setCat(e.target.value)}>{MEMORY_CATEGORIES.map((c) => <option key={c} value={c}>{c || t("all")}</option>)}</select></label>
        <label><input type="checkbox" checked={inactive} onChange={(e) => setInactive(e.target.checked)} /> {t("include_inactive")}</label>
      </div>
      <Async q={q} empty={(d) => d.length === 0}>{(d) => (
        <table><thead><tr><th>{t("category")}</th><th>{t("subject")}</th><th>{t("value")}</th><th>{t("status")}</th><th>{t("confidence")}</th><th>{t("source")}</th><th>{t("created")}</th></tr></thead>
          <tbody>{d.map((m) => (
            <tr key={m.id}><td><Badge v={m.category} /></td><td><Code>{m.subject}/{m.key}</Code></td>
              <td className="small"><Code>{(typeof m.value === "string" ? m.value : JSON.stringify(m.value)).slice(0, 160)}</Code></td>
              <td><Badge v={m.status} tone={m.status === "verified" ? "good" : m.status === "stale" || m.status === "contradicted" ? "warn" : undefined} /></td>
              <td>{fmtNum(m.confidence)}</td><td><Code>{m.source}</Code></td><td>{fmtDate(m.created_at)}</td></tr>
          ))}</tbody></table>
      )}</Async>
    </div>
  );
}

type TaskRow = { id: string; status: string; current_step: string | null; created_at: string; updated_at: string; queue_state: string | null };

function History({ id }: { id: string }) {
  const { t, fmtDate } = useI18n();
  const q = useApi<TaskRow[]>(`/tasks?project_id=${encodeURIComponent(id)}`);
  return (
    <Async q={q} empty={(d) => d.length === 0}>{(d) => (
      <table><thead><tr><th>{t("task")}</th><th>{t("status")}</th><th>{t("step")}</th><th>{t("queue")}</th><th>{t("created")}</th><th>{t("updated")}</th></tr></thead>
        <tbody>{d.map((x) => (
          <tr key={x.id}><td><a href={`#/tasks/${x.id}`}><ShortId v={x.id} /></a></td><td><Badge v={x.status} /></td><td>{x.current_step ?? "—"}</td>
            <td>{x.queue_state ? <Badge v={x.queue_state} /> : "—"}</td><td>{fmtDate(x.created_at)}</td><td>{fmtDate(x.updated_at)}</td></tr>
        ))}</tbody></table>
    )}</Async>
  );
}

type Checkpoint = { id: string; task_id: string; task_status: string | null; files: string[]; rolled_back: boolean; created_at: string };

function Checkpoints({ id }: { id: string }) {
  const { t, fmtDate } = useI18n();
  const q = useApi<Checkpoint[]>(`/projects/${id}/checkpoints`);
  return (
    <div>
      <p className="muted">{t("checkpoints_note")}</p>
      <Async q={q} empty={(d) => d.length === 0}>{(d) => (
        <table><thead><tr><th>{t("task")}</th><th>{t("status")}</th><th>{t("files")}</th><th>{t("rolled_back")}</th><th>{t("created")}</th></tr></thead>
          <tbody>{d.map((c) => (
            <tr key={c.id}><td><a href={`#/tasks/${c.task_id}`}><ShortId v={c.task_id} /></a></td><td>{c.task_status ? <Badge v={c.task_status} /> : "—"}</td>
              <td>{c.files.map((f) => <div key={f}><Code>{f}</Code></div>)}</td><td>{c.rolled_back ? t("yes") : t("no")}</td><td>{fmtDate(c.created_at)}</td></tr>
          ))}</tbody></table>
      )}</Async>
    </div>
  );
}

type Arch = {
  components: { name: string; language: string; modules: number; is_test: boolean; depends_on: string[]; used_by: string[]; external_imports: string[]; level: number }[];
  component_edges: { source: string; target: string; imports: number }[]; component_cycles: string[][];
  boundary_violations: { rule: string; source: string; target: string; detail: string }[];
  entry_points: { kind: string; name: string; target: string }[];
  requirements: { languages: Record<string, number>; test_framework: string | null; python_requires: string | null; node_engines: Record<string, string> | null;
    declared_dependencies: Record<string, number>; recorded: { category: string; subject: string; key: string; value: unknown; status: string }[] };
  limitations: string[];
};

function Architecture({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const q = useApi<Arch>(`/projects/${id}/architecture`);
  return (
    <Async q={q}>{(a) => (
      <div data-testid="architecture">
        <h3>{t("components")}</h3>
        <table><thead><tr><th>{t("component")}</th><th>{t("lang_col")}</th><th>{t("modules")}</th><th>{t("level")}</th><th>{t("depends_on_comp")}</th><th>{t("used_by")}</th><th>{t("external")}</th></tr></thead>
          <tbody>{a.components.map((c) => (
            <tr key={c.name}><td><Code>{c.name}</Code>{c.is_test && <> <Badge v={t("test")} /></>}</td><td>{c.language}</td><td>{fmtNum(c.modules)}</td><td>{fmtNum(c.level)}</td>
              <td>{c.depends_on.map((d) => <Code key={d}>{d} </Code>)}</td><td>{c.used_by.map((d) => <Code key={d}>{d} </Code>)}</td>
              <td className="small">{c.external_imports.slice(0, 8).join(", ")}{c.external_imports.length > 8 && " …"}</td></tr>
          ))}</tbody></table>
        <div className="grid2">
          <div className="card">
            <h3>{t("boundary_violations")}</h3>
            {a.boundary_violations.length === 0 ? <p className="ok">{t("no_violations")}</p> : (
              <ul className="plain-list">{a.boundary_violations.map((v, i) => <li key={i}><Badge v={v.rule} tone="warn" /> <Code>{v.source}</Code> → <Code>{v.target}</Code><div className="muted small"><bdi>{v.detail}</bdi></div></li>)}</ul>
            )}
            <h3>{t("entry_points")}</h3>
            {a.entry_points.length === 0 ? <p className="empty">{t("empty")}</p> : (
              <ul className="plain-list">{a.entry_points.map((e, i) => <li key={i}><Badge v={e.kind} /> <Code>{e.name}</Code> <span className="muted small"><Code>{e.target}</Code></span></li>)}</ul>
            )}
          </div>
          <div className="card">
            <h3>{t("technical_requirements")}</h3>
            <table><tbody>
              <tr><td>{t("test_framework")}</td><td><Code>{a.requirements.test_framework ?? "—"}</Code></td></tr>
              <tr><td>Python</td><td><Code>{a.requirements.python_requires ?? "—"}</Code></td></tr>
              <tr><td>Node.js</td><td><Code>{a.requirements.node_engines ? Object.entries(a.requirements.node_engines).map(([k, v]) => `${k} ${v}`).join(", ") : "—"}</Code></td></tr>
              <tr><td>{t("declared_dependencies")}</td><td>{Object.entries(a.requirements.declared_dependencies).map(([k, v]) => <Code key={k}>{k}={v} </Code>)}</td></tr>
            </tbody></table>
            <h3>{t("recorded_requirements")}</h3>
            {a.requirements.recorded.length === 0 ? <p className="empty">{t("no_recorded_requirements")}</p> : (
              <ul className="plain-list">{a.requirements.recorded.map((r, i) => <li key={i}><Badge v={r.category} /> <Code>{r.subject}/{r.key}</Code> <Badge v={r.status} /><div className="small"><Code>{JSON.stringify(r.value).slice(0, 160)}</Code></div></li>)}</ul>
            )}
          </div>
        </div>
        <ul className="muted small">{a.limitations.map((l) => <li key={l}><bdi>{l}</bdi></li>)}</ul>
        <TestGaps id={id} />
        <LspPanel id={id} />
      </div>
    )}</Async>
  );
}

type Gen = { untested_modules: string[]; proposed: { module: string; path: string; content: string }[];
  import_failures: { module: string; error: string }[]; skipped: { module: string; reason: string }[]; run_status: string | null; limitations: string[] };

function TestGaps({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const [r, setR] = useState<Gen | null>(null);
  const save = (path: string, content: string) => {
    const url = URL.createObjectURL(new Blob([content], { type: "text/plain" }));
    const el = document.createElement("a");
    el.href = url; el.download = path.split("/").pop() || "test.txt"; el.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return (
    <div className="card" data-testid="test-gaps">
      <h3>{t("test_gaps")}</h3>
      <p className="muted small">{t("test_gaps_note")}</p>
      <ConfirmButton label={t("propose_tests")} question={t("propose_tests_q")} onConfirm={async () => setR(await api<Gen>(`/projects/${id}/generated-tests`, { method: "POST" }))} />
      {r && (
        <>
          <p>{t("untested_modules")}: {fmtNum(r.untested_modules.length)} · {t("proposed")}: {fmtNum(r.proposed.length)} · {t("import_failures")}: {fmtNum(r.import_failures.length)}</p>
          {r.proposed.length > 0 && <ul className="plain-list">{r.proposed.map((x) => (
            <li key={x.path}><Code>{x.path}</Code> <span className="muted small">({x.module})</span> <button className="link" onClick={() => save(x.path, x.content)}>{t("download")}</button></li>))}</ul>}
          {r.import_failures.length > 0 && <><h3>{t("import_failures")}</h3><ul className="plain-list">{r.import_failures.map((f) => (
            <li key={f.module}><Badge v={t("does_not_import")} tone="bad" /> <Code>{f.module}</Code><div className="small"><Code>{f.error}</Code></div></li>))}</ul></>}
          <ul className="muted small">{r.limitations.map((l) => <li key={l}><bdi>{l}</bdi></li>)}</ul>
        </>
      )}
    </div>
  );
}

type Lsp = { server: string; server_version: string | null; backend: string; files_analysed: number; files_without_result: string[];
  diagnostics: { path: string; line: number; column: number; severity: string; source: string | null; message: string }[];
  counts: Record<string, number>; timed_out: boolean; limitations: string[]; sandbox_note?: string };

function LspPanel({ id }: { id: string }) {
  const { t, fmtNum } = useI18n();
  const [r, setR] = useState<Lsp | null>(null);
  const tone = (s: string) => (s === "error" ? "bad" : s === "warning" ? "warn" : undefined);
  return (
    <div className="card" data-testid="lsp">
      <h3>{t("lsp_title")}</h3>
      <p className="muted small">{t("lsp_note")}</p>
      <ConfirmButton label={t("run_lsp")} question={t("run_lsp_q")} onConfirm={async () => setR(await api<Lsp>(`/projects/${id}/static-analysis`, { method: "POST" }))} />
      {r && (
        <>
          <p data-testid="lsp-summary"><Code>{r.server} {r.server_version ?? ""}</Code> · {t("backend")}: <Code>{r.backend}</Code> · {t("files_analysed")}: {fmtNum(r.files_analysed)}
            {Object.entries(r.counts).map(([k, n]) => <span key={k}> · <Badge v={k} tone={tone(k)} /> {fmtNum(n)}</span>)}</p>
          {r.sandbox_note && <p className="muted small"><bdi>{r.sandbox_note}</bdi></p>}
          {r.diagnostics.length === 0 ? <p className="empty">{t("no_diagnostics")}</p> : (
            <table><thead><tr><th>{t("path")}</th><th>{t("position")}</th><th>{t("severity")}</th><th>{t("message_col")}</th></tr></thead>
              <tbody>{r.diagnostics.slice(0, 500).map((d, i) => (
                <tr key={i}><td><Code>{d.path}</Code></td><td><Code>{d.line}:{d.column}</Code></td><td><Badge v={d.severity} tone={tone(d.severity)} /></td><td><bdi>{d.message}</bdi></td></tr>))}</tbody></table>
          )}
          {r.files_without_result.length > 0 && <p className="small">{t("files_without_result")}: {r.files_without_result.map((f) => <Code key={f}>{f} </Code>)}</p>}
          <ul className="muted small">{r.limitations.map((l) => <li key={l}><bdi>{l}</bdi></li>)}</ul>
        </>
      )}
    </div>
  );
}

/** Search snippets mark matches with [ ]; render them as <mark> elements (text only, never HTML). */
function Highlight({ text }: { text: string }) {
  const parts = text.split(/(\[[^\]]*\])/g);
  return <bdi>{parts.map((p, i) => (p.startsWith("[") && p.endsWith("]") ? <mark key={i}>{p.slice(1, -1)}</mark> : <span key={i}>{p}</span>))}</bdi>;
}
