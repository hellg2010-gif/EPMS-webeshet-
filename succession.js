/**
 * Succession Readiness Engine – pure JS port
 */
export function calculateReadiness(candidate) {
  const perf = Number(candidate.performance_score ?? 50);
  const pot = Number(candidate.potential_score ?? 50);
  const comp = Number(candidate.competency_readiness ?? 50);
  const exp = Math.min(100, Number(candidate.experience_years ?? 0) * 12);
  const score = perf * 0.3 + pot * 0.25 + comp * 0.3 + exp * 0.15;
  return Math.round(Math.min(100, Math.max(0, score)) * 10) / 10;
}

export function assessCandidate(data) {
  const readiness = calculateReadiness(data);
  const actions = [];
  if ((data.performance_score ?? 50) < 70) actions.push("Strengthen current role performance – focus on key KPIs.");
  if ((data.potential_score ?? 50) < 70) actions.push("Expose to stretch assignments and cross-functional projects.");
  if ((data.competency_readiness ?? 50) < 70) actions.push("Targeted competency development plan.");
  if ((data.experience_years ?? 0) < 4) actions.push("Structured mentoring + job rotation.");
  if (!actions.length) actions.push("Maintain high performance and prepare for acting / deputy opportunities.");

  let risk = "low";
  if (readiness >= 85) risk = "high";
  else if (readiness >= 70) risk = "medium";

  return {
    ...data,
    readiness_score: readiness,
    development_actions: actions,
    risk_if_lost: risk
  };
}

export function buildCriticalRole(title, department, candidates, minReadiness = 70) {
  const assessed = candidates.map(assessCandidate);
  const readyCount = assessed.filter(c => c.readiness_score >= minReadiness).length;
  return {
    title,
    department,
    min_readiness_score: minReadiness,
    candidates: assessed,
    single_point_of_failure: readyCount <= 1
  };
}

export function riskHeatmap(roles) {
  const critical = [], high = [], medium = [], low = [];
  for (const r of roles) {
    const ready = r.candidates.filter(c => c.readiness_score >= r.min_readiness_score).length;
    if (r.single_point_of_failure || ready === 0) critical.push(r.title);
    else if (ready === 1) high.push(r.title);
    else if (ready === 2) medium.push(r.title);
    else low.push(r.title);
  }
  return {
    critical_spof: critical,
    high_risk: high,
    medium_risk: medium,
    healthy: low,
    summary: `${critical.length} critical single-points-of-failure, ${high.length} high-risk roles.`
  };
}
