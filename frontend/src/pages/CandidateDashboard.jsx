import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client.js";
import ScoreRing from "../components/ScoreRing.jsx";

export default function CandidateDashboard() {
  const [apps, setApps] = useState([]);
  const [recs, setRecs] = useState([]);
  const [resumes, setResumes] = useState([]);
  const [newResume, setNewResume] = useState(null);
  const [busy, setBusy] = useState(false);
  const [uploadError, setUploadError] = useState("");

  
const deleteResume = async (resumeId) => {
  if (!window.confirm("Are you sure you want to delete this resume?")) {
    return;
  }

  setBusy(true);
  setUploadError("");

  try {
    await api.delete(`/resumes/${resumeId}`);
    setResumes([]);
    setNewResume(null);

    // Refresh recommendations and applications
    await load();
  } catch (e) {
    setUploadError(
      e.response?.data?.detail || "Resume could not be deleted."
    );
  } finally {
    setBusy(false);
  }
};


  const load = async () => {
    try {
      const [{ data: a }, { data: r }, { data: resumesData }] = await Promise.all([
        api.get("/applications/me"), api.get("/ai/recommendations"), api.get("/resumes/me"),
      ]);
      setApps(a || []); setRecs(r.items || []); setResumes((resumesData || []).slice(0, 1));
    } catch (e) { console.error("Dashboard loading failed:", e); }
  };
  useEffect(() => {
  load();

  const interval = setInterval(() => {
    load();
  }, 5000);

  return () => clearInterval(interval);
}, []);

  const uploadResume = async () => {
    if (!newResume) return;
    setBusy(true); setUploadError("");
    const fd = new FormData(); fd.append("file", newResume);
    try {
      const { data } = await api.post("/resumes/upload", fd, { headers: { "Content-Type": "multipart/form-data" } });
      setResumes([data]); setNewResume(null);
      const [{ data: appsData }, { data: recsData }] = await Promise.all([
        api.get("/applications/me"), api.get("/ai/recommendations"),
      ]);
      setApps(appsData || []); setRecs(recsData.items || []);
    } catch (e) {
      setUploadError(e.response?.data?.detail || "Resume upload failed. Please try again.");
    } finally { setBusy(false); }
  };
  const updateStatus = async (app, status) => {
    try {
      await api.patch(`/applications/${app.id}/status`, {
      status,
    });

    setApps((current) =>
      current.map((item) =>
        item.id === app.id
          ? { ...item, status }
          : item
      )
    );
  } catch (e) {
    console.error(
      "Status update failed:",
      e.response?.data?.detail || e
    );
  }
};
  



  
  

  return (
    <div className="page-wrap">
      <div className="page-heading">
        <div><div className="kicker">Candidate workspace</div><h1 className="page-title">Your career cockpit.</h1><p className="muted">Upload once. Discover roles, track applications, and let AI surface your strongest matches.</p></div>
        <Link to="/jobs" className="primary-btn">Find roles ↗</Link>
      </div>

      <div className="dashboard-grid dashboard-grid-wide">
        <section className="glass-card dashboard-panel">
          <div className="panel-head"><div><div className="kicker">01 · Profile signal</div><h2>Resume intelligence</h2></div><span className="status-dot">● AI READY</span></div>
          <div className="upload-box">
            <div><div className="upload-title">Build your matching profile</div><div className="muted small">PDF, DOC, DOCX or TXT · up to 8 MB</div></div>
            <div className="upload-actions"><input type="file" accept=".pdf,.txt,.doc,.docx" onChange={(e) => setNewResume(e.target.files?.[0] || null)} /><button className="primary-btn" disabled={busy || !newResume} onClick={uploadResume}>{busy ? "Parsing…" : "Upload resume"}</button></div>
          </div>
          {uploadError && <div className="error-note">{String(uploadError)}</div>}
          {!!resumes.length && <div className="resume-list">
            {resumes.map((r) => <div key={r.id} className="resume-row"><div><b>{r.original_filename}</b><div className="muted small">{r.skills?.length || 0} parsed skills · {r.experience_years || 0}y experience</div>
              {r.skills?.length > 0 && (<div className="mt-2 flex flex-wrap gap-1">{r.skills.map((skill, index) => (<span key={`${skill}-${index}`} className="inline-flex items-center rounded-full bg-brand-100 px-2.5 py-1 text-xs font-medium text-brand-700">{skill}</span>))}</div>)}
            
</div>
<div className="flex items-center gap-2">
  <span className="tag">PARSED</span>
  <button
    type="button"
    className="secondary-btn"
    disabled={busy}
    onClick={() => deleteResume(r.id)}
  >
    {busy ? "Please wait..." : "Delete Resume"}
  </button>
</div>
</div>
)}

{/* Keep the surrounding `resumes.map((r) => ...` code unchanged.

## Step 3 — Save and test

1. Press **Ctrl + S**.
2. Rebuild the frontend from your project terminal:

   ```powershell
   docker compose build web
   docker compose up -d --no-deps web
   ```

3. Refresh `http://localhost:5173` using **Ctrl + Shift + R**.
4. Open your candidate dashboard and test **Delete Resume**.

**Important:** Your backend intentionally prevents deleting a resume that is linked to an existing application. If you see that message, the resume is being preserved for application history. We'll handle replacement behavior safely rather than deleting that history.

After testing, tell me whether the Delete Resume button appears and what happens when you click it. */}
          </div>}
        </section>

        <section className="glass-card dashboard-panel highlight-panel"><div className="kicker">02 · AI discovery</div><h2>Recommended for you</h2><p className="muted">Roles ranked against your latest resume profile.</p>
          {!recs.length ? <div className="empty-state"><div className="empty-icon">✦</div><b>{resumes.length ? "No platform matches yet." : "Upload a resume to unlock matching."}</b><p className="muted small">{resumes.length ? "Search the market for more opportunities or wait for a recruiter role that fits your profile." : "Your parsed skills and experience will power personalized recommendations."}</p><Link to="/jobs" className="secondary-btn">Search all roles →</Link></div> : <div className="recommend-list">{recs.slice(0, 6).map((r) => <Link to={`/jobs/${r.job_id}`} className="recommend-row" key={r.job_id}><div><b>{r.title}</b><div className="muted small">{r.company} · {r.location}</div>{r.missing_skills?.length > 0 && <div className="small gap-text">Skill gap: {r.missing_skills.slice(0, 3).join(", ")}</div>}</div><ScoreRing value={r.score} /></Link>)}</div>}
        </section>
      </div>

      <section className="glass-card dashboard-panel"><div className="panel-head"><div><div className="kicker">03 · Application tracker</div><h2>My applications</h2></div><span className="muted small">{apps.length} submitted</span></div>
        {!apps.length ? <div className="empty-inline"><span>Nothing submitted yet.</span><Link to="/jobs">Browse open roles →</Link></div> : <div className="application-list">{apps.map((a) => <div className="application-row" key={a.id}><div><b>Application #{a.id}</b><div className="muted small">Job #{a.job_id} · submitted {new Date(a.applied_at).toLocaleString()}</div></div><div className="application-actions">
  <ScoreRing value={a.match_score} />

  {a.resume_id && (
    <button
      className="secondary-btn"
      onClick={() =>
        window.open(`/api/v1/applications/${a.id}/resume`, "_blank")
      }
    >
      View Resume ↗
    </button>
  )}

  <Link
    className="secondary-btn"
    to={`/interview/${a.id}`}
  >
    AI interview →
  </Link>

  {a.job_is_open === false ? (
  <span className="tag">JOB CLOSED</span>
) : a.status === "shortlisted" ? (
  <span className="tag">✓ SHORTLISTED</span>
) : a.status === "rejected" ? (
  <span className="tag">✕ REJECTED</span>
) : (
  <span className="tag">APPLIED</span>
)}

 
</div></div>)}</div>}
      </section>
    </div>
  );
}

