"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useRef } from "react";

export default function NewProject() {
  const router = useRouter();
  const [projectName, setProjectName] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [creating, setCreating] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFiles(Array.from(e.target.files));
    }
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    if (e.dataTransfer.files) {
      setFiles(Array.from(e.dataTransfer.files));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!projectName.trim()) {
      setError("El nombre del proyecto es requerido");
      return;
    }
    if (files.length === 0) {
      setError("Debes subir al menos un archivo");
      return;
    }

    setError("");
    setCreating(true);

    try {
      // Step 1: Create project
      const createRes = await fetch("http://localhost:3001/api/projects", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: projectName.trim() }),
      });

      if (!createRes.ok) {
        throw new Error("Error al crear proyecto");
      }

      const { project } = await createRes.json();
      setCreating(false);
      setUploading(true);

      // Step 2: Upload files
      const formData = new FormData();
      files.forEach((file) => {
        formData.append("files", file);
      });

      const uploadRes = await fetch(
        `http://localhost:3001/api/projects/${project.id}/upload`,
        {
          method: "POST",
          body: formData,
        }
      );

      if (!uploadRes.ok) {
        throw new Error("Error al subir archivos");
      }

      // Navigate to project page
      router.push(`/projects/${project.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error desconocido");
      setCreating(false);
      setUploading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-2xl mx-auto py-12 px-4">
        {/* Header */}
        <div className="mb-8">
          <Link
            href="/"
            className="text-sm text-muted-foreground hover:text-primary"
          >
            ← Volver al inicio
          </Link>
          <h1 className="text-3xl font-bold mt-4">Nuevo Proyecto</h1>
          <p className="text-muted-foreground mt-2">
            Sube los archivos de tu negocio para comenzar el analisis
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Project Name */}
          <div className="bg-white rounded-lg shadow p-6">
            <Label htmlFor="name" className="text-base font-medium">
              Nombre del Proyecto
            </Label>
            <Input
              id="name"
              type="text"
              placeholder="Ej: Mi Taqueria 2024"
              value={projectName}
              onChange={(e) => setProjectName(e.target.value)}
              className="mt-2"
            />
          </div>

          {/* File Upload */}
          <div className="bg-white rounded-lg shadow p-6">
            <Label className="text-base font-medium">Archivos</Label>
            <p className="text-sm text-muted-foreground mt-1 mb-4">
              Sube Excel, CSV, PDF, Word, imagenes o cualquier documento de tu
              negocio
            </p>

            <div
              className="border-2 border-dashed rounded-lg p-8 text-center cursor-pointer hover:border-primary transition-colors"
              onDrop={handleDrop}
              onDragOver={(e) => e.preventDefault()}
              onClick={() => fileInputRef.current?.click()}
            >
              <input
                ref={fileInputRef}
                type="file"
                multiple
                onChange={handleFileChange}
                className="hidden"
                accept=".xlsx,.xls,.csv,.pdf,.doc,.docx,.txt,.jpg,.jpeg,.png"
              />

              {files.length === 0 ? (
                <>
                  <div className="text-4xl mb-4">📁</div>
                  <p className="font-medium">
                    Arrastra archivos aqui o haz clic para seleccionar
                  </p>
                  <p className="text-sm text-muted-foreground mt-2">
                    Excel, CSV, PDF, Word, imagenes (max 50MB por archivo)
                  </p>
                </>
              ) : (
                <div className="space-y-2">
                  {files.map((file, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between bg-gray-50 rounded p-2"
                    >
                      <span className="text-sm truncate">{file.name}</span>
                      <span className="text-xs text-muted-foreground">
                        {(file.size / 1024).toFixed(1)} KB
                      </span>
                    </div>
                  ))}
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      setFiles([]);
                    }}
                    className="text-sm text-red-500 hover:underline mt-2"
                  >
                    Quitar todos
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="bg-red-50 text-red-600 rounded-lg p-4">{error}</div>
          )}

          {/* Submit */}
          <Button
            type="submit"
            size="lg"
            className="w-full"
            disabled={creating || uploading}
          >
            {creating
              ? "Creando proyecto..."
              : uploading
              ? "Subiendo archivos..."
              : "Crear Proyecto y Subir Archivos"}
          </Button>
        </form>
      </div>
    </main>
  );
}
