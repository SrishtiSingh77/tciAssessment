import { Card } from "./ui/card";

export function StatCard({ label, value, icon: Icon }) {
  return (
    <Card className="flex items-center gap-4">
      {Icon && (
        <div className="grid h-12 w-12 place-items-center rounded-lg bg-blue-50 text-blue-600">
          <Icon className="h-5 w-5" />
        </div>
      )}
      <div>
        <p className="text-3xl font-bold text-slate-950">{value}</p>
        <p className="mt-1 text-sm font-medium text-slate-500">{label}</p>
      </div>
    </Card>
  );
}
