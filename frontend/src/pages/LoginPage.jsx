// // import { useState } from "react";import {Link,useNavigate} from "react-router-dom";import useAuth from "../hooks/useAuth.js";
// // export default function LoginPage(){const {login}=useAuth();const nav=useNavigate();const[email,setEmail]=useState("");const[password,setPassword]=useState("");const[busy,setBusy]=useState(false);const[err,setErr]=useState("");const submit=async e=>{e.preventDefault();setBusy(true);setErr("");try {
// //   const user = await login(email.trim(), password);

// //   if (user.role === "admin") {
// //     nav("/admin");
// //   } else if (user.role === "recruiter") {
// //     nav("/recruiter");
// //   } else {
// //     nav("/candidate");
// //   }

// //   window.location.reload();
// // }catch(e){setErr(e.response?.data?.detail||"Login failed")}finally{setBusy(false)}};return <div className="auth-page"><div className="auth-card"><div className="kicker">Welcome back</div><h1>Sign in.</h1><p className="muted">Continue your AI-powered career search.</p><form className="auth-form" onSubmit={submit}><label>Email<input className="input-dark" type="email" value={email} onChange={e=>setEmail(e.target.value)} required/></label><label>Password<input className="input-dark" type="password" value={password} onChange={e=>setPassword(e.target.value)} required/></label>{err&&<div style={{color:"#ff8799",fontSize:12}}>{String(err)}</div>}<button className="primary-btn" disabled={busy}>{busy?"Signing in…":"Sign in ↗"}</button></form><div className="auth-foot">New here? <Link to="/register">Create an account</Link></div></div></div>}



// import { useState } from "react";
// import { Link, useNavigate } from "react-router-dom";
// import useAuth from "../hooks/useAuth.js";

// const API_URL =
//   import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

// export default function LoginPage() {
//   const { login } = useAuth();
//   const nav = useNavigate();

//   const [mode, setMode] = useState("login");
//   const [email, setEmail] = useState("");
//   const [password, setPassword] = useState("");
//   const [otp, setOtp] = useState("");
//   const [newPassword, setNewPassword] = useState("");

//   const [busy, setBusy] = useState(false);
//   const [err, setErr] = useState("");
//   const [message, setMessage] = useState("");

//   // ---------------- LOGIN ----------------
//   const submit = async (e) => {
//     e.preventDefault();

//     setBusy(true);
//     setErr("");
//     setMessage("");

//     try {
//       const user = await login(email.trim(), password);

//       if (user.role === "admin") {
//         nav("/admin");
//       } else if (user.role === "recruiter") {
//         nav("/recruiter");
//       } else {
//         nav("/candidate");
//       }

//       window.location.reload();
//     } catch (e) {
//       setErr(e.response?.data?.detail || "Login failed");
//     } finally {
//       setBusy(false);
//     }
//   };

//   // ---------------- SEND OTP ----------------
//   const sendOTP = async (e) => {
//     e.preventDefault();

//     setBusy(true);
//     setErr("");
//     setMessage("");

//     try {
//       const response = await fetch(`${API_URL}/auth/forgot-password`, {
//         method: "POST",
//         headers: {
//           "Content-Type": "application/json",
//         },
//         body: JSON.stringify({
//           email: email.trim(),
//         }),
//       });

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(data.detail || "Failed to send OTP");
//       }

//       setMessage(
//         "If the email is registered, a password reset OTP has been sent."
//       );

//       setMode("otp");
//     } catch (e) {
//       setErr(e.message || "Failed to send OTP");
//     } finally {
//       setBusy(false);
//     }
//   };

//   // ---------------- VERIFY OTP ----------------
//   const verifyOTP = async (e) => {
//     e.preventDefault();

//     setBusy(true);
//     setErr("");
//     setMessage("");

//     try {
//       const response = await fetch(`${API_URL}/auth/verify-reset-otp`, {
//         method: "POST",
//         headers: {
//           "Content-Type": "application/json",
//         },
//         body: JSON.stringify({
//           email: email.trim(),
//           otp: otp.trim(),
//         }),
//       });

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(data.detail || "Invalid OTP");
//       }

