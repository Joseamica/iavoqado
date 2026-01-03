"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState, useRef } from "react";

interface Project {
  id: string;
  name: string;
  status: string;
  vertical?: string;
  created_at: number;
}

interface DataSource {
  id: string;
  original_filename: string;
  file_type: string;
  status: string;
  tables_extracted?: string;
  action_taken?: string;
  target_table?: string;
  needs_confirmation?: number;
  created_at: number;
}

interface UploadOption {
  action: string;
  table: string;
  confidence: number;
  description: string;
}

interface PendingConfirmation {
  dataSourceId: string;
  filename: string;
  options: UploadOption[];
}

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  // Enhanced fields for assistant messages
  generated_sql?: string;
  result_data?: Record<string, unknown>[];
  question_type?: string;
  model_used?: string;
  feedback?: "positive" | "negative" | null;
}

export default function ProjectPage() {
  const params = useParams();
  const projectId = params.id as string;

  const [project, setProject] = useState<Project | null>(null);
  const [dataSources, setDataSources] = useState<DataSource[]>([]);
  const [loading, setLoading] = useState(true);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [showSql, setShowSql] = useState<Record<string, boolean>>({});
  const [pendingConfirmations, setPendingConfirmations] = useState<PendingConfirmation[]>([]);
  const [uploadingFiles, setUploadingFiles] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchProjectData();
    const interval = setInterval(fetchProjectData, 5000);
    return () => clearInterval(interval);
  }, [projectId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const fetchProjectData = async () => {
    try {
      const [projectRes, sourcesRes] = await Promise.all([
        fetch(`http://localhost:3001/api/projects/${projectId}`),
        fetch(`http://localhost:3001/api/projects/${projectId}/data-sources`),
      ]);

      if (projectRes.ok) {
        const data = await projectRes.json();
        setProject(data.project);
      }

      if (sourcesRes.ok) {
        const data = await sourcesRes.json();
        setDataSources(data.dataSources || []);
      }
    } catch (err) {
      console.error("Error fetching project:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || sending) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setSending(true);

    try {
      const res = await fetch(
        `http://localhost:3001/api/projects/${projectId}/query`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: userMessage.content }),
        }
      );

      const data = await res.json();

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: data.answer || "No pude procesar tu pregunta.",
        generated_sql: data.generated_sql,
        result_data: data.result_data,
        question_type: data.question_type,
        model_used: data.model_used,
        feedback: null,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: "Error de conexion. Verifica que el servidor este corriendo.",
        feedback: null,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } finally {
      setSending(false);
    }
  };

  const handleFeedback = (messageId: string, feedback: "positive" | "negative") => {
    setMessages((prev) =>
      prev.map((msg) =>
        msg.id === messageId ? { ...msg, feedback } : msg
      )
    );
    // TODO: Send feedback to backend
    console.log(`Feedback for message ${messageId}: ${feedback}`);
  };

  const toggleSql = (messageId: string) => {
    setShowSql((prev) => ({ ...prev, [messageId]: !prev[messageId] }));
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    setUploadingFiles(true);

    try {
      const formData = new FormData();
      Array.from(files).forEach((file) => {
        formData.append("files", file);
      });

      const res = await fetch(
        `http://localhost:3001/api/projects/${projectId}/upload`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await res.json();

      if (data.mode === "incremental" && data.files) {
        // Check for files that need confirmation
        const needsConfirmation = data.files.filter(
          (f: { status: string; options?: UploadOption[] }) =>
            f.status === "needs_confirmation" && f.options
        );

        if (needsConfirmation.length > 0) {
          setPendingConfirmations(
            needsConfirmation.map(
              (f: { dataSourceId: string; filename: string; options: UploadOption[] }) => ({
                dataSourceId: f.dataSourceId,
                filename: f.filename,
                options: f.options,
              })
            )
          );
        }
      }

      // Refresh data sources
      fetchProjectData();
    } catch (err) {
      console.error("Error uploading files:", err);
    } finally {
      setUploadingFiles(false);
      // Reset file input
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  };

  const handleDeleteFile = async (dataSourceId: string) => {
    if (!confirm("¿Eliminar este archivo?")) return;

    try {
      const res = await fetch(
        `http://localhost:3001/api/projects/${projectId}/data-sources/${dataSourceId}`,
        { method: "DELETE" }
      );
      if (res.ok) {
        fetchProjectData();
      }
    } catch (err) {
      console.error("Error deleting file:", err);
    }
  };

  const handleDeleteProject = async () => {
    if (!confirm("¿Eliminar este proyecto y todos sus archivos?")) return;

    try {
      const res = await fetch(
        `http://localhost:3001/api/projects/${projectId}`,
        { method: "DELETE" }
      );
      if (res.ok) {
        window.location.href = "/";
      }
    } catch (err) {
      console.error("Error deleting project:", err);
    }
  };

  const handleConfirmAction = async (
    dataSourceId: string,
    action: string,
    targetTable?: string
  ) => {
    try {
      const res = await fetch(
        `http://localhost:3001/api/projects/${projectId}/upload/${dataSourceId}/confirm`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ action, targetTable }),
        }
      );

      if (res.ok) {
        // Remove from pending confirmations
        setPendingConfirmations((prev) =>
          prev.filter((p) => p.dataSourceId !== dataSourceId)
        );
        // Refresh data sources
        fetchProjectData();
      }
    } catch (err) {
      console.error("Error confirming action:", err);
    }
  };

  const getStatusBadge = (status: string) => {
    const styles: Record<string, string> = {
      ready: "bg-green-100 text-green-700",
      discovery_ready: "bg-blue-100 text-blue-700",
      processing: "bg-yellow-100 text-yellow-700",
      processed: "bg-green-100 text-green-700",
      pending: "bg-gray-100 text-gray-700",
      pending_confirmation: "bg-yellow-100 text-yellow-700",
      skipped: "bg-gray-100 text-gray-500",
      failed: "bg-red-100 text-red-700",
      error: "bg-red-100 text-red-700",
    };
    const labels: Record<string, string> = {
      ready: "Listo",
      discovery_ready: "Procesado",
      processing: "Procesando",
      processed: "Procesado",
      pending: "Pendiente",
      pending_confirmation: "Confirmar",
      skipped: "Duplicado",
      failed: "Error",
      error: "Error",
    };
    return (
      <span className={`text-xs px-2 py-1 rounded ${styles[status] || styles.pending}`}>
        {labels[status] || status}
      </span>
    );
  };

  const getQuestionTypeBadge = (type?: string) => {
    if (!type) return null;
    const labels: Record<string, { label: string; color: string }> = {
      lookup: { label: "Consulta", color: "bg-blue-50 text-blue-600" },
      aggregation: { label: "Agregacion", color: "bg-purple-50 text-purple-600" },
      comparison: { label: "Comparacion", color: "bg-orange-50 text-orange-600" },
      trend: { label: "Tendencia", color: "bg-green-50 text-green-600" },
      anomaly: { label: "Anomalia", color: "bg-red-50 text-red-600" },
    };
    const info = labels[type] || { label: type, color: "bg-gray-50 text-gray-600" };
    return (
      <span className={`text-xs px-2 py-0.5 rounded ${info.color}`}>
        {info.label}
      </span>
    );
  };

  const formatCellValue = (value: unknown): string => {
    if (value === null || value === undefined) return "-";
    if (typeof value === "number") {
      // Format as currency if it looks like money
      if (value > 100 && value < 10000000) {
        return new Intl.NumberFormat("es-MX", {
          style: "currency",
          currency: "MXN",
        }).format(value);
      }
      return new Intl.NumberFormat("es-MX").format(value);
    }
    return String(value);
  };

  if (loading) {
    return (
      <main className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-muted-foreground">Cargando proyecto...</p>
      </main>
    );
  }

  if (!project) {
    return (
      <main className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-muted-foreground mb-4">Proyecto no encontrado</p>
          <Link href="/">
            <Button>Volver al inicio</Button>
          </Link>
        </div>
      </main>
    );
  }

  const isReady = project.status === "ready" || project.status === "discovery_ready";

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto py-6 px-4">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <Link
              href="/"
              className="text-sm text-muted-foreground hover:text-primary"
            >
              ← Mis Proyectos
            </Link>
            <h1 className="text-2xl font-bold mt-2">{project.name}</h1>
          </div>
          <div className="flex items-center gap-3">
            {getStatusBadge(project.status)}
            <Button
              variant="outline"
              size="sm"
              onClick={handleDeleteProject}
              className="text-red-600 hover:text-red-700 hover:bg-red-50"
            >
              Eliminar
            </Button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Data Sources Panel */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow p-4">
              <div className="flex items-center justify-between mb-4">
                <h2 className="font-semibold">Archivos</h2>
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={handleFileUpload}
                  multiple
                  accept=".xlsx,.xls,.csv,.pdf,.docx,.doc,.txt,.md,.png,.jpg,.jpeg"
                  className="hidden"
                />
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={uploadingFiles}
                >
                  {uploadingFiles ? (
                    <span className="flex items-center gap-1">
                      <span className="animate-spin h-3 w-3 border-2 border-primary border-t-transparent rounded-full" />
                      Subiendo...
                    </span>
                  ) : (
                    "+ Agregar"
                  )}
                </Button>
              </div>

              {/* Pending Confirmations */}
              {pendingConfirmations.length > 0 && (
                <div className="space-y-3 mb-4">
                  {pendingConfirmations.map((conf) => (
                    <div
                      key={conf.dataSourceId}
                      className="border-2 border-yellow-300 rounded-lg p-3 bg-yellow-50"
                    >
                      <p className="font-medium text-sm truncate">
                        {conf.filename}
                      </p>
                      <p className="text-xs text-muted-foreground mt-1 mb-2">
                        Selecciona donde guardar:
                      </p>
                      <div className="space-y-2">
                        {conf.options.map((opt, idx) => (
                          <button
                            key={idx}
                            onClick={() =>
                              handleConfirmAction(
                                conf.dataSourceId,
                                opt.action,
                                opt.table
                              )
                            }
                            className="w-full text-left px-3 py-2 text-sm rounded border bg-white hover:bg-gray-50 transition-colors"
                          >
                            <span className="font-medium">{opt.description}</span>
                            <span className="text-xs text-muted-foreground ml-2">
                              ({opt.confidence}%)
                            </span>
                          </button>
                        ))}
                        <button
                          onClick={() =>
                            handleConfirmAction(conf.dataSourceId, "new_table")
                          }
                          className="w-full text-left px-3 py-2 text-sm rounded border bg-white hover:bg-gray-50 transition-colors text-blue-600"
                        >
                          Crear nueva tabla
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {dataSources.length === 0 ? (
                <p className="text-sm text-muted-foreground">
                  No hay archivos todavia
                </p>
              ) : (
                <div className="space-y-3">
                  {dataSources.map((ds) => (
                    <div
                      key={ds.id}
                      className="border rounded p-3 text-sm group"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-medium truncate max-w-[120px]">
                          {ds.original_filename}
                        </span>
                        <div className="flex items-center gap-2">
                          {getStatusBadge(ds.status)}
                          <button
                            onClick={() => handleDeleteFile(ds.id)}
                            className="opacity-0 group-hover:opacity-100 text-red-500 hover:text-red-700 transition-opacity"
                            title="Eliminar archivo"
                          >
                            ✕
                          </button>
                        </div>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        {ds.file_type.toUpperCase()}
                      </p>
                      {ds.tables_extracted && (
                        <p className="text-xs text-green-600 mt-1">
                          {JSON.parse(ds.tables_extracted).length} tabla(s)
                          detectada(s)
                        </p>
                      )}
                      {ds.action_taken && (
                        <p className="text-xs text-blue-600 mt-1">
                          {ds.action_taken === "APPEND" && `Agregado a ${ds.target_table || "tabla"}`}
                          {ds.action_taken === "REPLACE" && `Reemplazo ${ds.target_table || "tabla"}`}
                          {ds.action_taken === "NEW_TABLE" && "Nueva tabla creada"}
                          {ds.action_taken === "SKIP" && "Archivo duplicado"}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Chat Panel */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow flex flex-col h-[700px]">
              {/* Chat Header */}
              <div className="border-b px-4 py-3">
                <h2 className="font-semibold">Chat con IAvoqado</h2>
                <p className="text-xs text-muted-foreground">
                  {isReady
                    ? "Pregunta lo que quieras sobre tu negocio"
                    : "Esperando a que se procesen los archivos..."}
                </p>
              </div>

              {/* Messages */}
              <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.length === 0 ? (
                  <div className="h-full flex items-center justify-center">
                    <div className="text-center text-muted-foreground">
                      <div className="text-4xl mb-4">💬</div>
                      <p>Empieza una conversacion</p>
                      <div className="mt-4 space-y-2 text-sm">
                        <p className="text-muted-foreground">Ejemplos:</p>
                        <button
                          onClick={() => setInput("¿Cuantos clientes tengo?")}
                          className="block w-full text-left px-3 py-2 rounded bg-gray-50 hover:bg-gray-100 transition-colors"
                        >
                          "¿Cuantos clientes tengo?"
                        </button>
                        <button
                          onClick={() => setInput("¿Cual es el total de ingresos?")}
                          className="block w-full text-left px-3 py-2 rounded bg-gray-50 hover:bg-gray-100 transition-colors"
                        >
                          "¿Cual es el total de ingresos?"
                        </button>
                        <button
                          onClick={() => setInput("Muestra los primeros 5 egresos")}
                          className="block w-full text-left px-3 py-2 rounded bg-gray-50 hover:bg-gray-100 transition-colors"
                        >
                          "Muestra los primeros 5 egresos"
                        </button>
                      </div>
                    </div>
                  </div>
                ) : (
                  messages.map((msg) => (
                    <div
                      key={msg.id}
                      className={`flex ${
                        msg.role === "user" ? "justify-end" : "justify-start"
                      }`}
                    >
                      <div
                        className={`max-w-[90%] rounded-lg ${
                          msg.role === "user"
                            ? "bg-primary text-primary-foreground px-4 py-2"
                            : "bg-gray-50 border"
                        }`}
                      >
                        {msg.role === "user" ? (
                          <p>{msg.content}</p>
                        ) : (
                          <div className="p-3 space-y-3">
                            {/* Question type badge */}
                            {msg.question_type && (
                              <div className="flex items-center gap-2">
                                {getQuestionTypeBadge(msg.question_type)}
                                {msg.model_used && (
                                  <span className="text-xs text-muted-foreground">
                                    via {msg.model_used}
                                  </span>
                                )}
                              </div>
                            )}

                            {/* Answer text */}
                            <p className="whitespace-pre-wrap">{msg.content}</p>

                            {/* Data table */}
                            {msg.result_data && msg.result_data.length > 0 && (
                              <div className="mt-3 border rounded overflow-hidden">
                                <div className="max-h-64 overflow-auto">
                                  <Table>
                                    <TableHeader>
                                      <TableRow className="bg-gray-100">
                                        {Object.keys(msg.result_data[0]).map((key) => (
                                          <TableHead key={key} className="font-semibold text-xs">
                                            {key}
                                          </TableHead>
                                        ))}
                                      </TableRow>
                                    </TableHeader>
                                    <TableBody>
                                      {msg.result_data.slice(0, 10).map((row, i) => (
                                        <TableRow key={i}>
                                          {Object.values(row).map((val, j) => (
                                            <TableCell key={j} className="text-xs">
                                              {formatCellValue(val)}
                                            </TableCell>
                                          ))}
                                        </TableRow>
                                      ))}
                                    </TableBody>
                                  </Table>
                                </div>
                                {msg.result_data.length > 10 && (
                                  <p className="text-xs text-muted-foreground p-2 bg-gray-50 border-t">
                                    Mostrando 10 de {msg.result_data.length} resultados
                                  </p>
                                )}
                              </div>
                            )}

                            {/* SQL toggle */}
                            {msg.generated_sql && (
                              <div className="mt-2">
                                <button
                                  onClick={() => toggleSql(msg.id)}
                                  className="text-xs text-muted-foreground hover:text-primary flex items-center gap-1"
                                >
                                  <span>{showSql[msg.id] ? "▼" : "▶"}</span>
                                  <span>Ver SQL</span>
                                </button>
                                {showSql[msg.id] && (
                                  <pre className="mt-2 p-2 bg-gray-900 text-green-400 text-xs rounded overflow-x-auto">
                                    {msg.generated_sql}
                                  </pre>
                                )}
                              </div>
                            )}

                            {/* Feedback buttons */}
                            <div className="flex items-center gap-2 mt-3 pt-2 border-t">
                              <span className="text-xs text-muted-foreground">
                                ¿Fue util esta respuesta?
                              </span>
                              <button
                                onClick={() => handleFeedback(msg.id, "positive")}
                                className={`p-1.5 rounded hover:bg-green-50 transition-colors ${
                                  msg.feedback === "positive"
                                    ? "bg-green-100 text-green-600"
                                    : "text-gray-400"
                                }`}
                                title="Si, fue util"
                              >
                                👍
                              </button>
                              <button
                                onClick={() => handleFeedback(msg.id, "negative")}
                                className={`p-1.5 rounded hover:bg-red-50 transition-colors ${
                                  msg.feedback === "negative"
                                    ? "bg-red-100 text-red-600"
                                    : "text-gray-400"
                                }`}
                                title="No, necesita mejorar"
                              >
                                👎
                              </button>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))
                )}
                {sending && (
                  <div className="flex justify-start">
                    <div className="bg-gray-50 border rounded-lg px-4 py-3">
                      <div className="flex items-center gap-2">
                        <div className="animate-spin h-4 w-4 border-2 border-primary border-t-transparent rounded-full" />
                        <span className="text-muted-foreground">Analizando tu pregunta...</span>
                      </div>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>

              {/* Input */}
              <form
                onSubmit={handleSendMessage}
                className="border-t p-4 flex gap-2"
              >
                <Input
                  value={input}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => setInput(e.target.value)}
                  placeholder={
                    isReady
                      ? "Escribe tu pregunta..."
                      : "Esperando procesamiento..."
                  }
                  disabled={!isReady || sending}
                  className="flex-1"
                />
                <Button type="submit" disabled={!isReady || sending || !input.trim()}>
                  Enviar
                </Button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
