export default function ScoreRing({ value = 0, size = 48 }) {
  const v = Math.max(0, Math.min(1, value));
  const r = size / 2 - 5;
  const c = 2 * Math.PI * r;
  const off = c * (1 - v);
  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg width={size} height={size}>
        <circle cx={size/2} cy={size/2} r={r} stroke="#e2e8f0" strokeWidth="4" fill="none" />
        <circle cx={size/2} cy={size/2} r={r} stroke="#2259ff" strokeWidth="4" fill="none"
                strokeDasharray={c} strokeDashoffset={off} strokeLinecap="round"
                transform={`rotate(-90 ${size/2} ${size/2})`} />
      </svg>
      <span className="absolute inset-0 grid place-items-center text-xs font-semibold text-brand-700">
        {Math.round(v * 100)}%
      </span>
    </div>
  );
}
