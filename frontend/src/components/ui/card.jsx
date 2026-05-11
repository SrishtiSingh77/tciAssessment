import { cn } from "../../lib/utils";

export function Card({ className, ...props }) {
  return <section className={cn("rounded-lg border border-zinc-200 bg-white p-5 shadow-[0_10px_30px_rgba(0,0,0,0.04)]", className)} {...props} />;
}

export function CardTitle({ className, ...props }) {
  return <h2 className={cn("text-base font-bold text-black", className)} {...props} />;
}
