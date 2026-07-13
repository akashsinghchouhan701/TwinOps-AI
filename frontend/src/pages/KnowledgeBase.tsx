import { useEffect, useState, type FormEvent } from "react";
import { BookOpen } from "lucide-react";
import { AppShell } from "../components/layout/AppShell";
import { Card, CardHeader, CardBody } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Badge } from "../components/ui/Badge";
import { Label, Input } from "../components/ui/Field";
import { api, getApiErrorMessage } from "../lib/api";
import type { KnowledgeDocument, Page } from "../types";

export function KnowledgeBase() {
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([]);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [loaded, setLoaded] = useState(false);

  const [title, setTitle] = useState("");
  const [docType, setDocType] = useState("policy");
  const [sourcePath, setSourcePath] = useState("");
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  async function load() {
    try {
      const { data } = await api.get<Page<KnowledgeDocument>>("/knowledge-documents", {
        params: { limit: 100 },
      });
      setDocuments(data.items);
    } catch (err) {
      setLoadError(getApiErrorMessage(err, "Couldn't load knowledge documents."));
    } finally {
      setLoaded(true);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    setCreateError(null);
    setCreating(true);
    try {
      await api.post("/knowledge-documents", {
        title,
        doc_type: docType,
        source_path: sourcePath,
      });
      setTitle("");
      setSourcePath("");
      await load();
    } catch (err) {
      setCreateError(getApiErrorMessage(err, "Couldn't register the document."));
    } finally {
      setCreating(false);
    }
  }

  return (
    <AppShell title="Knowledge Base">
      <p className="text-fog text-sm mb-6 max-w-3xl">
        Documents the Knowledge Agent can retrieve against via RAG. Registering a document here
        creates its metadata record; ingestion into ChromaDB (chunking + embedding) is a separate
        pipeline step — see <code className="font-mono text-xs text-cyan">rag_service.py</code>.
      </p>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <Card className="xl:col-span-1">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper">Register document</h2>
          </CardHeader>
          <CardBody>
            <form onSubmit={handleCreate}>
              <Label>Title</Label>
              <Input
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Supplier SLA policy"
                className="mb-4"
              />
              <Label>Document type</Label>
              <Input
                required
                value={docType}
                onChange={(e) => setDocType(e.target.value)}
                placeholder="policy, contract, report…"
                className="mb-4"
              />
              <Label>Source path</Label>
              <Input
                required
                value={sourcePath}
                onChange={(e) => setSourcePath(e.target.value)}
                placeholder="/docs/supplier-sla.pdf"
                className="mb-4 font-mono text-xs"
              />
              {createError && (
                <p className="mb-4 text-sm text-coral bg-coral/10 border border-coral/30 rounded-md px-3 py-2">
                  {createError}
                </p>
              )}
              <Button type="submit" disabled={creating} className="w-full">
                {creating ? "Registering…" : "Register document"}
              </Button>
            </form>
          </CardBody>
        </Card>

        <Card className="xl:col-span-2">
          <CardHeader>
            <h2 className="font-display font-semibold text-paper flex items-center gap-2">
              <BookOpen size={16} className="text-cyan" /> Documents
            </h2>
            <p className="text-xs text-fog mt-1">{documents.length} registered</p>
          </CardHeader>
          <CardBody className="space-y-2 max-h-[28rem] overflow-y-auto">
            {loadError && <p className="text-sm text-coral">{loadError}</p>}
            {loaded && !loadError && documents.length === 0 && (
              <p className="text-fog text-sm">No documents registered yet.</p>
            )}
            {documents.map((doc) => (
              <div
                key={doc.id}
                className="flex items-center justify-between rounded-md border border-slate-600 bg-slate-900/60 px-3 py-2.5"
              >
                <div className="min-w-0">
                  <p className="text-sm text-paper truncate">{doc.title}</p>
                  <p className="text-xs text-fog font-mono truncate">{doc.source_path}</p>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span className="text-xs text-fog font-mono">{doc.chunk_count} chunks</span>
                  <Badge tone={doc.ingested_at ? "green" : "neutral"}>
                    {doc.ingested_at ? "ingested" : "pending"}
                  </Badge>
                </div>
              </div>
            ))}
          </CardBody>
        </Card>
      </div>
    </AppShell>
  );
}
