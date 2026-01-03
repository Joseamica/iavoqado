"use client";

import { Button } from "@/components/ui/button";
import Link from "next/link";
import { useEffect, useState } from "react";

interface Project {
  id: string;
  name: string;
  status: string;
  created_at: number;
}

export default function Home() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchProjects = () => {
    fetch("http://localhost:3001/api/projects")
      .then((res) => res.json())
      .then((data) => {
        setProjects(data.projects || []);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  };

  useEffect(() => {
    fetchProjects();
  }, []);

  const handleDeleteProject = async (e: React.MouseEvent, projectId: string) => {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm("¿Eliminar este proyecto y todos sus archivos?")) return;

    try {
      const res = await fetch(`http://localhost:3001/api/projects/${projectId}`, {
        method: "DELETE",
      });
      if (res.ok) {
        fetchProjects();
      }
    } catch (err) {
      console.error("Error deleting project:", err);
    }
  };

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto py-12 px-4">
        {/* Header */}
        <div className="text-center space-y-4 mb-12">
          <h1 className="text-5xl font-bold text-primary">IAvoqado</h1>
          <p className="text-lg text-muted-foreground">
            Tu analista de negocio AI que entiende TODO sobre tu empresa mexicana
          </p>
        </div>

        {/* Actions */}
        <div className="flex gap-4 justify-center mb-12">
          <Link href="/projects/new">
            <Button size="lg" className="px-8">
              Nuevo Proyecto
            </Button>
          </Link>
        </div>

        {/* Projects List */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4">Mis Proyectos</h2>

          {loading ? (
            <p className="text-muted-foreground">Cargando proyectos...</p>
          ) : projects.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              <p>No tienes proyectos todavia.</p>
              <p className="mt-2">
                <Link href="/projects/new" className="text-primary hover:underline">
                  Crea tu primer proyecto
                </Link>
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {projects.map((project) => (
                <Link
                  key={project.id}
                  href={`/projects/${project.id}`}
                  className="block p-4 border rounded-lg hover:border-primary hover:bg-gray-50 transition-colors group"
                >
                  <div className="flex justify-between items-center">
                    <div>
                      <h3 className="font-medium">{project.name}</h3>
                      <p className="text-sm text-muted-foreground">
                        {new Date(project.created_at * 1000).toLocaleDateString("es-MX")}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`text-xs px-2 py-1 rounded ${
                        project.status === "ready"
                          ? "bg-green-100 text-green-700"
                          : project.status === "discovery_ready"
                          ? "bg-blue-100 text-blue-700"
                          : "bg-yellow-100 text-yellow-700"
                      }`}>
                        {project.status === "ready" ? "Listo" :
                         project.status === "discovery_ready" ? "Procesado" :
                         "Procesando"}
                      </span>
                      <button
                        onClick={(e) => handleDeleteProject(e, project.id)}
                        className="opacity-0 group-hover:opacity-100 text-red-500 hover:text-red-700 px-2 py-1 transition-opacity"
                        title="Eliminar proyecto"
                      >
                        ✕
                      </button>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
