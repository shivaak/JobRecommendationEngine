import { useState, useEffect } from "react";
import API from "../api/axios";
import {
  Upload,
  FileText,
  Save,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";

const CATEGORIES = [
  "",
  "Software Development",
  "Data",
  "Design",
  "Marketing",
];

export default function Profile() {
  const [profile, setProfile] = useState(null);
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeText, setResumeText] = useState("");
  const [uploading, setUploading] = useState(false);
  const [uploadMsg, setUploadMsg] = useState("");
  const [prefs, setPrefs] = useState({
    preferred_roles: [],
    preferred_category: "",
    preferred_location: "",
    skills: [],
    auto_apply: false,
    auto_apply_threshold: 0.7,
  });
  const [rolesInput, setRolesInput] = useState("");
  const [skillsInput, setSkillsInput] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState("");

  useEffect(() => {
    API.get("/profile/").then(({ data }) => {
      setProfile(data);
      const p = data.preferences || {};
      setPrefs({
        preferred_roles: p.preferred_roles || [],
        preferred_category: p.preferred_category || "",
        preferred_location: p.preferred_location || "",
        skills: p.skills || [],
        auto_apply: data.auto_apply || false,
        auto_apply_threshold: data.auto_apply_threshold || 0.7,
      });
      setRolesInput((p.preferred_roles || []).join(", "));
      setSkillsInput((p.skills || []).join(", "));
    });
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    setUploading(true);
    setUploadMsg("");

    try {
      if (resumeFile) {
        const fd = new FormData();
        fd.append("resume", resumeFile);
        const { data } = await API.post("/profile/resume", fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        setUploadMsg(data.message);
        setProfile((p) => ({ ...p, has_resume: true, resume_text: data.resume_text_preview }));
      } else if (resumeText.trim()) {
        const { data } = await API.post("/profile/resume", {
          resume_text: resumeText,
        });
        setUploadMsg(data.message);
        setProfile((p) => ({ ...p, has_resume: true, resume_text: data.resume_text_preview }));
      }
    } catch (err) {
      setUploadMsg(err.response?.data?.error || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleSavePrefs = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSaveMsg("");
    try {
      const payload = {
        preferred_roles: rolesInput
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        preferred_category: prefs.preferred_category,
        preferred_location: prefs.preferred_location,
        skills: skillsInput
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        auto_apply: prefs.auto_apply,
        auto_apply_threshold: prefs.auto_apply_threshold,
      };
      await API.put("/profile/preferences", payload);
      setSaveMsg("Preferences saved!");
    } catch {
      setSaveMsg("Failed to save preferences");
    } finally {
      setSaving(false);
    }
  };

  if (!profile) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-8">
      <h1 className="text-3xl font-bold text-gray-900">Profile & Settings</h1>

      {/* Resume upload */}
      <section className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <FileText className="h-5 w-5 text-indigo-600" />
          Resume
        </h2>

        {profile.has_resume && (
          <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg flex items-center gap-2 text-sm text-green-700">
            <CheckCircle2 className="h-4 w-4" />
            Resume uploaded. You can re-upload to update.
          </div>
        )}

        <form onSubmit={handleUpload} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Upload PDF
            </label>
            <input
              type="file"
              accept=".pdf"
              onChange={(e) => setResumeFile(e.target.files[0])}
              className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-indigo-50 file:text-indigo-700 file:font-medium hover:file:bg-indigo-100"
            />
          </div>

          <div className="flex items-center gap-3">
            <div className="flex-1 h-px bg-gray-200" />
            <span className="text-sm text-gray-400">or paste text</span>
            <div className="flex-1 h-px bg-gray-200" />
          </div>

          <textarea
            rows={5}
            value={resumeText}
            onChange={(e) => setResumeText(e.target.value)}
            placeholder="Paste your resume text here..."
            className="w-full border border-gray-300 rounded-lg p-3 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
          />

          {uploadMsg && (
            <div
              className={`p-3 rounded-lg text-sm flex items-center gap-2 ${
                uploadMsg.includes("success")
                  ? "bg-green-50 border border-green-200 text-green-700"
                  : "bg-red-50 border border-red-200 text-red-700"
              }`}
            >
              {uploadMsg.includes("success") ? (
                <CheckCircle2 className="h-4 w-4" />
              ) : (
                <AlertCircle className="h-4 w-4" />
              )}
              {uploadMsg}
            </div>
          )}

          <button
            type="submit"
            disabled={uploading || (!resumeFile && !resumeText.trim())}
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition"
          >
            <Upload className="h-4 w-4" />
            {uploading ? "Uploading..." : "Upload Resume"}
          </button>
        </form>
      </section>

      {/* Preferences */}
      <section className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Job Preferences
        </h2>

        <form onSubmit={handleSavePrefs} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Preferred Roles (comma-separated)
            </label>
            <input
              type="text"
              value={rolesInput}
              onChange={(e) => setRolesInput(e.target.value)}
              placeholder="e.g. Python Developer, Data Scientist"
              className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Preferred Category
            </label>
            <select
              value={prefs.preferred_category}
              onChange={(e) =>
                setPrefs({ ...prefs, preferred_category: e.target.value })
              }
              className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
            >
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c || "All Categories"}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Preferred Location
            </label>
            <input
              type="text"
              value={prefs.preferred_location}
              onChange={(e) =>
                setPrefs({ ...prefs, preferred_location: e.target.value })
              }
              placeholder="e.g. Remote, New York, London"
              className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Your Skills (comma-separated)
            </label>
            <input
              type="text"
              value={skillsInput}
              onChange={(e) => setSkillsInput(e.target.value)}
              placeholder="e.g. python, react, machine learning, sql"
              className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
            />
          </div>

          <div className="border-t border-gray-200 pt-4 mt-4">
            <h3 className="font-medium text-gray-900 mb-3">
              Auto-Apply Settings
            </h3>

            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={prefs.auto_apply}
                onChange={(e) =>
                  setPrefs({ ...prefs, auto_apply: e.target.checked })
                }
                className="h-4 w-4 rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
              />
              <span className="text-sm text-gray-700">
                Enable auto-apply for high-match jobs
              </span>
            </label>

            {prefs.auto_apply && (
              <div className="mt-3 ml-7">
                <label className="block text-sm text-gray-600 mb-1">
                  Auto-apply threshold: {Math.round(prefs.auto_apply_threshold * 100)}%
                </label>
                <input
                  type="range"
                  min="0.5"
                  max="0.95"
                  step="0.05"
                  value={prefs.auto_apply_threshold}
                  onChange={(e) =>
                    setPrefs({
                      ...prefs,
                      auto_apply_threshold: parseFloat(e.target.value),
                    })
                  }
                  className="w-full max-w-xs"
                />
                <p className="text-xs text-gray-400 mt-1">
                  Jobs above this similarity score will be auto-applied
                </p>
              </div>
            )}
          </div>

          {saveMsg && (
            <div
              className={`p-3 rounded-lg text-sm ${
                saveMsg.includes("saved")
                  ? "bg-green-50 text-green-700"
                  : "bg-red-50 text-red-700"
              }`}
            >
              {saveMsg}
            </div>
          )}

          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition"
          >
            <Save className="h-4 w-4" />
            {saving ? "Saving..." : "Save Preferences"}
          </button>
        </form>
      </section>
    </div>
  );
}
