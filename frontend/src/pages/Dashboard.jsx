import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import API from "../api/axios";
import {
  FileText,
  Sparkles,
  Briefcase,
  ArrowRight,
  Upload,
  RefreshCw,
} from "lucide-react";

export default function Dashboard() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [stats, setStats] = useState({ jobs: 0, applications: 0 });
  const [fetching, setFetching] = useState(false);

  useEffect(() => {
    API.get("/profile/").then(({ data }) => setProfile(data));
    API.get("/applications/").then(({ data }) =>
      setStats((s) => ({ ...s, applications: data.total }))
    );
    API.get("/jobs/?per_page=1").then(({ data }) =>
      setStats((s) => ({ ...s, jobs: data.total }))
    );
  }, []);

  const fetchNewJobs = async () => {
    setFetching(true);
    try {
      const { data } = await API.post("/jobs/fetch");
      alert(data.message);
      const { data: jobData } = await API.get("/jobs/?per_page=1");
      setStats((s) => ({ ...s, jobs: jobData.total }));
    } catch {
      alert("Failed to fetch new jobs. Try again later.");
    } finally {
      setFetching(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome, {user?.name}!
        </h1>
        <p className="mt-1 text-gray-500">
          Here's an overview of your job search journey.
        </p>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-50 rounded-lg">
              <FileText className="h-5 w-5 text-indigo-600" />
            </div>
            <div>
              <p className="text-sm text-gray-500">Resume</p>
              <p className="text-lg font-semibold text-gray-900">
                {profile?.has_resume ? "Uploaded" : "Not uploaded"}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-purple-50 rounded-lg">
              <Sparkles className="h-5 w-5 text-purple-600" />
            </div>
            <div>
              <p className="text-sm text-gray-500">Jobs in Database</p>
              <p className="text-lg font-semibold text-gray-900">{stats.jobs}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-green-50 rounded-lg">
              <Briefcase className="h-5 w-5 text-green-600" />
            </div>
            <div>
              <p className="text-sm text-gray-500">Applications</p>
              <p className="text-lg font-semibold text-gray-900">
                {stats.applications}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Quick actions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {!profile?.has_resume && (
          <Link
            to="/profile"
            className="flex items-center gap-4 bg-gradient-to-r from-indigo-500 to-indigo-600 text-white rounded-xl p-6 hover:from-indigo-600 hover:to-indigo-700 transition"
          >
            <Upload className="h-8 w-8 shrink-0" />
            <div>
              <h3 className="font-semibold text-lg">Upload your resume</h3>
              <p className="text-indigo-100 text-sm mt-0.5">
                Upload a PDF resume to get personalized job recommendations
              </p>
            </div>
            <ArrowRight className="h-5 w-5 ml-auto shrink-0" />
          </Link>
        )}

        <Link
          to="/recommendations"
          className="flex items-center gap-4 bg-white border border-gray-200 rounded-xl p-6 hover:shadow-md transition"
        >
          <Sparkles className="h-8 w-8 shrink-0 text-purple-500" />
          <div>
            <h3 className="font-semibold text-lg text-gray-900">
              View Recommendations
            </h3>
            <p className="text-gray-500 text-sm mt-0.5">
              See AI-matched jobs based on your resume and preferences
            </p>
          </div>
          <ArrowRight className="h-5 w-5 ml-auto shrink-0 text-gray-400" />
        </Link>

        <button
          onClick={fetchNewJobs}
          disabled={fetching}
          className="flex items-center gap-4 bg-white border border-gray-200 rounded-xl p-6 hover:shadow-md transition text-left"
        >
          <RefreshCw
            className={`h-8 w-8 shrink-0 text-blue-500 ${
              fetching ? "animate-spin" : ""
            }`}
          />
          <div>
            <h3 className="font-semibold text-lg text-gray-900">
              Fetch New Jobs
            </h3>
            <p className="text-gray-500 text-sm mt-0.5">
              Pull latest remote jobs from Remotive API
            </p>
          </div>
        </button>

        <Link
          to="/applications"
          className="flex items-center gap-4 bg-white border border-gray-200 rounded-xl p-6 hover:shadow-md transition"
        >
          <Briefcase className="h-8 w-8 shrink-0 text-green-500" />
          <div>
            <h3 className="font-semibold text-lg text-gray-900">
              Track Applications
            </h3>
            <p className="text-gray-500 text-sm mt-0.5">
              View all your applied and saved jobs
            </p>
          </div>
          <ArrowRight className="h-5 w-5 ml-auto shrink-0 text-gray-400" />
        </Link>
      </div>
    </div>
  );
}
