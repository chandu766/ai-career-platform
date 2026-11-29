import { Navigate, Outlet } from "react-router-dom";
import useAuth from "../hooks/useAuth.js";

export default function ProtectedRoute({ roles }) {
  const { user, ready } = useAuth();
  if (!ready) return <div className="p-10 text-slate-500">Checking auth…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) {
    return (
      <div className="card p-6 mt-6">
        <h2 className="text-lg font-semibold text-rose-700">Access denied</h2>
        <p className="text-sm text-slate-600 mt-1">
          This page requires role(s): {roles.join(", ")}. You are signed in as <b>{user.role}</b>.
        </p>
      </div>
    );
  }
  return <Outlet />;
}
