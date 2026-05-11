import { cn } from "../../lib/utils";

export function Textarea({ className, ...props }) {
  return <textarea className={cn("focus-ring min-h-24 w-full rounded-md border border-slate-200 bg-white px-3 py-2 text-sm", className)} {...props} />;
}

