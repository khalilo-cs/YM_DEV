import { Async, Badge, fmtBytes, ShortId, Stat, useApi, useI18n } from "../ui";

type Status = {
  schema_version: number; counts: Record<string, number>; pending_approvals: number; offline_capable: boolean;
  queue: { queued: number; running: number; waiting: number };
  models: { adapter: string; available: boolean; reason: string }[];
  sandbox: { isolation_effective: string; isolation_warnings: string[] };
  resources?: { database_bytes: number; checkpoints_bytes: number; backups_bytes: number; disk_free_bytes: number; disk_total_bytes: number;
    process_peak_rss_mb: number; load_average: number[] | null; cpus: number | null };
};
type Task = { id: string; project_id: string; status: string; current_step: string | null; updated_at: string };

export default function Dashboard() {
  const { t, fmtNum, fmtDate } = useI18n();
  const st = useApi<Status>("/system/status");
  const tasks = useApi<Task[]>("/tasks");
  return (
    <section>
      <h1>{t("system_status")}</h1>
      <Async q={st}>{(s) => (
        <>
          <div className="stats">
            <Stat label={t("projects")} value={fmtNum(s.counts.projects)} />
            <Stat label={t("tasks")} value={fmtNum(s.counts.tasks)} />
            <Stat label={t("pending_approvals")} value={<a href="#/approvals">{fmtNum(s.pending_approvals)}</a>} />
            <Stat label={t("running_tasks")} value={<a href="#/tasks">{fmtNum(s.queue.running)}</a>} />
            <Stat label={t("queued_tasks")} value={<a href="#/tasks">{fmtNum(s.queue.queued)}</a>} />
            <Stat label={t("evidence")} value={fmtNum(s.counts.evidence_records)} />
            <Stat label={t("skills")} value={fmtNum(s.counts.skills)} />
            <Stat label={t("memory")} value={fmtNum(s.counts.memory_records)} />
          </div>
          <div className="grid2">
            <div className="card">
              <h2>{t("isolation")}</h2>
              <p>{t("effective_backend")}: <Badge v={s.sandbox.isolation_effective} /></p>
              {s.sandbox.isolation_warnings.length === 0 ? <p className="muted">{t("no_warnings")}</p> :
                <ul className="warn-list">{s.sandbox.isolation_warnings.map((w) => <li key={w}><bdi>{w}</bdi></li>)}</ul>}
            </div>
            <div className="card">
              <h2>{t("models")}</h2>
              <ul>{s.models.map((m) => <li key={m.adapter}><bdi>{m.adapter}</bdi>: <Badge v={m.available ? t("available") : t("unavailable")} tone={m.available ? "good" : "warn"} /> <span className="muted"><bdi>{m.reason}</bdi></span></li>)}</ul>
              <p>{t("offline_capable")}: {s.offline_capable ? t("yes") : t("no")} · {t("schema")}: {s.schema_version}</p>
            </div>
            {s.resources && (
              <div className="card">
                <h2>{t("resources")}</h2>
                <table><tbody>
                  <tr><td>{t("res_database")}</td><td>{fmtBytes(s.resources.database_bytes, fmtNum)}</td></tr>
                  <tr><td>{t("res_checkpoints")}</td><td>{fmtBytes(s.resources.checkpoints_bytes, fmtNum)}</td></tr>
                  <tr><td>{t("res_backups")}</td><td>{fmtBytes(s.resources.backups_bytes, fmtNum)}</td></tr>
                  <tr><td>{t("res_disk_free")}</td><td>{fmtBytes(s.resources.disk_free_bytes, fmtNum)} / {fmtBytes(s.resources.disk_total_bytes, fmtNum)}</td></tr>
                  <tr><td>{t("res_memory")}</td><td>{fmtBytes(s.resources.process_peak_rss_mb * (1 << 20), fmtNum)}</td></tr>
                  <tr><td>{t("res_load")}</td><td>{s.resources.load_average ? s.resources.load_average.map((x) => fmtNum(x)).join(" · ") : "—"} ({fmtNum(s.resources.cpus ?? 0)} {t("cpus")})</td></tr>
                </tbody></table>
              </div>
            )}
          </div>
        </>
      )}</Async>
      <Health />
      <Attention />
      <h2>{t("recent_tasks")}</h2>
      <Async q={tasks} empty={(d) => d.length === 0}>{(d) => (
        <table><thead><tr><th>{t("task")}</th><th>{t("status")}</th><th>{t("step")}</th><th>{t("created")}</th></tr></thead>
          <tbody>{d.slice(0, 8).map((x) => (
            <tr key={x.id}><td><a href={`#/tasks/${x.id}`}><ShortId v={x.id} /></a></td><td><Badge v={x.status} /></td><td>{x.current_step ?? "—"}</td><td>{fmtDate(x.updated_at)}</td></tr>
          ))}</tbody></table>
      )}</Async>
    </section>
  );
}

