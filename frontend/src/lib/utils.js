import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

export function recommendationClass(value) {
  if (value === "Hire") return "bg-black text-white border-black";
  if (value === "Review") return "bg-white text-black border-zinc-300";
  return "bg-zinc-100 text-zinc-700 border-zinc-300";
}

export function categoryRows(scoreBreakdown = {}) {
  return [
    ["Skills", scoreBreakdown.skills_match?.score || 0],
    ["Experience", scoreBreakdown.experience_relevance?.score || 0],
    ["Education", scoreBreakdown.education_certifications?.score || 0],
    ["Projects", scoreBreakdown.projects_portfolio?.score || 0],
    ["Communication", scoreBreakdown.communication_quality?.score || 0],
  ];
}
