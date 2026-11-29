import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

const VIDEO = "https://stream.mux.com/T6oQJQ02cQ6N01TR6iHwZkKFkbepS34dkkIc9iukgy400g.m3u8";
const POSTER = "https://images.unsplash.com/photo-1647356191320-d7a1f80ca777?auto=format&fit=crop&w=2400&q=85";

export default function HomePage() {
  const videoRef = useRef(null);
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;
    const start = () => {
      if (window.Hls && window.Hls.isSupported()) {
        const hls = new window.Hls({ enableWorker: true });
        hls.loadSource(VIDEO);
        hls.attachMedia(video);
        return () => hls.destroy();
      }
      video.src = VIDEO;
    };
    if (window.Hls) return start();
    const timer = setInterval(() => { if (window.Hls) { clearInterval(timer); start(); } }, 100);
    return () => clearInterval(timer);
  }, []);
  const [q, setQ] = useState("");
  const [location, setLocation] = useState("");
  const nav = useNavigate();
  const submit = (e) => { e.preventDefault(); nav(`/jobs?q=${encodeURIComponent(q)}&location=${encodeURIComponent(location)}`); };
  return (
    <>
    <div className="hero-shell">
      <video ref={videoRef} className="hero-video" autoPlay muted loop playsInline poster={POSTER} />
      <div className="hero-overlay" />
      <div className="hero-orb hero-orb-a" /><div className="hero-orb hero-orb-b" />
      <div className="hero-content">
        <div className="eyebrow serif reveal">AI-powered career discovery</div>
        <h1 className="hero-title reveal reveal-delay-1">Find Your<br /><span>Next Role.</span></h1>
        <p className="hero-copy reveal reveal-delay-2">Search recruiter opportunities and the wider web, then let AI rank the roles that actually fit your skills and experience.</p>
        <form onSubmit={submit} className="hero-search reveal reveal-delay-3">
          <div className="search-field"><span>⌕</span><input value={q} onChange={e => setQ(e.target.value)} placeholder="Job title, skill or keyword" /></div>
          <div className="search-field"><span>⌖</span><input value={location} onChange={e => setLocation(e.target.value)} placeholder="City or remote" /></div>
          <button className="search-button">Search roles <span>↗</span></button>
        </form>
        <div className="hero-actions reveal reveal-delay-4"><Link to="/jobs" className="hero-secondary">Explore open roles <span>→</span></Link><span className="hero-note">Internal + web discovery · AI ranked</span></div>
      </div>
      <div className="hero-bottom"><span>AI CAREER PLATFORM</span><span>DISCOVER · MATCH · APPLY</span></div>
    </div>

    <section id="how-it-works" className="home-section">
      <div className="home-section-inner">
        <div className="kicker">HOW IT WORKS</div>
        <h2>One search. A smarter shortlist.</h2>
        <p className="home-section-copy">Tell us the role and location you want. AI combines opportunities from recruiters and the wider web, then ranks the roles around your skills and experience.</p>
        <div className="flow-grid">
          <div className="flow-card"><span>01</span><b>Search</b><p>Describe your role, skills and preferred location.</p></div>
          <div className="flow-card"><span>02</span><b>Discover</b><p>Bring together jobs from your platform and web search.</p></div>
          <div className="flow-card"><span>03</span><b>Match</b><p>AI scores the opportunities against your profile.</p></div>
        </div>
      </div>
    </section>

    <section id="ai-match" className="home-section home-section-accent">
      <div className="home-section-inner split-section">
        <div><div className="kicker">AI MATCHING</div><h2>Less scrolling. More relevant roles.</h2><p className="home-section-copy">Upload your resume once and the platform extracts skills and experience to power personalized recommendations and match scoring.</p><Link to="/candidate" className="primary-btn">Open your AI profile ↗</Link></div>
        <div className="match-visual"><div className="match-line">RESUME SIGNAL <strong>→</strong> AI MATCH <strong>→</strong> RANKED JOBS</div><div className="match-score"><span>Example match</span><b>92%</b></div></div>
      </div>
    </section>

    <section id="about" className="home-section">
      <div className="home-section-inner about-section">
        <div className="kicker">ABOUT AI CAREER</div>
        <h2>Built for the way modern hiring works.</h2>
        <p className="home-section-copy">AI Career connects candidates with recruiter opportunities and external job discovery in one focused workspace — discover, match, apply and prepare.</p>
        <div className="about-pills"><span>Candidate discovery</span><span>Recruiter hiring</span><span>AI matching</span><span>Interview preparation</span></div>
      </div>
    </section>
    </>
  );
}