//       setMessage("OTP verified successfully.");
//       setMode("reset");
//     } catch (e) {
//       setErr(e.message || "OTP verification failed");
//     } finally {
//       setBusy(false);
//     }
//   };

//   // ---------------- RESET PASSWORD ----------------
//   const resetPassword = async (e) => {
//     e.preventDefault();

//     setBusy(true);
//     setErr("");
//     setMessage("");

//     try {
//       const response = await fetch(`${API_URL}/auth/reset-password`, {
//         method: "POST",
//         headers: {
//           "Content-Type": "application/json",
//         },
//         body: JSON.stringify({
//           email: email.trim(),
//           otp: otp.trim(),
//           new_password: newPassword,
//         }),
//       });

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(data.detail || "Password reset failed");
//       }

//       setMessage("Password reset successfully. You can now sign in.");

//       setPassword("");
//       setOtp("");
//       setNewPassword("");

//       setMode("login");
//     } catch (e) {
//       setErr(e.message || "Password reset failed");
//     } finally {
//       setBusy(false);
//     }
//   };

//   // ---------------- FORGOT PASSWORD ----------------
//   if (mode === "forgot") {
//     return (
//       <div className="auth-page">
//         <div className="auth-card">
//           <div className="kicker">Password recovery</div>

//           <h1>Forgot password.</h1>

//           <p className="muted">
//             Enter your registered email and we'll send you a reset OTP.
//           </p>

//           <form className="auth-form" onSubmit={sendOTP}>
//             <label>
//               Email
//               <input
//                 className="input-dark"
//                 type="email"
//                 value={email}
//                 onChange={(e) => setEmail(e.target.value)}
//                 placeholder="Enter your email"
//                 required
//               />
//             </label>

//             {err && (
//               <div style={{ color: "#ff8799", fontSize: 12 }}>
//                 {String(err)}
//               </div>
//             )}

//             {message && (
//               <div style={{ color: "#7ee787", fontSize: 12 }}>
//                 {message}
//               </div>
//             )}

//             <button className="primary-btn" disabled={busy}>
//               {busy ? "Sending…" : "Send OTP ↗"}
//             </button>
//           </form>

//           <div className="auth-foot">
//             Remember your password?{" "}
//             <button
//               type="button"
//               onClick={() => {
//                 setMode("login");
//                 setErr("");
//                 setMessage("");
//               }}
//               style={{
//                 background: "none",
//                 border: "none",
//                 padding: 0,
//                 color: "inherit",
//                 cursor: "pointer",
//                 textDecoration: "underline",
//               }}
//             >
//               Sign in
//             </button>
//           </div>
//         </div>
//       </div>
//     );
//   }

//   // ---------------- OTP ----------------
//   if (mode === "otp") {
//     return (
//       <div className="auth-page">
//         <div className="auth-card">
//           <div className="kicker">Verification</div>

//           <h1>Enter OTP.</h1>

//           <p className="muted">
//             Enter the 6-digit OTP sent to your email address.
//           </p>

//           <form className="auth-form" onSubmit={verifyOTP}>
//             <label>
//               OTP
//               <input
//                 className="input-dark"
//                 type="text"
//                 inputMode="numeric"
//                 maxLength={6}
//                 value={otp}
//                 onChange={(e) =>
//                   setOtp(e.target.value.replace(/\D/g, ""))
//                 }
//                 placeholder="6-digit OTP"
//                 required
//               />
//             </label>

//             {err && (
//               <div style={{ color: "#ff8799", fontSize: 12 }}>
//                 {String(err)}
//               </div>
//             )}

//             {message && (
//               <div style={{ color: "#7ee787", fontSize: 12 }}>
//                 {message}
//               </div>
//             )}

//             <button className="primary-btn" disabled={busy}>
//               {busy ? "Verifying…" : "Verify OTP ↗"}
//             </button>
//           </form>

//           <div className="auth-foot">
//             Wrong email?{" "}
//             <button
//               type="button"
//               onClick={() => {
//                 setMode("forgot");
//                 setOtp("");
//                 setErr("");
//                 setMessage("");
//               }}
//               style={{
//                 background: "none",
//                 border: "none",
//                 padding: 0,
//                 color: "inherit",
//                 cursor: "pointer",
//                 textDecoration: "underline",
//               }}
//             >
//               Go back
//             </button>
//           </div>
//         </div>
//       </div>
//     );
//   }

