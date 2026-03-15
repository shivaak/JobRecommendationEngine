import {
  MapPin,
  Building2,
  Clock,
  ExternalLink,
  Bookmark,
  Send,
  CheckCircle2,
} from "lucide-react";

export default function JobCard({
  job,
  onApply,
  onSave,
  showActions = true,
}) {
  const scoreColor =
    job.similarity_score >= 70
      ? "text-green-600 bg-green-50 border-green-200"
      : job.similarity_score >= 50
        ? "text-yellow-600 bg-yellow-50 border-yellow-200"
        : "text-gray-600 bg-gray-50 border-gray-200";

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5 hover:shadow-md transition">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <h3 className="text-lg font-semibold text-gray-900 truncate">
            {job.title}
          </h3>
          <div className="flex flex-wrap items-center gap-3 mt-1 text-sm text-gray-500">
            <span className="flex items-center gap-1">
              <Building2 className="h-3.5 w-3.5" />
              {job.company}
            </span>
            <span className="flex items-center gap-1">
              <MapPin className="h-3.5 w-3.5" />
              {job.location}
            </span>
            {job.job_type && (
              <span className="flex items-center gap-1">
                <Clock className="h-3.5 w-3.5" />
                {job.job_type}
              </span>
            )}
          </div>
        </div>

        {job.similarity_score !== undefined && (
          <div
            className={`shrink-0 px-3 py-1.5 rounded-lg border text-sm font-bold ${scoreColor}`}
          >
            {job.similarity_score}%
          </div>
        )}
      </div>

      <p className="mt-3 text-sm text-gray-600 line-clamp-3">
        {job.description}
      </p>

      {job.matched_skills?.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-1.5">
          {job.matched_skills.map((skill) => (
            <span
              key={skill}
              className="px-2 py-0.5 bg-indigo-50 text-indigo-700 text-xs rounded-full font-medium"
            >
              {skill}
            </span>
          ))}
        </div>
      )}

      {showActions && (
        <div className="mt-4 flex items-center gap-2">
          {job.already_applied ? (
            <span className="inline-flex items-center gap-1.5 px-4 py-2 bg-green-50 text-green-700 rounded-lg text-sm font-medium">
              <CheckCircle2 className="h-4 w-4" />
              Applied
            </span>
          ) : (
            <>
              <button
                onClick={() => onApply?.(job)}
                className="inline-flex items-center gap-1.5 px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 transition"
              >
                <Send className="h-4 w-4" />
                Apply
              </button>
              <button
                onClick={() => onSave?.(job)}
                className="inline-flex items-center gap-1.5 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-200 transition"
              >
                <Bookmark className="h-4 w-4" />
                Save
              </button>
            </>
          )}

          {job.url && (
            <a
              href={job.url}
              target="_blank"
              rel="noopener noreferrer"
              className="ml-auto inline-flex items-center gap-1 text-sm text-indigo-600 hover:underline"
            >
              View <ExternalLink className="h-3.5 w-3.5" />
            </a>
          )}
        </div>
      )}
    </div>
  );
}
