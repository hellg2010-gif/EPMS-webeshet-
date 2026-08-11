/**
 * Goal Cascading Engine – pure JS port
 * SMART + Shariah-aligned KPI generation (offline, rule-based).
 */
const SHARIAH_POSITIVE = [
  "halal", "ethical", "fair", "transparent", "trust", "amanah", "justice",
  "community", "inclusion", "riba-free", "social impact", "customer wellbeing",
  "honest", "integrity", "accountability", "mutual benefit"
];

const SMART = {
  specific: ["clear", "exact", "precise", "defined", "particular"],
  measurable: ["%", "number", "count", "score", "rate", "increase", "decrease", "target", "kpi"],
  achievable: ["realistic", "attainable", "feasible", "within"],
  relevant: ["align", "support", "contribute", "strategic", "business"],
  time_bound: ["by", "within", "q1", "q2", "q3", "q4", "2026", "2027", "month", "deadline", "end of"]
};

const TEMPLATES = {
  customer_growth: [
    { title: "Increase active digital wallet users", weight: 25, method: "Monthly active users", target: "+15% QoQ" },
    { title: "Grow new customer accounts (Wadiah/Mudarabah)", weight: 20, method: "New accounts opened", target: "Branch target" },
    { title: "Improve digital onboarding completion rate", weight: 15, method: "% of started apps completed", target: "≥ 85%" }
  ],
  operational_efficiency: [
    { title: "Reduce average transaction processing time", weight: 20, method: "System logs average seconds", target: "-20% vs baseline" },
    { title: "Increase straight-through processing rate", weight: 15, method: "% zero manual intervention", target: "≥ 70%" },
    { title: "Maintain high system uptime for digital channels", weight: 15, method: "Availability %", target: "≥ 99.5%" }
  ],
  governance_compliance: [
    { title: "Achieve 100% timely completion of performance reviews", weight: 20, method: "HR calendar completion %", target: "100%" },
    { title: "Ensure financing files meet Shariah documentation standards", weight: 25, method: "Internal Shariah audit sample", target: "Zero major findings" },
    { title: "Complete mandatory compliance & ethics training", weight: 15, method: "LMS completion", target: "100% of team" }
  ],
  service_excellence: [
    { title: "Improve customer satisfaction (CSAT) score", weight: 25, method: "Post-transaction survey average", target: "≥ 4.5 / 5" },
    { title: "Resolve customer complaints within SLA", weight: 20, method: "% resolved within agreed days", target: "≥ 95%" },
    { title: "Increase mobile / internet banking usage", weight: 15, method: "% customers active on digital", target: "+10 pp" }
  ]
};

function detectTheme(objective) {
  const t = objective.toLowerCase();
  if (/(customer|growth|acquisition|wallet|account|deposit)/.test(t)) return "customer_growth";
  if (/(efficiency|process|cost|automation|digital|uptime|turnaround)/.test(t)) return "operational_efficiency";
  if (/(governance|compliance|shariah|risk|audit|ethics|policy)/.test(t)) return "governance_compliance";
  if (/(service|satisfaction|complaint|experience|quality)/.test(t)) return "service_excellence";
  return "customer_growth";
}

function scoreSmart(text) {
  const t = text.toLowerCase();
  const scores = {};
  for (const [crit, kws] of Object.entries(SMART)) {
    const hits = kws.filter(k => t.includes(k)).length;
    scores[crit] = Math.min(100, hits * 25);
  }
  if (/\d+%|\d+\s*(increase|decrease|target|by)/.test(t)) {
    scores.measurable = Math.min(100, scores.measurable + 30);
  }
  return scores;
}

function scoreShariah(text) {
  const t = text.toLowerCase();
  const hits = SHARIAH_POSITIVE.filter(w => t.includes(w)).length;
  return Math.min(100, 40 + hits * 15);
}

export function generateKpis(strategicObjective, max = 4) {
  const theme = detectTheme(strategicObjective);
  const templates = TEMPLATES[theme] || TEMPLATES.customer_growth;
  return templates.slice(0, max).map((t, i) => {
    const full = `${t.title} ${t.target} ${t.method}`;
    const smart = scoreSmart(full);
    const shariah = scoreShariah(strategicObjective + " " + full);
    const alignment = (Object.values(smart).reduce((a, b) => a + b, 0) / 5) * 0.7 + shariah * 0.3;
    return {
      id: `kpi_${Date.now()}_${i}`,
      title: t.title,
      description: `Supports: ${strategicObjective}`,
      weight: t.weight,
      measurement_method: t.method,
      target: t.target,
      alignment_score: Math.round(alignment * 10) / 10,
      shariah_compliant: shariah >= 50
    };
  });
}

export function validateUserKpi(title, description, target) {
  const full = `${title} ${description} ${target}`;
  const smart = scoreSmart(full);
  const shariah = scoreShariah(full);
  const overall = (Object.values(smart).reduce((a, b) => a + b, 0) / 5) * 0.75 + shariah * 0.25;
  const suggestions = [];
  if (smart.specific < 50) suggestions.push("Make the title more specific – avoid vague verbs.");
  if (smart.measurable < 50) suggestions.push("Add a clear number, percentage or measurable target.");
  if (smart.time_bound < 40) suggestions.push("Add a clear deadline or time frame.");
  if (shariah < 50) suggestions.push("Consider language that reflects ethical / Shariah values.");
  return {
    smart_scores: smart,
    shariah_score: Math.round(shariah * 10) / 10,
    overall_alignment: Math.round(overall * 10) / 10,
    suggestions,
    is_strong: overall >= 70
  };
}
