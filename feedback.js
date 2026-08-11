/**
 * Feedback & Coaching Coach – pure JS port
 * Rule-based conversation quality scoring (offline).
 */
const POSITIVE_MARKERS = [
  "well done", "excellent", "strong", "appreciate", "thank you", "good job",
  "impressed", "proud", "effective", "successful", "achieved", "exceeded",
  "reliable", "professional", "positive impact"
];
const CONSTRUCTIVE_MARKERS = [
  "improve", "develop", "consider", "next time", "opportunity", "gap",
  "could", "suggest", "recommend", "focus on", "work on", "challenge",
  "area for growth", "let's explore"
];
const SPECIFICITY_MARKERS = [
  "for example", "specifically", "when you", "on the", "in the meeting",
  "last week", "the report", "the customer", "the transaction", "on date",
  "numbers", "%", "resulted in"
];
const VAGUE_MARKERS = ["always", "never", "everything", "nothing", "generally", "overall", "kind of", "sort of", "maybe", "somehow"];
const BALANCE_IDEAL = 0.4;

export function analyseFeedback(conversation) {
  const text = (conversation || "").toLowerCase().trim();
  if (text.length < 20) {
    return {
      quality_score: 15,
      balance_score: 0,
      specificity_score: 10,
      strengths: [],
      suggestions: ["The conversation is too short. Provide concrete observations and examples."],
      is_high_quality: false
    };
  }

  const count = (markers) => markers.reduce((n, m) => n + (text.includes(m) ? 1 : 0), 0);
  const pos = count(POSITIVE_MARKERS);
  const cons = count(CONSTRUCTIVE_MARKERS);
  const spec = count(SPECIFICITY_MARKERS);
  const vague = count(VAGUE_MARKERS);

  const total = Math.max(1, pos + cons);
  const balanceRatio = pos / total;
  const balance_score = Math.max(0, 100 - Math.abs(balanceRatio - BALANCE_IDEAL) * 150);

  const words = text.split(/\s+/).length;
  let specificity_score = Math.min(100, spec * 18 + (words > 80 ? 20 : 0) - vague * 12);
  specificity_score = Math.max(0, specificity_score);

  let quality = balance_score * 0.35 + specificity_score * 0.45 + Math.min(100, (pos + cons) * 8) * 0.2;
  quality = Math.round(Math.min(100, Math.max(0, quality)) * 10) / 10;

  const strengths = [];
  const suggestions = [];
  if (pos >= 2) strengths.push("You included positive recognition – this builds psychological safety.");
  if (cons >= 2) strengths.push("You provided developmental / constructive points.");
  if (spec >= 2) strengths.push("Feedback contains concrete examples – good specificity.");
  if (balance_score >= 70) strengths.push("Healthy balance between recognition and development.");

  if (pos === 0) suggestions.push("Start with at least one genuine positive observation.");
  if (cons === 0) suggestions.push("Add clear, actionable development suggestions.");
  if (specificity_score < 50) suggestions.push("Replace vague statements with specific examples (dates, behaviours, numbers).");
  if (vague >= 2) suggestions.push("Avoid absolute words like 'always' / 'never'.");
  if (!/(next|action|agree|follow up|plan)/.test(text)) {
    suggestions.push("Close with a clear agreed next action or follow-up date.");
  }

  return {
    quality_score: quality,
    balance_score: Math.round(balance_score * 10) / 10,
    specificity_score: Math.round(specificity_score * 10) / 10,
    positive_markers: pos,
    constructive_markers: cons,
    strengths,
    suggestions,
    is_high_quality: quality >= 70
  };
}
