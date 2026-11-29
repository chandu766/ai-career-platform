import { useEffect, useState } from "react";
import { api } from "../api/client.js";
import ScoreRing from "../components/ScoreRing.jsx";

const empty = {
  title: "",
  company: "",
  location: "",
  description: "",
  required_skills: "",
  min_experience_years: 0,
  salary_min: "",
  salary_max: "",
};

export default function RecruiterDashboard() {
  const [jobs, setJobs] = useState([]);
  const [form, setForm] = useState(empty);
  const [active, setActive] = useState(null);
  const [applicants, setApplicants] = useState([]);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  const load = async () => {
    try {
      const { data } = await api.get("/jobs", {
        params: { limit: 100 },
      });
      setJobs(data || []);
    } catch (e) {
      setErr(e.response?.data?.detail || "Could not load jobs");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const create = async (e) => {
    e.preventDefault();
    setBusy(true);
    setErr("");

    try {
      await api.post("/jobs", {
        ...form,
        required_skills: form.required_skills
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        min_experience_years:
          Number(form.min_experience_years) || 0,
        salary_min: form.salary_min
          ? Number(form.salary_min)
          : null,
        salary_max: form.salary_max
          ? Number(form.salary_max)
          : null,
      });

      setForm(empty);
      await load();
    } catch (e) {
      setErr(e.response?.data?.detail || "Create failed");
    } finally {
      setBusy(false);
    }
  };

  const openApplicants = async (job) => {
    setActive(job);

    try {
      const { data } = await api.get(
        `/jobs/${job.id}/applicants`
      );
      setApplicants(data || []);
    } catch (e) {
      setErr(
        e.response?.data?.detail ||
          "Could not load applicants"
      );
    }
  };

  const updateStatus = async (app, status) => {
  try {
    setErr("");

    await api.patch(`/applications/${app.id}/status`, {
      status,
    });

    setApplicants((current) =>
      current.map((item) =>
        item.id === app.id
          ? { ...item, status }
          : item
      )
    );

    await openApplicants(active);
  } catch (e) {
    setErr(
      e.response?.data?.detail ||
        "Could not update application status"
    );
  }

  };

  const viewResume = async (applicationId) => {
    try {
      const response = await api.get(
        `/applications/${applicationId}/resume`,
        {
          responseType: "blob",
        }
      );

      const url = URL.createObjectURL(response.data);
      window.open(url, "_blank");
    } catch (e) {
      setErr(
        e.response?.data?.detail ||
          "Could not open resume"
      );
    }
  };

  return (
    <div className="page-wrap">

      <div className="page-heading">
        <div>
          <div className="kicker">Recruiter studio</div>

          <h1 className="page-title">
            Hire with signal.
          </h1>

          <p className="muted">
            Publish roles, inspect AI-ranked applicants,
            and move the strongest candidates forward.
          </p>
        </div>

        <div className="metric-chip">
          <b>{jobs.length}</b>
          <span>open roles</span>
        </div>
      </div>

      <div className="dashboard-grid">

        <section className="glass-card dashboard-panel">

          <div className="panel-head">
            <div>
              <div className="kicker">
                01 · New opportunity
              </div>

              <h2>Publish a role</h2>
            </div>
          </div>

          <form
            onSubmit={create}
            className="form-grid"
          >

            <input
              className="input-dark"
              placeholder="Job title"
              value={form.title}
              onChange={(e) =>
                setForm({
                  ...form,
                  title: e.target.value,
                })
              }
              required
            />

            <input
              className="input-dark"
              placeholder="Company"
              value={form.company}
              onChange={(e) =>
                setForm({
                  ...form,
                  company: e.target.value,
                })
              }
              required
            />

            <input
              className="input-dark"
              placeholder="Location"
              value={form.location}
              onChange={(e) =>
                setForm({
                  ...form,
                  location: e.target.value,
                })
              }
              required
            />

            <input
              className="input-dark"
              placeholder="Required skills · Python, React, SQL"
              value={form.required_skills}
              onChange={(e) =>
                setForm({
                  ...form,
                  required_skills: e.target.value,
                })
              }
            />

            <input
              className="input-dark"
              type="number"
              min="0"
              placeholder="Minimum experience"
              value={form.min_experience_years}
              onChange={(e) =>
                setForm({
                  ...form,
                  min_experience_years:
                    e.target.value,
                })
              }
            />

            <div className="two-inputs">

              <input
                className="input-dark"
                type="number"
                min="0"
                placeholder="Salary min"
                value={form.salary_min}
                onChange={(e) =>
                  setForm({
                    ...form,
                    salary_min: e.target.value,
                  })
                }
              />

              <input
                className="input-dark"
                type="number"
                min="0"
                placeholder="Salary max"
                value={form.salary_max}
                onChange={(e) =>
                  setForm({
                    ...form,
                    salary_max: e.target.value,
                  })
                }
              />

            </div>

            <textarea
              className="input-dark textarea-wide"
              placeholder="Describe the role, responsibilities and what success looks like…"
              value={form.description}
              onChange={(e) =>
                setForm({
                  ...form,
                  description: e.target.value,
                })
              }
              required
              minLength={20}
            />

            <div className="form-footer">

              <button
                className="primary-btn"
                disabled={busy}
              >
                {busy
                  ? "Publishing…"
                  : "Publish role ↗"}
              </button>

              {err && (
                <span className="error-note">
                  {String(err)}
                </span>
              )}

            </div>

          </form>

        </section>

        <section className="glass-card dashboard-panel highlight-panel">

          <div className="kicker">
            02 · Hiring intelligence
          </div>

          <h2>AI-ranked applicants</h2>

          <p className="muted">
            Open a role below to compare candidates by
            match score, skills and experience fit.
          </p>

          <div className="mini-stat-grid">

            <div>
              <b>
                {jobs.filter((j) => j.is_open).length}
              </b>
              <span>open</span>
            </div>

            <div>
              <b>
                {jobs.filter((j) => !j.is_open).length}
              </b>
              <span>closed</span>
            </div>

            <div>
              <b>AI</b>
              <span>ranking</span>
            </div>

          </div>

          <div className="hint-box">
            Tip: publish detailed required skills and
            descriptions for stronger matching.
          </div>

        </section>

      </div>

      <section className="glass-card dashboard-panel">

        <div className="panel-head">

          <div>
            <div className="kicker">
              03 · Your roles
            </div>

            <h2>Published jobs</h2>
          </div>

        </div>

        <div className="role-list">

          {!jobs.length ? (
            <div className="empty-inline">
              No roles published yet.
            </div>
          ) : (
            jobs.map((j) => (

              <div
                className="role-row"
                key={j.id}
              >

                <div>
                  <b>{j.title}</b>

                  <div className="muted small">
                    {j.company} · {j.location}
                  </div>
                </div>

                <div className="role-actions">

                  {j.is_open ? (
                    <button
                      className="tag"
                      onClick={() =>
                        window.open(
                          `/jobs/${j.id}`,
                          "_blank"
                        )
                      }
                      style={{ cursor: "pointer" }}
                    >
                      OPEN ↗
                    </button>
                  ) : (
                    <span className="tag">
                      CLOSED
                    </span>
                  )}

                  <button
                    className="secondary-btn"
                    onClick={() =>
                      openApplicants(j)
                    }
                  >
                    View applicants →
                  </button>

                  {j.is_open && (
                    <button
                      className="btn-ghost"
                      onClick={async () => {
                        await api.delete(
                          `/jobs/${j.id}`
                        );

                        await load();

                        if (active?.id === j.id) {
                          setActive(null);
                        }
                      }}
                    >
                      Close
                    </button>
                  )}

                </div>

              </div>

            ))
          )}

        </div>

      </section>

      {active && (

        <section className="glass-card dashboard-panel">

          <div className="panel-head">

            <div>
              <div className="kicker">
                04 · Candidate ranking
              </div>

              <h2>{active.title}</h2>

              <p className="muted">
                Applicants ranked by AI match.
              </p>
            </div>

            <button
              className="btn-ghost"
              onClick={() => setActive(null)}
            >
              Close panel
            </button>

          </div>

          {!applicants.length ? (

            <div className="empty-inline">
              No applicants yet.
            </div>

          ) : (

            <div className="application-list">

              {applicants.map((a) => (

                <div
                  className="application-row"
                  key={a.id}
                >

                  <div>
                    <b>
                      Candidate #{a.candidate_id}
                    </b>

                    <div className="muted small">
                      Cosine{" "}
                      {(
                        a.match_breakdown
                          ?.components
                          ?.cosine_normalized ?? 0
                      ).toFixed(2)}

                      {" · coverage "}

                      {a.match_breakdown
                        ?.components
                        ?.skill_coverage ?? 0}

                      {" · experience "}

                      {a.match_breakdown
                        ?.components
                        ?.experience_fit ?? 0}
                    </div>
                  </div>

                  <span className="tag">
                    {a.status}
                  </span>

                  <ScoreRing
                    value={a.match_score}
                  />

                  {a.resume_id && (
                    <button
                      className="secondary-btn"
                      onClick={() =>
                        viewResume(a.id)
                      }
                    >
                      View Resume ↗
                    </button>
                  )}

                  {a.status === "shortlisted" ? (
  <button
    className="secondary-btn"
    onClick={() => updateStatus(a, "applied")}
  >
    Cancel Shortlist
  </button>
) : (
  <button
    className="secondary-btn"
    onClick={() => updateStatus(a, "shortlisted")}
  >
    Shortlist
  </button>
)}

{a.status === "rejected" ? (
  <button
    className="btn-ghost"
    onClick={() => updateStatus(a, "applied")}
  >
    Cancel Rejection
  </button>
) : (
  <button
    className="btn-ghost"
    onClick={() => updateStatus(a, "rejected")}
  >
    Reject
  </button>
)}

                </div>

              ))}

            </div>

          )}

        </section>

      )}

    </div>
  );
}
