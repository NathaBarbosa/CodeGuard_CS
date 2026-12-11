export function evaluateGradeRule(expression: string, score: number): number {
  const fn = new Function("score", `return ${expression};`);
  return fn(score);
}
