import React from "react";
import DOMPurify from "dompurify";

export function AnnouncementView({ htmlContent }: { htmlContent: string }) {
  const clean = DOMPurify.sanitize(htmlContent);
  return <div dangerouslySetInnerHTML={{ __html: clean }} />;
}
