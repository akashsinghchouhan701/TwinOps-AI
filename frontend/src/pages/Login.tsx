import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { getApiErrorMessage } from "../lib/api";
import { Button } from "../components/ui/Button";

export function Login() {
  const { login, user, loading } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (!loading && user) return <Navigate to="/dashboard" replace />;

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      setError(getApiErrorMessage(err, "Invalid email or password."));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-900 bg-grid-fade bg-[size:32px_32px] px-4">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm rounded-xl border border-slate-600 bg-slate-800 shadow-panel p-8"
      >
        <div className="flex items-center gap-2 mb-1">
          <span className="h-2 w-2 rounded-full bg-cyan" />
          <span className="font-display font-semibold text-paper">
            TwinOps<span className="text-cyan"> AI</span>
          </span>
        </div>
        <p className="text-fog text-sm mb-8">Sign in to the operations console.</p>

        <label className="block text-xs font-mono uppercase tracking-wide text-fog mb-1.5">
          Email
        </label>
        <input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full mb-4 rounded-md bg-slate-900 border border-slate-600 px-3 py-2.5 text-sm text-paper placeholder:text-fog/50 focus:border-cyan outline-none"
          placeholder="you@company.com"
        />

        <label className="block text-xs font-mono uppercase tracking-wide text-fog mb-1.5">
          Password
        </label>
        <input
          type="password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full mb-6 rounded-md bg-slate-900 border border-slate-600 px-3 py-2.5 text-sm text-paper focus:border-cyan outline-none"
          placeholder="••••••••"
        />

        {error && (
          <p className="mb-4 text-sm text-coral bg-coral/10 border border-coral/30 rounded-md px-3 py-2">
            {error}
          </p>
        )}

        <Button type="submit" className="w-full" disabled={submitting}>
          {submitting ? "Signing in…" : "Sign in"}
        </Button>
      </form>
    </div>
  );
}
