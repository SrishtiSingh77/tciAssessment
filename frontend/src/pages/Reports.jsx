import { Download, FileText, Plus } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { Badge } from "../components/ui/badge";
import { Button } from "../components/ui/button";
import { Card, CardTitle } from "../components/ui/card";
import { getCandidates, shortlistHtmlUrl, shortlistJsonUrl, shortlistPdfUrl } from "../lib/api";
import { recommendationClass } from "../lib/utils";

export default function Reports() {
  const [candidates, setCandidates] = useState([]);

  useEffect(() => {
    getCandidates().then(setCandidates).catch(() => setCandidates([]));
  }, []);

  const distribution = useMemo(() => {
    const excellent = candidates.filter((item) => item.total_score >= 80).length;
    const good = candidates.filter((item) => item.total_score >= 60 && item.total_score < 80).length;
    const low = candidates.filter((item) => item.total_score < 60).length;
    return [
      { name: "Excellent", value: excellent, color: "#111111" },
      { name: "Good", value: good, color: "#737373" },
      { name: "Low", value: low, color: "#d4d4d4" },
    ].filter((item) => item.value > 0);
  }, [candidates]);

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <h1 className="page-title">Reports</h1>
          <p className="eyebrow">Download and share screening reports.</p>
        </div>
        <a href={shortlistPdfUrl()} download="shortlist_report.pdf" target="_blank" rel="noreferrer"><Button><Plus className="h-4 w-4" />Generate New Report</Button></a>
      </div>

      <Card className="flex flex-wrap items-center justify-between gap-6">
        <div className="flex items-center gap-4">
          <div className="grid h-12 w-12 place-items-center rounded-lg bg-zinc-100 text-black"><FileText className="h-6 w-6" /></div>
          <div>
            <p className="text-lg font-bold">AI Enablement Intern - Screening Report</p>
            <p className="text-sm text-zinc-500">Generated from the latest resume analysis batch</p>
          </div>
        </div>
        <div className="flex gap-12">
          <div><p className="text-3xl font-bold">{candidates.length}</p><p className="text-sm text-zinc-500">Total Candidates</p></div>
          <div><p className="text-3xl font-bold">{candidates.filter((item) => item.recommendation === "Hire").length}</p><p className="text-sm text-zinc-500">Shortlisted</p></div>
        </div>
      </Card>

      <div className="grid gap-6 xl:grid-cols-[1fr_.9fr]">
        <Card>
          <CardTitle>Report Preview</CardTitle>
          <div className="mt-4 overflow-hidden rounded-lg border border-zinc-200">
            <table className="w-full text-left text-sm">
              <thead className="bg-zinc-100 text-xs font-bold uppercase text-zinc-500">
                <tr><th className="px-4 py-3">Rank</th><th>Candidate</th><th>Score</th><th>Recommendation</th></tr>
              </thead>
              <tbody className="divide-y divide-zinc-100">
                {candidates.slice(0, 5).map((candidate) => (
                  <tr key={candidate.id}>
                    <td className="px-4 py-4">{candidate.rank}</td>
                    <td className="font-semibold">{candidate.name}</td>
                    <td>{candidate.total_score}%</td>
                    <td><Badge className={recommendationClass(candidate.recommendation)}>{candidate.recommendation}</Badge></td>
                  </tr>
                ))}
              </tbody>
            </table>
            {candidates.length === 0 && <p className="py-8 text-center text-sm text-zinc-500">Analyze resumes to generate a ranked shortlist report.</p>}
          </div>
        </Card>

        <Card>
          <CardTitle>Score Distribution</CardTitle>
          <div className="mt-4 grid gap-4 md:grid-cols-[220px_1fr]">
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={distribution} dataKey="value" innerRadius={58} outerRadius={86} paddingAngle={3}>
                    {distribution.map((entry) => <Cell key={entry.name} fill={entry.color} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="flex flex-col justify-center gap-4">
              {distribution.map((item) => (
                <div key={item.name} className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2"><span className="h-3 w-3 rounded-full" style={{ background: item.color }} />{item.name}</span>
                  <strong>{item.value}</strong>
                </div>
              ))}
            </div>
          </div>
        </Card>
      </div>

      <Card>
        <CardTitle>Export Report</CardTitle>
        <p className="mt-2 text-sm text-zinc-500">Exports include ranked candidates, dimension-level scores, weighted totals, justifications, recommendations, overrides, and flags.</p>
        <div className="mt-5 flex flex-wrap gap-4">
          <a href={shortlistPdfUrl()} download="shortlist_report.pdf" target="_blank" rel="noreferrer"><Button><Download className="h-4 w-4" />Download PDF</Button></a>
          <a href={shortlistJsonUrl()} download="shortlist_report.json" target="_blank" rel="noreferrer"><Button variant="secondary"><Download className="h-4 w-4" />Download JSON</Button></a>
          <a href={shortlistHtmlUrl()} download="shortlist_report.html" target="_blank" rel="noreferrer"><Button variant="secondary"><Download className="h-4 w-4" />Download HTML</Button></a>
        </div>
      </Card>
    </div>
  );
}
