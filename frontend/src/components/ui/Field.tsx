import type { InputHTMLAttributes, SelectHTMLAttributes, TextareaHTMLAttributes } from "react";
import { cn } from "../../lib/utils";

const fieldBase =
  "w-full rounded-md bg-slate-900 border border-slate-600 px-3 py-2.5 text-sm text-paper placeholder:text-fog/50 focus:border-cyan outline-none disabled:opacity-50";

export function Label({ children }: { children: React.ReactNode }) {
  return (
    <label className="block text-xs font-mono uppercase tracking-wide text-fog mb-1.5">
      {children}
    </label>
  );
}

export function Input({ className, ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return <input className={cn(fieldBase, className)} {...props} />;
}

export function Select({ className, ...props }: SelectHTMLAttributes<HTMLSelectElement>) {
  return <select className={cn(fieldBase, className)} {...props} />;
}

export function TextArea({ className, ...props }: TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return <textarea className={cn(fieldBase, "resize-none", className)} {...props} />;
}
