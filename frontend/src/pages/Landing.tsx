import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { PipelineSchematic } from "../components/twin/PipelineSchematic";

export function Landing() {
  return (
    <div className="min-h-screen bg-slate-900 bg-grid-fade bg-[size:32px_32px] text-paper">
      <header className="flex items-center justify-between px-8 h-16 border-b border-slate-600">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-cyan animate-nodepulse" />
          <span className="font-display font-semibold tracking-tight">
            TwinOps<span className="text-cyan"> AI</span>
          </span>
        </div>
        <Link
          to="/login"
          className="text-sm text-fog hover:text-paper transition-colors"
        >
          Sign in
        </Link>
      </header>

      <main className="max-w-5xl mx-auto px-8 pt-24 pb-32 text-center">
        <p className="font-mono text-xs uppercase tracking-[0.2em] text-cyan mb-5">
          Autonomous decision intelligence
        </p>
        <h1 className="font-display text-4xl md:text-6xl font-semibold leading-[1.1] tracking-tight mb-6">
          Run the business twice.
          <br />
          <span className="text-fog">Once for real, once to be sure.</span>
        </h1>
        <p className="text-fog text-lg max-w-2xl mx-auto mb-12">
          TwinOps AI mirrors your operational data into a living digital twin,
          then walks every decision through seven specialist agents before it
          ever reaches your business.
        </p>

        <div className="rounded-xl border border-slate-600 bg-slate-800/60 shadow-panel px-6 py-10 mb-12">
          <PipelineSchematic />
        </div>

        <Link
          to="/login"
          className="inline-flex items-center gap-2 rounded-md bg-cyan text-slate-950 px-6 py-3 font-medium hover:bg-cyan/90 transition-colors"
        >
          Enter the console <ArrowRight size={16} />
        </Link>
      </main>

      <footer className="border-t border-slate-600 py-6 text-center text-xs text-fog font-mono">
        Departments · Suppliers · Inventory · Orders · Budgets · KPIs — reasoned over live, not invented.
      </footer>
    </div>
  );
}