type Readiness = { overall: string; checks: { check: string; status: string; detail: string }[] };
type Adv = { advisories: Record<string, number>; newest_advisory_age_days: number | null };

function Health() {
  const { t, fmtNum } = useI18n();
  const r = useApi<Readiness>("/continuity/readiness");
  const a = useApi<Adv>("/advisories/status");
  const tone = (s: string) => (s === "ok" ? "good" : s === "warn" ? "warn" : "bad") as "good" | "warn" | "bad";
  return (
    <div className="grid2">
      <div className="card">
        <h2><a href="#/continuity">{t("readiness")}</a></h2>
        <Async q={r}>{(x) => (
          <>
            <p>{t("overall")}: <Badge v={x.overall} tone={tone(x.overall)} /></p>
            <ul className="small">{x.checks.filter((c) => c.status !== "ok").map((c) => <li key={c.check}><Badge v={c.status} tone={tone(c.status)} /> <bdi>{c.check}</bdi></li>)}</ul>
          </>
        )}</Async>
      </div>
      <div className="card">
        <h2><a href="#/security">{t("advisory_db")}</a></h2>
        <Async q={a}>{(x) => Object.keys(x.advisories).length === 0 ? <p><Badge v={t("not_imported")} tone="warn" /> <span className="muted">{t("vulns_unknown")}</span></p> : (
          <p>{fmtNum(Object.values(x.advisories).reduce((m, n) => m + n, 0))} {t("advisories_n")}
            {x.newest_advisory_age_days !== null && <span className="muted"> · {fmtNum(x.newest_advisory_age_days)} {t("days")}</span>}</p>
        )}</Async>
      </div>
    </div>
  );
}

type Incident = { kind: string; at: string | null; status: string; subject: string; project_id: string | null; detail: string };
type Risks = { risks: { project_id: string; project: string; subject: string; kind: string; score: number | null; explanation: string }[]; not_assessed: string[]; note: string };

function Attention() {
  const { t, fmtDate, fmtNum } = useI18n();
  const inc = useApi<Incident[]>("/incidents?limit=6");
  const risks = useApi<Risks>("/risks?limit=6");
  return (
    <div className="grid2">
      <div className="card" data-testid="incidents">
        <h2>{t("recent_incidents")}</h2>
        <Async q={inc} empty={(d) => d.length === 0}>{(d) => (
          <ul className="plain-list">{d.map((x) => (
            <li key={x.kind + x.subject + x.at}><Badge v={x.status} tone="bad" />{" "}
              {x.kind === "task" ? <a href={`#/tasks/${x.subject}`}><ShortId v={x.subject} /></a> : <ShortId v={x.subject} />}
              <span className="muted small"> · {fmtDate(x.at)}</span><div className="small"><bdi>{x.detail}</bdi></div></li>
          ))}</ul>
        )}</Async>
      </div>
      <div className="card" data-testid="current-risks">
        <h2>{t("current_risks")}</h2>
        <Async q={risks} empty={(d) => d.risks.length === 0 && d.not_assessed.length === 0}>{(d) => (
          <>
            {d.risks.length === 0 ? <p className="empty">{t("empty")}</p> : (
              <ul className="plain-list">{d.risks.map((r) => (
                <li key={r.project_id + r.kind + r.subject}><a href={`#/projects/${r.project_id}`}><bdi>{r.project}</bdi></a> · <code dir="ltr">{r.subject}</code>
                  {r.score !== null && <> · <strong>{fmtNum(r.score)}</strong></>}<div className="muted small"><bdi>{r.explanation}</bdi></div></li>
              ))}</ul>
            )}
            {d.not_assessed.length > 0 && <p className="muted small">{t("not_scanned")}: <bdi>{d.not_assessed.join("، ")}</bdi></p>}
            <p className="muted small"><bdi>{d.note}</bdi></p>
          </>
        )}</Async>
      </div>
    </div>
  );
}
