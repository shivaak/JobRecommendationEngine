import { useState, useEffect } from "react";
import API from "../api/axios";
import JobCard from "../components/JobCard";
import { Sparkles, AlertCircle, Loader2 } from "lucide-react";

export default function Recommendations() {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchRecommendations = async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await API.get("/recommendations/?top_n=20");
      setRecommendations(data.recommendations);
    } catch (err) {
      setError(
        err.response?.data?.error || "Failed to load recommendations"
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecommendations();
  }, []);

  const handleApply = async (job) => {
    try {
      await API.post("/applications/apply", {
        job_id: job.job_id,
        similarity_score: job.similarity_score,
      });
      setRecommendations((prev) =>
        prev.map((r) =>
          r.job_id === job.job_id ? { ...r, already_applied: true } : r
        )
      );
    } catch (err) {
      alert(err.response?.data?.error || "Application failed");
    }
  };

  const handleSave = async (job) => {
    try {
      await API.post("/applications/save", {
        job_id: job.job_id,
        similarity_score: job.similarity_score,
      });
      alert("Job saved!");
    } catch {
      alert("Failed to save job");
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3">
        <Loader2 className="h-8 w-8 text-indigo-600 animate-spin" />
        <p className="text-gray-500">Computing your recommendations...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12">
        <div className="flex items-center gap-3 p-4 bg-amber-50 border border-amber-200 rounded-xl text-amber-800">
          <AlertCircle className="h-5 w-5 shrink-0" />
          <div>
            <p className="font-medium">{error}</p>
            {error.includes("resume") && (
              <p className="text-sm mt-1">
                Go to your{" "}
                <a href="/profile" className="underline font-medium">
                  Profile
                </a>{" "}
                to upload your resume first.
              </p>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-2">
            <Sparkles className="h-7 w-7 text-purple-500" />
            Recommendations
          </h1>
          <p className="mt-1 text-gray-500">
            {recommendations.length} jobs matched to your profile, sorted by
            priority score
          </p>
        </div>
        <button
          onClick={fetchRecommendations}
          className="px-4 py-2 bg-white border border-gray-200 rounded-lg text-sm font-medium hover:bg-gray-50 transition"
        >
          Refresh
        </button>
      </div>

      {recommendations.length === 0 ? (
        <div className="text-center py-12 text-gray-400">
          <Sparkles className="h-12 w-12 mx-auto mb-3 opacity-40" />
          <p>No recommendations yet. Make sure you've uploaded your resume.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {recommendations.map((job) => (
            <JobCard
              key={job.job_id}
              job={job}
              onApply={handleApply}
              onSave={handleSave}
            />
          ))}
        </div>
      )}
    </div>
  );
}
