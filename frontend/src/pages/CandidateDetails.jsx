import { ArrowLeft, Download, Flag, MapPin, Phone, Save } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import { PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer } from "recharts";
import { Badge } from "../components/ui/badge";
import { Button } from "../components/ui/button";
import { Card, CardTitle } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Textarea } from "../components/ui/textarea";
import { flagCandidate, getCandidate, jsonReportUrl, overrideScore, pdfReportUrl } from "../lib/api";
import { categoryRows, recommendationClass } from "../lib/utils";

export default function CandidateDetails() {
  const { id } = useParams();
  const [candidate, setCandidate] = useState(null);
  const [newScore, setNewScore] = useState("");
  const [reason, setReason] = useState("");
  const [flagReason, setFlagReason] = useState("");

  useEffect(() => {
    getCandidate(id).then(setCandidate);
  }, [id]);

  const radarData = useMemo(() => {
    if (!candidate) return [];
    return categoryRows(candidate.report.score_breakdown).map(([category, score]) => ({ category, score }));
  }, [candidate]);

  async function handleOverride() {
    await overrideScore(id, newScore, reason);
    setCandidate(await getCandidate(id));
    setNewScore("");
    setReason("");
  }

  async function handleFlag() {
    await flagCandidate(id, flagReason);
    setCandidate(await getCandidate(id));
    setFlagReason("");
  }

  if (!candidate) return <p className="text-sm text-muted">Loading candidate...</p>;
  const profile = candidate.report.candidate;

  return (
    <div className="page-shell">
      <div className="page-header">
        <div>
          <a href="/candidates" className="mb-4 inline-flex items-center gap-2 text-sm font-semibold text-slate-600"><ArrowLeft className="h-4 w-4" />Back to Candidates</a>
          <h1 className="page-title">{candidate.name}</h1>
          <div className="mt-2 flex flex-wrap gap-5 text-sm text-slate-500">
            <span>{profile.email || "No email extracted"}</span>
            <span className="inline-flex items-center gap-1"><Phone className="h-4 w-4" />{profile.phone || "No phone"}</span>
            <span className="inline-flex items-center gap-1"><MapPin className="h-4 w-4" />Location not extracted</span>
          </div>
        </div>
        <div className="rounded-lg border border-zinc-200 bg-white p-4 text-right shadow-[0_8px_28px_rgba(0,0,0,0.05)]">
          <p className="text-xs font-bold uppercase text-slate-500">Overall Score</p>
          <p className="mt-1 text-4xl font-bold text-black">{candidate.total_score}%</p>
          <Badge className={recommendationClass(candidate.recommendation)}>{candidate.recommendation}</Badge>
        </div>
      </div>

      <div className="border-b border-slate-200">
        <div className="flex gap-7 text-sm font-semibold text-slate-500">
          <span className="border-b-2 border-black pb-3 text-black">Overview</span>
          <span className="pb-3">Resume</span>
          <span className="pb-3">Score Breakdown</span>
          <span className="pb-3">AI Insights</span>
          <span className="pb-3">Raw Data</span>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[.8fr_1.2fr]">
        <Card>
          <CardTitle>Candidate Summary</CardTitle>
          <div className="mt-5 divide-y divide-slate-100 text-sm">
            <div className="grid grid-cols-2 py-3"><span className="text-slate-500">Experience</span><span className="font-semibold">{profile.experience ? "Extracted" : "Not extracted"}</span></div>
            <div className="grid grid-cols-2 py-3"><span className="text-slate-500">Current Role</span><span className="font-semibold">{profile.experience?.split(".")[0]?.slice(0, 40) || "Not extracted"}</span></div>
            <div className="grid grid-cols-2 py-3"><span className="text-slate-500">Education</span><span className="font-semibold">{profile.education || "Not extracted"}</span></div>
          </div>
          <div className="mt-5">
            <p className="text-sm font-semibold">Skills</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {profile.skills.map((skill) => <Badge key={skill} className="border-slate-200 bg-slate-50 text-slate-700">{skill}</Badge>)}
            </div>
          </div>
          <div className="mt-5">
            <p className="text-sm font-semibold">Certifications</p>
            <p className="mt-2 text-sm text-muted">{profile.certifications.join(", ") || "None extracted"}</p>
          </div>
        </Card>

        <Card>
          <CardTitle>Score Breakdown</CardTitle>
          <div className="mt-4 grid gap-6 lg:grid-cols-[1fr_.9fr]">
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={radarData}>
                  <PolarGrid />
                  <PolarAngleAxis dataKey="category" />
                  <Radar dataKey="score" stroke="#111111" fill="#111111" fillOpacity={0.16} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
            <div className="space-y-4">
              {radarData.map((row) => (
                <div key={row.category}>
                  <div className="mb-1 flex justify-between text-sm font-semibold"><span>{row.category}</span><span>{row.score}/10</span></div>
                  <div className="h-2 rounded-full bg-slate-100"><div className="h-2 rounded-full bg-black" style={{ width: `${row.score * 10}%` }} /></div>
                </div>
              ))}
            </div>
          </div>
          <div className="mt-5 rounded-lg bg-zinc-100 p-4">
            <p className="text-sm font-semibold text-black">AI Justification</p>
            <p className="mt-2 text-sm text-zinc-700">{candidate.report.ai_explanation}</p>
          </div>
        </Card>
      </div>

      <div className="grid gap-6 xl:grid-cols-2">
        <Card>
          <CardTitle>HR Score Override</CardTitle>
          <p className="mt-1 text-sm text-zinc-500">Change the weighted total with a required audit reason.</p>
          <div className="mt-4 space-y-3">
            <Input type="number" min="0" max="100" placeholder="New score" value={newScore} onChange={(event) => setNewScore(event.target.value)} />
            <Textarea placeholder="Override reason" value={reason} onChange={(event) => setReason(event.target.value)} />
            <Button onClick={handleOverride} disabled={!newScore || reason.length < 5}><Save className="h-4 w-4" />Save Override</Button>
          </div>
        </Card>
        <Card>
          <CardTitle>Visible HR Flag</CardTitle>
          <p className="mt-1 text-sm text-zinc-500">Flag this candidate for manual review. The note is stored in the report audit trail.</p>
          <div className="mt-4 space-y-3">
            <Textarea placeholder="Flag candidate with reason for HR review" value={flagReason} onChange={(event) => setFlagReason(event.target.value)} />
            <Button variant="secondary" onClick={handleFlag} disabled={flagReason.length < 5}><Flag className="h-4 w-4" />Flag Candidate</Button>
          </div>
          {candidate.overrides?.filter((item) => item.reason?.startsWith("FLAGGED:")).length > 0 && (
            <div className="mt-4 rounded-lg border border-zinc-300 bg-zinc-50 p-3">
              <p className="text-sm font-bold text-black">Active Flags</p>
              {candidate.overrides.filter((item) => item.reason?.startsWith("FLAGGED:")).map((item, index) => (
                <p key={index} className="mt-1 text-sm text-zinc-600">{item.reason.replace("FLAGGED:", "").trim()}</p>
              ))}
            </div>
          )}
          <div className="mt-5 flex flex-wrap gap-3">
            <a href={pdfReportUrl(id)}><Button><Download className="h-4 w-4" />PDF</Button></a>
            <a href={jsonReportUrl(id)}><Button variant="secondary"><Download className="h-4 w-4" />JSON</Button></a>
          </div>
        </Card>
      </div>
    </div>
  );
}