//   // ---------------- RESET PASSWORD ----------------
//   if (mode === "reset") {
//     return (
//       <div className="auth-page">
//         <div className="auth-card">
//           <div className="kicker">New password</div>

//           <h1>Reset password.</h1>

//           <p className="muted">
//             Create a new password for your account.
//           </p>

//           <form className="auth-form" onSubmit={resetPassword}>
//             <label>
//               New Password
//               <input
//                 className="input-dark"
//                 type="password"
//                 value={newPassword}
//                 onChange={(e) => setNewPassword(e.target.value)}
//                 placeholder="Enter new password"
//                 minLength={8}
//                 required
//               />
//             </label>

//             <p className="muted" style={{ fontSize: 11 }}>
//               Password must contain at least 8 characters, one uppercase
//               letter, and one number.
//             </p>

//             {err && (
//               <div style={{ color: "#ff8799", fontSize: 12 }}>
//                 {String(err)}
//               </div>
//             )}

//             {message && (
//               <div style={{ color: "#7ee787", fontSize: 12 }}>
//                 {message}
//               </div>
//             )}

//             <button className="primary-btn" disabled={busy}>
//               {busy ? "Resetting…" : "Reset Password ↗"}
//             </button>
//           </form>

//           <div className="auth-foot">
//             Remembered your password?{" "}
//             <button
//               type="button"
//               onClick={() => {
//                 setMode("login");
//                 setErr("");
//                 setMessage("");
//               }}
//               style={{
//                 background: "none",
//                 border: "none",
//                 padding: 0,
//                 color: "inherit",
//                 cursor: "pointer",
//                 textDecoration: "underline",
//               }}
//             >
//               Sign in
//             </button>
//           </div>
//         </div>
//       </div>
//     );
//   }

//   // ---------------- LOGIN ----------------
//   return (
//     <div className="auth-page">
//       <div className="auth-card">
//         <div className="kicker">Welcome back</div>

//         <h1>Sign in.</h1>

//         <p className="muted">
//           Continue your AI-powered career search.
//         </p>

//         <form className="auth-form" onSubmit={submit}>
//           <label>
//             Email
//             <input
//               className="input-dark"
//               type="email"
//               value={email}
//               onChange={(e) => setEmail(e.target.value)}
//               required
//             />
//           </label>

//           <label>
//             Password
//             <input
//               className="input-dark"
//               type="password"
//               value={password}
//               onChange={(e) => setPassword(e.target.value)}
//               required
//             />
//           </label>

//           <div style={{ textAlign: "right", marginTop: "-6px" }}>
//             <button
//               type="button"
//               onClick={() => {
//                 setMode("forgot");
//                 setErr("");
//                 setMessage("");
//               }}
//               style={{
//                 background: "none",
//                 border: "none",
//                 padding: 0,
//                 color: "#8ab4ff",
//                 cursor: "pointer",
//                 fontSize: 12,
//               }}
//             >
//               Forgot password?
//             </button>
//           </div>

//           {err && (
//             <div style={{ color: "#ff8799", fontSize: 12 }}>
//               {String(err)}
//             </div>
//           )}

//           {message && (
//             <div style={{ color: "#7ee787", fontSize: 12 }}>
//               {message}
//             </div>
//           )}

//           <button className="primary-btn" disabled={busy}>
//             {busy ? "Signing in…" : "Sign in ↗"}
//           </button>
//         </form>

