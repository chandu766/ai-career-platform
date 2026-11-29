import { Link, NavLink } from "react-router-dom";
import useAuth from "../hooks/useAuth.js";

export default function Navbar() {
  const { user, logout } = useAuth();
  return (
    <header className="site-nav">
      <Link to="/" className="brand-mark"><span className="brand-sun">✺</span><span>AI CAREER</span></Link>
      <nav className="nav-links">
        <NavLink to="/jobs">Jobs</NavLink>
        <a href="/#how-it-works">How it works</a>
        <a href="/#ai-match">AI matching</a>
        <a href="/#about">About</a>
      </nav>
      <div className="nav-actions">
        {user ? <>
          <Link to={user.role === "candidate" ? "/candidate" : user.role === "recruiter" ? "/recruiter" : "/admin"} className="nav-login">Dashboard</Link>
          <button onClick={logout} className="nav-cta">Sign out</button>
        </> : <>
          <Link to="/login" className="nav-login">Sign in</Link>
          <Link to="/register" className="nav-cta">Get started <span>↗</span></Link>
        </>}
      </div>
    </header>
  );
}
