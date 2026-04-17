export const AGENT_COLORS: Record<string, string> = {
  Atlas: "#60A5FA",
  Nova: "#F472B6",
  Rex: "#F97316",
  Sage: "#A78BFA",
};

export const AGENTS = ["Atlas", "Nova", "Rex", "Sage"];

export function getAgentColor(name: string): string {
  return AGENT_COLORS[name] ?? "#9CA3AF";
}
