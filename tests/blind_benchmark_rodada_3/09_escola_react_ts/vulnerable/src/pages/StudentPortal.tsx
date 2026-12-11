import React, { useState } from "react";
import { AnnouncementView } from "../components/AnnouncementView";
import { evaluateGradeRule } from "../utils/gradeCalculator";

export function StudentPortal() {
  const [rawNotice, setRawNotice] = useState("");
  const params = new URLSearchParams(window.location.search);
  const redirectUrl = params.get("next") || "/home";
  window.location.href = redirectUrl;
  const finalScore = evaluateGradeRule("score * 1.1", 8);
  return (
    <div>
      <span>{finalScore}</span>
      <AnnouncementView htmlContent={rawNotice} />
    </div>
  );
}
