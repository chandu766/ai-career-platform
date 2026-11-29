import { Routes, Route } from "react-router-dom";
import HomePage from "./pages/HomePage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import CandidateDashboard from "./pages/CandidateDashboard.jsx";
import RecruiterDashboard from "./pages/RecruiterDashboard.jsx";
import AdminDashboard from "./pages/AdminDashboard.jsx";
import JobsPage from "./pages/JobsPage.jsx";
import JobDetailPage from "./pages/JobDetailPage.jsx";
import InterviewPage from "./pages/InterviewPage.jsx";
import ProtectedRoute from "./routes/ProtectedRoute.jsx";
import Navbar from "./components/Navbar.jsx";
import useAuth from "./hooks/useAuth.js";

export default function App() {
  const { ready } = useAuth();
  if (!ready) return <div className="app-loading">Loading your workspace…</div>;
  return <div className="app-shell"><Navbar /><main><Routes>
    <Route path="/" element={<HomePage />} />
    <Route path="/login" element={<LoginPage />} /><Route path="/register" element={<RegisterPage />} />
    <Route path="/jobs" element={<JobsPage />} /><Route path="/jobs/:id" element={<JobDetailPage />} />
    <Route element={<ProtectedRoute roles={["candidate"]} />}><Route path="/candidate" element={<CandidateDashboard />} /><Route path="/interview/:appId" element={<InterviewPage />} /></Route>
    <Route element={<ProtectedRoute roles={["recruiter"]} />}><Route path="/recruiter" element={<RecruiterDashboard />} /></Route>
    <Route element={<ProtectedRoute roles={["admin"]} />}><Route path="/admin" element={<AdminDashboard />} /></Route>
    <Route path="*" element={<div className="page-wrap"><div className="glass-card"><h1>Page not found</h1></div></div>} />
  </Routes></main></div>;
}
