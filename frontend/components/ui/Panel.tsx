import clsx from "clsx";
import type { ReactNode } from "react";

export function Panel({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <div className={clsx("rounded-lg border border-border-soft bg-panel/80 backdrop-blur-sm", className)}>
      {children}
    </div>
  );
}

export function PanelHeader({ title, right }: { title: string; right?: ReactNode }) {
  return (
    <div className="flex items-center justify-between border-b border-border-soft px-4 py-3">
      <h3 className="font-display text-[13px] font-semibold uppercase tracking-wide text-text-dim">{title}</h3>
      {right}
    </div>
  );
}
