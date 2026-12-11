export function evaluateGradeRule(multiplier: number, score: number): number {
  if (!Number.isFinite(multiplier) || !Number.isFinite(score)) {
    throw new Error("Invalid numeric input");
  }
  return score * multiplier;
}
