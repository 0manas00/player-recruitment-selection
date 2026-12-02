import clsx from "clsx";

interface Props {
  title: string;
  value: string | number;
  subtitle?: string;
  accent?: "blue" | "green" | "yellow" | "red";
}

const accentMap = {
  blue:   "border-carbon-blue",
  green:  "border-carbon-green",
  yellow: "border-carbon-yellow",
  red:    "border-carbon-red",
};

export default function KPICard({ title, value, subtitle, accent = "blue" }: Props) {
  return (
    <div className={clsx("card border-l-4", accentMap[accent])}>
      <p className="text-xs text-carbon-muted uppercase tracking-widest mb-1">{title}</p>
      <p className="text-2xl font-semibold text-carbon-text truncate">{value}</p>
      {subtitle && <p className="text-xs text-carbon-muted mt-1">{subtitle}</p>}
    </div>
  );
}
