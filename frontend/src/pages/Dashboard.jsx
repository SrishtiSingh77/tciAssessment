import { Check, CheckCircle2, Clock, FileText, FileUp, FolderUp, Sparkles, UploadCloud, Users, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { analyzeBatch, getCandidates, uploadFiles } from "../lib/api";
import { StatCard } from "../components/StatCard";
import { Button } from "../components/ui/button";
import { Card, CardTitle } from "../components/ui/card";
import { Textarea } from "../components/ui/textarea";

const timeline = ["Upload Resumes", "Add Job", "View Results"];

function uniqueFiles(files) {
  const map = new Map();
  files.forEach((file) => map.set(`${file.name}-${file.size}-${file.lastModified}`, file));
  return Array.from(map.values());
}

export default function Dashboard() {
  const fileRef = useRef(null);
  const folderRef = useRef(null);
  const [jdText, setJdText] = useState("");
  const [resumes, setResumes] = useState([]);
  const [candidates, setCandidates] = useState([]);
  const [status, setStatus] = useState("Ready");
  const [error, setError] = useState("");
  const [processingTime, setProcessingTime] = useState("-");

  useEffect(() => {
    getCandidates().then(setCandidates).catch(() => setCandidates([]));
  }, []);

  const stats = useMemo(() => {
    const total = candidates.length;
    const average = total ? `${Math.round(candidates.reduce((sum, item) => sum + item.total_score, 0) / total)}%` : "0%";
    const shortlisted = candidates.filter((item) => item.recommendation === "Hire").length;
    return { total, average, shortlisted };
  }, [candidates]);

  function addFiles(fileList) {
    const accepted = Array.from(fileList || []).filter((file) => /\.(pdf|docx)$/i.test(file.name));
    setResumes((current) => uniqueFiles([...current, ...accepted]));
  }

  async function handleAnalyze() {
    if (!jdText.trim() || resumes.length === 0) return;
    setError("");
    try {
      setStatus("Uploading");
      const upload = await uploadFiles(jdText, resumes, []);
      setStatus("Analyzing");
      const result = await analyzeBatch(upload.batch_id);
      setProcessingTime(`${result.processing_time_seconds}s`);
      setStatus("Complete");
      setCandidates(await getCandidates());
    } catch (err) {
      setStatus("Failed");
      setError(err.message || "Analysis failed. Make sure the FastAPI backend is running.");
    }
  }

  return (
    <div className="mx-auto max-w-6xl space-y-7">
      <div className="flex justify-center">
        <div className="grid w-full max-w-xl grid-cols-[1fr_1fr_1fr] items-start">
          {timeline.map((item, index) => (
            <div key={item} className="relative flex flex-col items-center text-center">
              {index < timeline.length - 1 && <div className="absolute left-1/2 top-6 h-px w-full bg-zinc-300" />}
              <div className={`relative z-10 grid h-12 w-12 place-items-center rounded-full border text-lg font-bold ${index === 0 ? "border-black bg-black text-white" : "border-zinc-300 bg-white text-zinc-400"}`}>{index + 1}</div>
              <p className={`mt-3 font-bold ${index === 0 ? "text-black" : "text-zinc-400"}`}>{item}</p>
            </div>
          ))}
        </div>
      </div>

      <Card className="border-dashed border-zinc-400 bg-white p-0">
        <div className="grid min-h-[360px] place-items-center px-6 py-12 text-center">
          <div>
            <div className="mx-auto grid h-16 w-16 place-items-center rounded-xl bg-zinc-100 text-black">
              <UploadCloud className="h-8 w-8" />
            </div>
            <p className="mt-6 text-lg font-semibold text-black">Drag & drop or choose files to upload</p>
            <p className="mt-2 text-sm text-zinc-500">PDF or DOCX resumes. Select multiple files together or choose a folder.</p>
            <div className="mt-6 flex flex-wrap justify-center gap-3">
              <Button onClick={() => fileRef.current?.click()}><UploadCloud className="h-4 w-4" />Choose Files</Button>
              <Button variant="secondary" onClick={() => folderRef.current?.click()}><FolderUp className="h-4 w-4" />Choose Folder</Button>
            </div>
            <input ref={fileRef} className="hidden" type="file" accept=".pdf,.docx" multiple onChange={(event) => addFiles(event.target.files)} />
            <input ref={folderRef} className="hidden" type="file" accept=".pdf,.docx" multiple webkitdirectory="" directory="" onChange={(event) => addFiles(event.target.files)} />
          </div>
        </div>
      </Card>

      {resumes.length > 0 && (
        <Card>
          <div className="flex items-center justify-between">
            <CardTitle>Selected Resume Batch</CardTitle>
            <span className="rounded-full border border-zinc-300 px-3 py-1 text-sm font-bold">{resumes.length} files</span>
          </div>
          <div className="mt-4 grid gap-2 md:grid-cols-2">
            {resumes.map((file, index) => (
              <div key={`${file.name}-${file.size}`} className="flex items-center gap-3 rounded-md border border-zinc-200 px-3 py-2">
                <span className="grid h-7 w-7 place-items-center rounded-full bg-zinc-100 text-xs font-bold">{index + 1}</span>
                <span className="min-w-0 flex-1 truncate text-sm font-semibold">{file.name}</span>
                <button className="text-zinc-400 hover:text-black" onClick={() => setResumes((current) => current.filter((_, itemIndex) => itemIndex !== index))}><X className="h-4 w-4" /></button>
              </div>
            ))}
          </div>
        </Card>
      )}

      <Card>
        <div className="flex items-start gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-md bg-zinc-100 text-black"><FileText className="h-5 w-5" /></div>
          <div>
            <CardTitle>Paste Job Description</CardTitle>
            <p className="mt-1 text-sm text-zinc-500">The JD is intentionally cleared on refresh so old assignments do not leak into a new run.</p>
          </div>
        </div>
        <Textarea className="mt-4 min-h-48 bg-white" placeholder="Paste job description here..." value={jdText} onChange={(event) => setJdText(event.target.value)} />
      </Card>

      <Button className="h-12 w-full text-base" onClick={handleAnalyze} disabled={!jdText.trim() || resumes.length === 0 || status === "Analyzing"}>
        <Sparkles className="h-5 w-5" />
        Analyze Batch
      </Button>
      <p className="text-center text-sm text-zinc-500">{status === "Ready" ? "Upload resumes, add JD, then view ranked results." : status}</p>
      {error && <div className="rounded-lg border border-zinc-300 bg-white px-4 py-3 text-sm font-semibold text-black">{error}</div>}

      <div className="grid gap-4 md:grid-cols-4">
        <StatCard label="Total Candidates" value={stats.total} icon={Users} />
        <StatCard label="Average Match Score" value={stats.average} icon={CheckCircle2} />
        <StatCard label="Shortlisted" value={stats.shortlisted} icon={FileUp} />
        <StatCard label="Processing Time" value={processingTime} icon={Clock} />
      </div>
    </div>
  );
}
