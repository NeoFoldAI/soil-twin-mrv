import { ShieldCheck } from "lucide-react";

export function Notice({ text }: { text: string }) {
  return (
    <section className="notice">
      <ShieldCheck size={18} />
      <p>{text}</p>
    </section>
  );
}
