import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api } from "../api/client.js";

function JobCard({ job }) {
  const external = job.source === "web";
  const content = <div className="job-card">
    <div className="job-top"><div><div className="job-title">{job.title}</div><div className="job-company">{job.company || "Company"}</div></div><span className="tag">{external ? "WEB" : "PLATFORM"}</span></div>
    <div className="job-location">⌖ {job.location || "Location not specified"}</div>
    <p className="muted" style={{fontSize:13,lineHeight:1.55}}>{job.description}</p>
    <div>{(job.required_skills || []).slice(0,6).map(s => <span className="tag" key={s}>{s}</span>)}</div>
    <div style={{display:"flex",justifyContent:"space-between",alignItems:"center",marginTop:16}}><span className="match">{job.match_score != null ? `${Math.round(job.match_score*100)}% relevance` : "AI-ready result"}</span><span style={{color:"#fff",fontSize:12}}>{external ? "View source ↗" : "View role →"}</span></div>
  </div>;
  return external ? <a href={job.url} target="_blank" rel="noreferrer">{content}</a> : <Link to={`/jobs/${job.id}`}>{content}</Link>;
}

export default function JobsPage(){
 const [params,setParams]=useSearchParams(); const [q,setQ]=useState(params.get("q")||""); const [loc,setLoc]=useState(params.get("location")||""); const [jobs,setJobs]=useState([]); const [loading,setLoading]=useState(false); const [note,setNote]=useState("");
 const load=async()=>{setLoading(true);try{const {data}=await api.get("/jobs/search",{params:{q:q||undefined,location:loc||undefined,limit:40,web:true}});setJobs(data.items||[]);setNote(data.note||"");}catch(e){setNote(e.response?.data?.detail||"Search unavailable");}finally{setLoading(false)}};
 useEffect(()=>{const t=setTimeout(load,250);return()=>clearTimeout(t)},[q,loc]);
 const submit=e=>{e.preventDefault();setParams({q,location:loc})};
 return <div className="page-wrap"><div className="page-heading"><div><div className="kicker">Discovery engine</div><h1 className="page-title">Search the market.</h1><div className="muted">Platform jobs and web opportunities, unified in one AI-ready feed.</div></div><div className="muted" style={{fontSize:12}}>{jobs.length} results</div></div>
 <form onSubmit={submit} className="glass-card" style={{padding:10,display:"grid",gridTemplateColumns:"1fr 1fr auto",gap:8,marginBottom:20}}><input className="input-dark" placeholder="Python Developer" value={q} onChange={e=>setQ(e.target.value)}/><input className="input-dark" placeholder="Bangalore" value={loc} onChange={e=>setLoc(e.target.value)}/><button className="primary-btn">Search ↗</button></form>
 {note&&<div className="muted" style={{fontSize:12,marginBottom:15}}>{note}</div>}{loading?<div className="muted">Searching…</div>:<div className="job-grid">{jobs.map((j,i)=><JobCard job={j} key={`${j.source}-${j.id||i}`}/>)}</div>}{!loading&&!jobs.length&&<div className="glass-card" style={{padding:30}}><div style={{fontSize:18}}>No matching roles yet.</div><div className="muted" style={{marginTop:6}}>Try a broader title or location, or ask a recruiter to publish a role.</div></div>}</div>
}
