import { useState, useEffect } from "react";
import API from "../api/axios";
import {
  Briefcase,
  Bookmark,
  ExternalLink,
  Calendar,
  TrendingUp,
} from "lucide-react";

export default function Applications() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    API.get("/applications/").then(({ data }) => {
      setApplications(data.applications);
      setLoading(false);
    });
  }, []);

  const filtered =
    filter === "all"
      ? applications
      : applications.filter((a) => a.status === filter);

  const counts = {
    all: applications.length,
    applied: applications.filter((a) => a.status === "applied").length,
    saved: applications.filter((a) => a.status === "saved").length,
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" />
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Applications</h1>
      <p className="text-gray-500 mb-6">
        Track all your applied and saved jobs
      </p>

      {/* Filter tabs */}
      <div className="flex gap-2 mb-6">
        {[
          { key: "all", label: "All", icon: Briefcase },
          { key: "applied", label: "Applied", icon: TrendingUp },
          { key: "saved", label: "Saved", icon: Bookmark },
        ].map(({ key, label, icon: Icon }) => (
          <button
            key={key}
            onClick={() => setFilter(key)}
            className={`inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium transition ${
              filter === key
                ? "bg-indigo-600 text-white"
                : "bg-white border border-gray-200 text-gray-600 hover:bg-gray-50"
            }`}
          >
            <Icon className="h-4 w-4" />
            {label} ({counts[key]})
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <Briefcase className="h-12 w-12 mx-auto mb-3 opacity-40" />
          <p>No {filter === "all" ? "" : filter} applications yet.</p>
          <p className="text-sm mt-1">
            Go to{" "}
            <a href="/recommendations" className="text-indigo-600 underline">
              Recommendations
            </a>{" "}
            to start applying!
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.map((app) => (
            <div
              key={app.id}
              className="bg-white rounded-xl border border-gray-200 p-4 flex items-center gap-4"
            >
              <div
                className={`shrink-0 w-2 h-12 rounded-full ${
                  app.status === "applied" ? "bg-green-400" : "bg-yellow-400"
                }`}
              />

              <div className="flex-1 min-w-0">
                <h3 className="font-semibold text-gray-900 truncate">
                  {app.title}
                </h3>
                <p className="text-sm text-gray-500">{app.company}</p>
              </div>

              <div className="hidden sm:flex items-center gap-4 text-sm text-gray-500">
                <span className="flex items-center gap-1">
                  <TrendingUp className="h-3.5 w-3.5" />
                  {app.similarity_score}%
                </span>
                <span className="flex items-center gap-1">
                  <Calendar className="h-3.5 w-3.5" />
                  {new Date(app.applied_at).toLocaleDateString()}
                </span>
              </div>

              <span
                className={`shrink-0 px-3 py-1 rounded-full text-xs font-medium ${
                  app.status === "applied"
                    ? "bg-green-50 text-green-700"
                    : "bg-yellow-50 text-yellow-700"
                }`}
              >
                {app.status}
              </span>

              {app.url && (
                <a
                  href={app.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="shrink-0 p-2 hover:bg-gray-100 rounded-lg transition"
                >
                  <ExternalLink className="h-4 w-4 text-gray-400" />
                </a>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
