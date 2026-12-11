import React, { useState } from "react";
import { AnnouncementView } from "../components/AnnouncementView";
import { evaluateGradeRule } from "../utils/gradeCalculator";

export function StudentPortal() {
  const [rawNotice] = useState("");
  const params = new URLSearchParams(window.location.search);
  const candidate = params.get("next") || "/home";
  const redirectUrl = candidate.startsWith("/") && !candidate.startsWith("//") ? candidate : "/home";
  const finalScore = evaluateGradeRule(1.1, 8);
  return (
    <div>
      <a href={redirectUrl}>Continuar</a>
      <span>{finalScore}</span>
      <AnnouncementView htmlContent={rawNotice} />
    </div>
  );
}
