import { CheckCircle2, Download, Eye, Search, XCircle } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Badge } from "../components/ui/badge";
import { Button } from "../components/ui/button";
import { Card, CardTitle } from "../components/ui/card";
import { getCandidates, setCandidateDecision, shortlistPdfUrl } from "../lib/api";
import { recommendationClass } from "../lib/utils";

function scoreCell(label, value) {
  return (
    <div className="min-w-24">
      <div className="mb-1 flex justify-between text-[11px] font-semibold text-slate-500"><span>{label}</span><span>{value}/10</span></div>
      <div className="h-1.5 rounded-full bg-zinc-100"><div className="h-1.5 rounded-full bg-black" style={{ width: `${Number(value || 0) * 10}%` }} /></div>
    </div>
  );
}

export default function Candidates() {
  const [candidates, setCandidates] = useState([]);
  const [query, setQuery] = useState("");

  async function refreshCandidates() {
    setCandidates(await getCandidates());
  }

  useEffect(() => {
    refreshCandidates().catch(() => setCandidates([]));
  }, []);

  const filtered = useMemo(() => candidates.filter((candidate) => (
    candidate.name.toLowerCase().includes(query.toLowerCase())
    || (candidate.email || "").toLowerCase().includes(query.toLowerCase())
  )), [candidates, query]);

  async function updateDecision(candidate, decision) {
    await setCandidateDecision(candidate.id, decision, `HR marked candidate as ${decision} from shortlist table.`);
    await refreshCandidates();
  }

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">Candidates</h1>
          <p className="eyebrow">Clean ranked shortlist with HR decision controls.</p>
        </div>
        <a href={shortlistPdfUrl()} download="shortlist_report.pdf"><Button variant="secondary"><Download className="h-4 w-4" />Export Report</Button></a>
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        <Card><p className="text-3xl font-bold">{candidates.length}</p><p className="text-sm font-medium text-slate-500">Total Candidates</p></Card>
        <Card><p className="text-3xl font-bold">{candidates.length ? `${Math.round(candidates.reduce((sum, item) => sum + item.total_score, 0) / candidates.length)}%` : "0%"}</p><p className="text-sm font-medium text-slate-500">Average Match</p></Card>
        <Card><p className="text-3xl font-bold text-black">{candidates.filter((item) => item.recommendation === "Hire").length}</p><p className="text-sm font-medium text-slate-500">Hire</p></Card>
        <Card><p className="text-3xl font-bold text-zinc-500">{candidates.filter((item) => item.recommendation === "No Hire").length}</p><p className="text-sm font-medium text-slate-500">No Hire</p></Card>
      </div>

      <Card className="p-0">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 p-5">
          <CardTitle>Shortlist Table</CardTitle>
          <div className="flex h-10 w-full max-w-sm items-center gap-2 rounded-md border border-slate-200 bg-white px-3 text-sm text-slate-500">
            <Search className="h-4 w-4" />
            <input className="w-full bg-transparent outline-none" placeholder="Search candidates" value={query} onChange={(event) => setQuery(event.target.value)} />
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[860px] text-left text-sm">
            <thead className="bg-slate-50 text-xs font-bold uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3">Rank</th>
                <th>Candidate</th>
                <th>Overall</th>
                <th>Key Scores</th>
                <th>Status</th>
                <th>HR Decision</th>
                <th className="pr-5">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filtered.map((candidate) => {
                const breakdown = candidate.score_breakdown;
                return (
                  <tr key={candidate.id} className="align-middle hover:bg-slate-50/70">
                    <td className="px-5 py-4"><span className="grid h-8 w-8 place-items-center rounded-full bg-slate-100 text-xs font-bold">{candidate.rank}</span></td>
                    <td>
                      <p className="font-bold text-slate-950">{candidate.name}</p>
                      <p className="text-xs text-slate-500">{candidate.email || "No email extracted"}</p>
                    </td>
                    <td>
                      <p className="text-lg font-bold text-slate-950">{candidate.total_score}%</p>
                      <p className="text-xs text-slate-500">Weighted total</p>
                    </td>
                    <td>
                      <div className="grid max-w-sm grid-cols-2 gap-3">
                        {scoreCell("Skills", breakdown.skills_match?.score || 0)}
                        {scoreCell("Exp", breakdown.experience_relevance?.score || 0)}
                      </div>
                    </td>
                    <td><Badge className={recommendationClass(candidate.recommendation)}>{candidate.recommendation}</Badge></td>
                    <td>
                      <div className="flex flex-wrap gap-2">
                        <Button className="h-8 px-3" variant={candidate.recommendation === "Hire" ? "primary" : "secondary"} onClick={() => updateDecision(candidate, "Hire")}><CheckCircle2 className="h-4 w-4" />Hire</Button>
                        <Button className="h-8 px-3" variant={candidate.recommendation === "No Hire" ? "primary" : "secondary"} onClick={() => updateDecision(candidate, "No Hire")}><XCircle className="h-4 w-4" />No Hire</Button>
                      </div>
                    </td>
                    <td className="pr-5">
                      <Link to={`/candidate/${candidate.id}`}><Button variant="secondary" className="h-9 px-3"><Eye className="h-4 w-4" />View</Button></Link>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          {filtered.length === 0 && <p className="py-10 text-center text-sm text-slate-500">No candidates found.</p>}
        </div>
      </Card>
    </div>
  );
}
