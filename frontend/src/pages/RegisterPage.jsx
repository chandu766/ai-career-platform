// import {useState} from "react";import{Link,useNavigate}from"react-router-dom";import useAuth from"../hooks/useAuth.js";
// export default function RegisterPage(){const{register}=useAuth();const nav=useNavigate();const[form,setForm]=useState({email:"",password:"",full_name:"",role:"candidate"});const[busy,setBusy]=useState(false);const[err,setErr]=useState("");const set=(k,v)=>setForm({...form,[k]:v});const submit=async e=>{e.preventDefault();setBusy(true);setErr("");try{await register(form);nav("/");window.location.reload()}catch(e){setErr(e.response?.data?.detail?.[0]?.msg||e.response?.data?.detail||"Registration failed")}finally{setBusy(false)}};return <div className="auth-page"><div className="auth-card"><div className="kicker">Join the platform</div><h1>Create account.</h1><p className="muted">Build a profile that AI can match to the right opportunities.</p><form className="auth-form" onSubmit={submit}><label>Full name<input className="input-dark" value={form.full_name} onChange={e=>set("full_name",e.target.value)} required minLength={2}/></label><label>Email<input className="input-dark" type="email" value={form.email} onChange={e=>set("email",e.target.value)} required/></label><label>Password<input className="input-dark" type="password" value={form.password} onChange={e=>set("password",e.target.value)} required minLength={8}/></label><label>Account type<select className="input-dark" value={form.role} onChange={e=>set("role",e.target.value)}><option value="candidate">Candidate</option><option value="recruiter">Recruiter</option></select></label>{err&&<div style={{color:"#ff8799",fontSize:12}}>{String(err)}</div>}<button className="primary-btn" disabled={busy}>{busy?"Creating…":"Create account ↗"}</button></form><div className="auth-foot">Already registered? <Link to="/login">Sign in</Link></div></div></div>}

// <input
//   type="password"
//   value={password}
//   onChange={(e) => setPassword(e.target.value)}
// />


import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import useAuth from "../hooks/useAuth.js";

export default function RegisterPage() {
  const { register } = useAuth();
  const nav = useNavigate();

  const [form, setForm] = useState({
    email: "",
    password: "",
    full_name: "",
    role: "candidate",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  const set = (key, value) => {
    setForm({ ...form, [key]: value });
  };

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setErr("");

    try {
      await register(form);
      nav("/");
      window.location.reload();
    } catch (e) {
      setErr(
        e.response?.data?.detail?.[0]?.msg ||
          e.response?.data?.detail ||
          "Registration failed"
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="kicker">Join the platform</div>

        <h1>Create account.</h1>

        <p className="muted">
          Build a profile that AI can match to the right opportunities.
        </p>

        <form className="auth-form" onSubmit={submit}>
          <label>
            Full name
            <input
              className="input-dark"
              value={form.full_name}
              onChange={(e) => set("full_name", e.target.value)}
              required
              minLength={2}
            />
          </label>

          <label>
            Email
            <input
              className="input-dark"
              type="email"
              value={form.email}
              onChange={(e) => set("email", e.target.value)}
              required
            />
          </label>

          <label>
            Password
            <div style={{ position: "relative" }}>
              <input
                className="input-dark"
                type={showPassword ? "text" : "password"}
                value={form.password}
                onChange={(e) => set("password", e.target.value)}
                required
                minLength={8}
                style={{ paddingRight: "48px", boxSizing: "border-box" }}
              />

              <button
                type="button"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                title={showPassword ? "Hide password" : "Show password"}
                style={{
                  position: "absolute",
                  right: "10px",
                  top: "50%",
                  transform: "translateY(-50%)",
                  background: "transparent",
                  border: "none",
                  padding: "5px",
                  cursor: "pointer",
                  color: "#8ab4ff",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                {showPassword ? (
                  <svg
                    width="21"
                    height="21"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden="true"
                  >
                    <path d="M3 3l18 18" />
                    <path d="M10.6 10.6a2 2 0 002.8 2.8" />
                    <path d="M9.9 5.2A10.8 10.8 0 0112 5c5 0 8.5 4.5 9.5 7a11.8 11.8 0 01-3.1 4.3" />
                    <path d="M6.2 6.2A12.7 12.7 0 002.5 12c1 2.5 4.5 7 9.5 7 1.2 0 2.3-.3 3.3-.7" />
                  </svg>
                ) : (
                  <svg
                    width="21"
                    height="21"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    aria-hidden="true"
                  >
                    <path d="M2.5 12s3.5-7 9.5-7 9.5 7 9.5 7-3.5 7-9.5 7-9.5-7-9.5-7z" />
                    <circle cx="12" cy="12" r="3" />
                  </svg>
                )}
              </button>
            </div>
          </label>

          <label>
            Account type
            <select
              className="input-dark"
              value={form.role}
              onChange={(e) => set("role", e.target.value)}
            >
              <option value="candidate">Candidate</option>
              <option value="recruiter">Recruiter</option>
            </select>
          </label>

          {err && (
            <div style={{ color: "#ff8799", fontSize: 12 }}>
              {String(err)}
            </div>
          )}

          <button className="primary-btn" disabled={busy}>
            {busy ? "Creating…" : "Create account ↗"}
          </button>
        </form>

        <div className="auth-foot">
          Already registered? <Link to="/login">Sign in</Link>
        </div>
      </div>
    </div>
  );
}