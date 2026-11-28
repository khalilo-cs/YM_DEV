import { useState } from "react";
import { Async, Code, useApi, useI18n } from "../ui";

type Report = { nodes: string[]; edges: [string, string][]; cycles: string[][]; critical_modules: string[]; note: string };
type Impact = { module: string; impacted: { module: string; path: string[]; is_test: boolean }[]; single_points_of_failure: string[]; note: string };

/** Layered drawing of the real import graph: a module is placed one layer after everything it imports. */
export default function GraphView({ id }: { id: string }) {
  const { t } = useI18n();
  const q = useApi<Report>(`/projects/${id}/graph`);
  const [sel, setSel] = useState<string | null>(null);
  const imp = useApi<Impact>(sel ? `/projects/${id}/impact?module=${encodeURIComponent(sel)}` : null);
  const hit = new Set(sel && imp.data && imp.data.module === sel ? imp.data.impacted.map((x) => x.module) : []);
  return (
    <Async q={q}>{(g) => {
      if (g.nodes.length === 0) return <p className="empty">{t("no_scan")}</p>;
      const deps = new Map<string, string[]>(g.nodes.map((n) => [n, []]));
      g.edges.forEach(([s, d]) => deps.get(s)?.push(d));
      const layer = new Map<string, number>();
      const depth = (n: string, seen: Set<string>): number => {
        if (layer.has(n)) return layer.get(n)!;
        if (seen.has(n)) return 0; // cycle: stop
        seen.add(n);
        const v = Math.max(0, ...(deps.get(n) ?? []).map((d) => depth(d, seen) + 1));
        layer.set(n, v);
        return v;
      };
      g.nodes.forEach((n) => depth(n, new Set()));
      const cols = new Map<number, string[]>();
      g.nodes.forEach((n) => { const l = layer.get(n)!; cols.set(l, [...(cols.get(l) ?? []), n]); });
      const W = 210, H = 34, maxRows = Math.max(...[...cols.values()].map((c) => c.length));
      const pos = new Map<string, { x: number; y: number }>();
      [...cols.entries()].forEach(([l, ns]) => ns.forEach((n, i) => pos.set(n, { x: 10 + l * W, y: 10 + i * H })));
      const width = 20 + cols.size * W, height = 20 + maxRows * H;
      const critical = new Set(g.critical_modules);
      const inCycle = new Set(g.cycles.flat());
      return (
        <div>
          <p className="muted"><bdi>{g.note}</bdi></p>
          <div className="graph" dir="ltr">
            <svg width={width} height={height} role="img" aria-label={t("graph")}>
              {g.edges.map(([s, d]) => { const a = pos.get(s)!, b = pos.get(d)!; return <line key={s + d} x1={a.x} y1={a.y + 12} x2={b.x + 170} y2={b.y + 12} className="edge" />; })}
              {g.nodes.map((n) => { const p = pos.get(n)!; return (
                <g key={n} transform={`translate(${p.x},${p.y})`} role="button" tabIndex={0} aria-pressed={sel === n} style={{ cursor: "pointer" }}
                  onClick={() => setSel(sel === n ? null : n)} onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setSel(sel === n ? null : n); } }}>
                  <rect width={170} height={24} rx={5} className={["node", inCycle.has(n) ? "cyc" : critical.has(n) ? "crit" : "", sel === n ? "sel" : hit.has(n) ? "hit" : ""].join(" ").trim()} />
                  <text x={8} y={16}>{n.length > 26 ? n.slice(0, 25) + "…" : n}</text><title>{n}</title>
                </g>); })}
            </svg>
          </div>
          <p>{t("critical_modules")}: {g.critical_modules.length === 0 ? "—" : g.critical_modules.map((m) => <Code key={m}>{m} </Code>)}</p>
          <p>{t("cycles")}: {g.cycles.length === 0 ? "—" : g.cycles.map((c, i) => <Code key={i}>{c.join(" → ")} </Code>)}</p>
          <p className="muted small">{t("graph_click_hint")}</p>
          {sel && <Async q={imp}>{(x) => (
            <div className="card" data-testid="impact">
              <h3>{t("failure_propagation")}: <Code>{x.module}</Code></h3>
              {x.impacted.length === 0 ? <p className="empty">{t("no_propagation")}</p> : (
                <table><thead><tr><th>{t("module")}</th><th>{t("path")}</th></tr></thead>
                  <tbody>{x.impacted.map((m) => <tr key={m.module}><td><Code>{m.module}</Code>{m.is_test && <> <span className="muted small">({t("test")})</span></>}</td>
                    <td className="small"><Code>{m.path.join(" ← ")}</Code></td></tr>)}</tbody></table>
              )}
              <p>{t("single_points")}: {x.single_points_of_failure.length === 0 ? "—" : x.single_points_of_failure.map((m) => <Code key={m}>{m} </Code>)}</p>
              <p className="muted small"><bdi>{x.note}</bdi></p>
            </div>
          )}</Async>}
        </div>
      );
    }}</Async>
  );
}
