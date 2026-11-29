import { useEffect, useState } from "react";
import { api } from "../api/client.js";

export default function AdminDashboard(){
 const [metrics,setMetrics]=useState(null),[users,setUsers]=useState([]),[err,setErr]=useState("");
 const load=async()=>{try{const [{data:m},{data:u}]=await Promise.all([api.get("/admin/metrics"),api.get("/admin/users")]);setMetrics(m);setUsers(u||[])}catch(e){setErr(e.response?.data?.detail||"Could not load admin data")}};
 useEffect(()=>{load()},[]);
 const toggleActive=async(u)=>{try{await api.patch(`/admin/users/${u.id}`,{is_active:!u.is_active});load()}catch(e){setErr(e.response?.data?.detail||"Update failed")}};
 return <div className="page-wrap"><div className="page-heading"><div><div className="kicker">Platform control</div><h1 className="page-title">Command center.</h1><p className="muted">Monitor the recruitment platform and manage account access.</p></div></div>{err&&<div className="error-note">{String(err)}</div>}
 <div className="metric-grid">{metrics&&Object.entries(metrics).map(([k,v])=><div className="metric-card" key={k}><span>{k.replace(/_/g," ")}</span><b>{v}</b><i>LIVE</i></div>)}</div>
 <section className="glass-card dashboard-panel"><div className="panel-head"><div><div className="kicker">01 · Identity layer</div><h2>User management</h2></div><span className="muted small">{users.length} accounts</span></div><div className="user-list">{users.map(u=><div className="user-row" key={u.id}><div><b>{u.full_name||"Unnamed user"}</b><div className="muted small">{u.email}</div></div><div className="user-actions"><span className="tag">{u.role}</span><span className={`status-label ${u.is_active?"active":"inactive"}`}>{u.is_active?"ACTIVE":"DISABLED"}</span><button className="secondary-btn" onClick={()=>toggleActive(u)}>{u.is_active?"Disable":"Enable"}</button></div></div>)}</div></section></div>
}