//         <div className="auth-foot">
//           New here? <Link to="/register">Create an account</Link>
//         </div>
//       </div>
//     </div>
//   );
// }

      // import { useState } from "react";import {Link,useNavigate} from "react-router-dom";import useAuth from "../hooks/useAuth.js";
      // export default function LoginPage(){const {login}=useAuth();const nav=useNavigate();const[email,setEmail]=useState("");const[password,setPassword]=useState("");const[busy,setBusy]=useState(false);const[err,setErr]=useState("");const submit=async e=>{e.preventDefault();setBusy(true);setErr("");try {
      //   const user = await login(email.trim(), password);
      
      //   if (user.role === "admin") {
      //     nav("/admin");
      //   } else if (user.role === "recruiter") {
      //     nav("/recruiter");
      //   } else {
      //     nav("/candidate");
      //   }
      
      //   window.location.reload();
      // }catch(e){setErr(e.response?.data?.detail||"Login failed")}finally{setBusy(false)}};return <div className="auth-page"><div className="auth-card"><div className="kicker">Welcome back</div><h1>Sign in.</h1><p className="muted">Continue your AI-powered career search.</p><form className="auth-form" onSubmit={submit}><label>Email<input className="input-dark" type="email" value={email} onChange={e=>setEmail(e.target.value)} required/></label><label>Password<input className="input-dark" type="password" value={password} onChange={e=>setPassword(e.target.value)} required/></label>{err&&<div style={{color:"#ff8799",fontSize:12}}>{String(err)}</div>}<button className="primary-btn" disabled={busy}>{busy?"Signing in…":"Sign in ↗"}</button></form><div className="auth-foot">New here? <Link to="/register">Create an account</Link></div></div></div>}
      
      
      
      import { useState } from "react";
      import { Link, useNavigate } from "react-router-dom";
      import useAuth from "../hooks/useAuth.js";
      
      const API_URL =
        import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";
      
      export default function LoginPage() {
        const { login } = useAuth();
        const nav = useNavigate();
      
        const [mode, setMode] = useState("login");
        const [email, setEmail] = useState("");
        const [password, setPassword] = useState("");
        const [otp, setOtp] = useState("");
        const [newPassword, setNewPassword] = useState("");
        const [showPassword, setShowPassword] = useState(false);
        const [showNewPassword, setShowNewPassword] = useState(false);
      
        const [busy, setBusy] = useState(false);
        const [err, setErr] = useState("");
        const [message, setMessage] = useState("");
      
        // ---------------- LOGIN ----------------
        const submit = async (e) => {
          e.preventDefault();
      
          setBusy(true);
          setErr("");
          setMessage("");
      
          try {
            const user = await login(email.trim(), password);
      
            if (user.role === "admin") {
              nav("/admin");
            } else if (user.role === "recruiter") {
              nav("/recruiter");
            } else {
              nav("/candidate");
            }
      
            window.location.reload();
          } catch (e) {
            setErr(e.response?.data?.detail || "Login failed");
          } finally {
            setBusy(false);
          }
        };
      
        // ---------------- SEND OTP ----------------
        const sendOTP = async (e) => {
          e.preventDefault();
      
          setBusy(true);
          setErr("");
          setMessage("");
      
          try {
            const response = await fetch(`${API_URL}/auth/forgot-password`, {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
              },
              body: JSON.stringify({
                email: email.trim(),
              }),
            });
      
            const data = await response.json();
      
            if (!response.ok) {
              throw new Error(data.detail || "Failed to send OTP");
            }
      
            setMessage(
              "If the email is registered, a password reset OTP has been sent."
            );
      
            setMode("otp");
          } catch (e) {
            setErr(e.message || "Failed to send OTP");
          } finally {
            setBusy(false);
          }
        };
      
        // ---------------- VERIFY OTP ----------------
        const verifyOTP = async (e) => {
          e.preventDefault();
      
          setBusy(true);
          setErr("");
          setMessage("");
      
          try {
            const response = await fetch(`${API_URL}/auth/verify-reset-otp`, {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
              },
              body: JSON.stringify({
                email: email.trim(),
                otp: otp.trim(),
              }),
            });
      
            const data = await response.json();
      
            if (!response.ok) {
              throw new Error(data.detail || "Invalid OTP");
            }
      
            setMessage("OTP verified successfully.");
            setMode("reset");
          } catch (e) {
            setErr(e.message || "OTP verification failed");
          } finally {
            setBusy(false);
          }
        };
      
        // ---------------- RESET PASSWORD ----------------
        const resetPassword = async (e) => {
          e.preventDefault();
      
          setBusy(true);
          setErr("");
          setMessage("");
      
          try {
            const response = await fetch(`${API_URL}/auth/reset-password`, {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
              },
              body: JSON.stringify({
                email: email.trim(),
                otp: otp.trim(),
                new_password: newPassword,
              }),
            });
      
            const data = await response.json();
      
            if (!response.ok) {
              throw new Error(data.detail || "Password reset failed");
            }
      
            setMessage("Password reset successfully. You can now sign in.");
      
            setPassword("");
            setOtp("");
            setNewPassword("");
      
            setMode("login");
          } catch (e) {
            setErr(e.message || "Password reset failed");
          } finally {
            setBusy(false);
          }
        };
      
        // ---------------- FORGOT PASSWORD ----------------
        if (mode === "forgot") {
          return (
            <div className="auth-page">
              <div className="auth-card">
                <div className="kicker">Password recovery</div>
      
                <h1>Forgot password.</h1>
      
                <p className="muted">
                  Enter your registered email and we'll send you a reset OTP.
                </p>
      
                <form className="auth-form" onSubmit={sendOTP}>
                  <label>
                    Email
                    <input
                      className="input-dark"
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="Enter your email"
                      required
                    />
                  </label>
      
                  {err && (
                    <div style={{ color: "#ff8799", fontSize: 12 }}>
                      {String(err)}
                    </div>
                  )}
      
                  {message && (
                    <div style={{ color: "#7ee787", fontSize: 12 }}>
                      {message}
                    </div>
                  )}
      
                  <button className="primary-btn" disabled={busy}>
                    {busy ? "Sending…" : "Send OTP ↗"}
                  </button>
                </form>
      
                <div className="auth-foot">
                  Remember your password?{" "}
                  <button
                    type="button"
                    onClick={() => {
                      setMode("login");
                      setErr("");
                      setMessage("");
                    }}
                    style={{
                      background: "none",
                      border: "none",
                      padding: 0,
                      color: "inherit",
                      cursor: "pointer",
                      textDecoration: "underline",
                    }}
                  >
                    Sign in
                  </button>
                </div>
              </div>
            </div>
          );
        }
      
        // ---------------- OTP ----------------
        if (mode === "otp") {
          return (
            <div className="auth-page">
              <div className="auth-card">
                <div className="kicker">Verification</div>
      
                <h1>Enter OTP.</h1>
      
                <p className="muted">
                  Enter the 6-digit OTP sent to your email address.
                </p>
      
                <form className="auth-form" onSubmit={verifyOTP}>
                  <label>
                    OTP
                    <input
                      className="input-dark"
                      type="text"
                      inputMode="numeric"
                      maxLength={6}
                      value={otp}
                      onChange={(e) =>
                        setOtp(e.target.value.replace(/\D/g, ""))
                      }
                      placeholder="6-digit OTP"
                      required
                    />
                  </label>
      
                  {err && (
                    <div style={{ color: "#ff8799", fontSize: 12 }}>
                      {String(err)}
                    </div>
                  )}
      
                  {message && (
                    <div style={{ color: "#7ee787", fontSize: 12 }}>
                      {message}
                    </div>
                  )}
      
                  <button className="primary-btn" disabled={busy}>
                    {busy ? "Verifying…" : "Verify OTP ↗"}
                  </button>
                </form>
      
                <div className="auth-foot">
                  Wrong email?{" "}
                  <button
                    type="button"
                    onClick={() => {
                      setMode("forgot");
                      setOtp("");
                      setErr("");
                      setMessage("");
                    }}
                    style={{
                      background: "none",
                      border: "none",
                      padding: 0,
                      color: "inherit",
                      cursor: "pointer",
                      textDecoration: "underline",
                    }}
                  >
                    Go back
                  </button>
                </div>
              </div>
            </div>
          );
        }
      
        // ---------------- RESET PASSWORD ----------------
        if (mode === "reset") {
          return (
            <div className="auth-page">
              <div className="auth-card">
                <div className="kicker">New password</div>
      
                <h1>Reset password.</h1>
      
                <p className="muted">
                  Create a new password for your account.
                </p>
      
                <form className="auth-form" onSubmit={resetPassword}>
                  <label>
                    New Password
                    <div style={{ position: "relative", width: "100%" }}>
                      <input
                        className="input-dark"
                        type={showNewPassword ? "text" : "password"}
                        value={newPassword}
                        onChange={(e) => setNewPassword(e.target.value)}
                        placeholder="Enter new password"
                        minLength={8}
                        required
                        style={{ width: "100%", paddingRight: 44, boxSizing: "border-box" }}
                      />
                      <button
                        type="button"
                        onClick={() => setShowNewPassword((visible) => !visible)}
                        aria-label={showNewPassword ? "Hide password" : "Show password"}
                        title={showNewPassword ? "Hide password" : "Show password"}
                        style={{
                          position: "absolute", right: 10, top: "50%", transform: "translateY(-50%)",
                          background: "none", border: "none", padding: 4, cursor: "pointer",
                          color: "#8ab4ff", fontSize: 18, lineHeight: 1,
                        }}
                      >
                        {showNewPassword ? "🙈" : "👁"}
                      </button>
                    </div>
                  </label>
      
                  <p className="muted" style={{ fontSize: 11 }}>
                    Password must contain at least 8 characters, one uppercase
                    letter, and one number.
                  </p>
      
                  {err && (
                    <div style={{ color: "#ff8799", fontSize: 12 }}>
                      {String(err)}
                    </div>
                  )}
      
                  {message && (
                    <div style={{ color: "#7ee787", fontSize: 12 }}>
                      {message}
                    </div>
                  )}
      
                  <button className="primary-btn" disabled={busy}>
                    {busy ? "Resetting…" : "Reset Password ↗"}
                  </button>
                </form>
      
                <div className="auth-foot">
                  Remembered your password?{" "}
                  <button
                    type="button"
                    onClick={() => {
                      setMode("login");
                      setErr("");
                      setMessage("");
                    }}
                    style={{
                      background: "none",
                      border: "none",
                      padding: 0,
                      color: "inherit",
                      cursor: "pointer",
                      textDecoration: "underline",
                    }}
                  >
                    Sign in
                  </button>
                </div>
              </div>
            </div>
          );
        }
      
        // ---------------- LOGIN ----------------
        return (
          <div className="auth-page">
            <div className="auth-card">
              <div className="kicker">Welcome back</div>
      
              <h1>Sign in.</h1>
      
              <p className="muted">
                Continue your AI-powered career search.
              </p>
      
              <form className="auth-form" onSubmit={submit}>
                <label>
                  Email
                  <input
                    className="input-dark"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                </label>
      
                <label>
                  Password
                  <div style={{ position: "relative", width: "100%" }}>
                    <input
                      className="input-dark"
                      type={showPassword ? "text" : "password"}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                      style={{ width: "100%", paddingRight: 44, boxSizing: "border-box" }}
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword((visible) => !visible)}
                      aria-label={showPassword ? "Hide password" : "Show password"}
                      title={showPassword ? "Hide password" : "Show password"}
                      style={{
                        position: "absolute", right: 10, top: "50%", transform: "translateY(-50%)",
                        background: "none", border: "none", padding: 4, cursor: "pointer",
                        color: "#8ab4ff", fontSize: 18, lineHeight: 1,
                      }}
                    >
                      {showPassword ? "👁" : "👁"}
                    </button>
                  </div>
                </label>
      
                <div style={{ textAlign: "right", marginTop: "-6px" }}>
                  <button
                    type="button"
                    onClick={() => {
                      setMode("forgot");
                      setErr("");
                      setMessage("");
                    }}
                    style={{
                      background: "none",
                      border: "none",
                      padding: 0,
                      color: "#8ab4ff",
                      cursor: "pointer",
                      fontSize: 12,
                    }}
                  >
                    Forgot password?
                  </button>
                </div>
      
                {err && (
                  <div style={{ color: "#ff8799", fontSize: 12 }}>
                    {String(err)}
                  </div>
                )}
      
                {message && (
                  <div style={{ color: "#7ee787", fontSize: 12 }}>
                    {message}
                  </div>
                )}
      
                <button className="primary-btn" disabled={busy}>
                  {busy ? "Signing in…" : "Sign in ↗"}
                </button>
              </form>
      
              <div className="auth-foot">
                New here? <Link to="/register">Create an account</Link>
              </div>
            </div>
          </div>
        );
      }
      
      