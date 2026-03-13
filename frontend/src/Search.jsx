import React, { useState } from 'react';
import axios from 'axios';

const Search = () => {
  const [q, setQ] = useState('');
  const [k, setK] = useState(10);
  const [alp, setAlp] = useState(0.5);
  const [res, setRes] = useState([]);
  const [ld, setLd] = useState(false);

  const handleSearch = async () => {
    if (!q.trim()) return;
    setLd(true);
    try {
      const resp = await axios.post("http://localhost:8080/search", { q: q, k: 10, alpha: alp });
      // Ensure we grab the 'results' array from the JSON response
      setRes(resp.data.results || []);
    } catch (err) {
      console.error("Search error:", err);
      setRes([]);
    } finally {
      setLd(false);
    }
  };

  const Badge = ({ label, val, color = "bg-gray-100 text-gray-800" }) => (
    <span className={`${color} text-xs font-medium px-2.5 py-1 rounded-full mr-2 border border-gray-200 shadow-sm`}>
      <span className="opacity-60 mr-1">{label}:</span>
      <span className="font-bold">{val.toFixed(4)}</span>
    </span>
  );

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div className="space-y-4">
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Search Engine</h1>
        <p className="text-slate-500">Query your documents using hybrid BM25 and Vector search.</p>
      </div>

      <div className="flex flex-col md:flex-row gap-4">
        <div className="relative flex-grow">
          <input
            type="text"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="Search documents..."
            className="w-full pl-4 pr-12 py-4 text-lg bg-white border border-slate-200 rounded-2xl shadow-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all placeholder:text-slate-400"
          />
        </div>
        <button
          onClick={handleSearch}
          disabled={ld}
          className="px-8 py-4 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300 text-white font-bold rounded-2xl shadow-lg shadow-blue-200 transition-all active:scale-95 flex items-center justify-center min-w-[140px]"
        >
          {ld ? (
            <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
          ) : 'Search'}
        </button>
      </div>

      <div className="bg-white p-6 rounded-2xl border border-slate-100 shadow-sm space-y-3">
        <div className="flex justify-between items-end">
          <label className="text-sm font-semibold text-slate-700 uppercase tracking-wider">Tuning: Alpha ({alp.toFixed(1)})</label>
          <div className="flex gap-4 text-xs font-bold text-slate-400">
            <span className={alp === 0 ? "text-blue-600" : ""}>VECTOR ONLY</span>
            <span className={alp === 1 ? "text-blue-600" : ""}>BM25 ONLY</span>
          </div>
        </div>
        <input
          type="range"
          min="0"
          max="1"
          step="0.1"
          value={alp}
          onChange={(e) => setAlp(parseFloat(e.target.value))}
          className="w-full h-2 bg-slate-100 rounded-lg appearance-none cursor-pointer accent-blue-600"
        />
        <div className="flex justify-between text-xs font-medium text-slate-400 px-1">
          <span>Neural/Semantic</span>
          <span>Keyword/Literal</span>
        </div>
      </div>

      <div className="space-y-4">
        {res.length > 0 ? (
          <>
            <h2 className="text-xl font-bold text-slate-800 px-1">Top Results</h2>
            {res.map((r, i) => (
              <div key={i} className="bg-white border border-slate-100 shadow-sm rounded-2xl p-6 hover:shadow-md transition-shadow group">
                <div className="flex flex-col gap-1">
                  <div className="text-xs font-mono text-slate-400 mb-1 truncate">{r.doc_id}</div>
                  <h3 className="text-lg font-bold text-slate-800 leading-tight group-hover:text-blue-600 transition-colors mb-2">
                    {r.title}
                  </h3>
                  <p className="text-sm text-slate-600 mb-4 line-clamp-3 leading-relaxed">
                    {r.snip}
                  </p>
                  <div className="flex flex-wrap gap-2 pt-2 border-t border-slate-50">
                    <Badge label="SCORE" val={r.score} color="bg-blue-50 text-blue-700" />
                    <Badge label="BM25" val={r.bm25_score} />
                    <Badge label="VEC" val={r.vec_score} />
                  </div>
                </div>
              </div>
            ))}
          </>
        ) : !ld && (
          <div className="py-20 text-center border-2 border-dashed border-slate-200 rounded-3xl">
            <p className="text-slate-400 font-medium">No results to display. Enter a query to begin.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Search;
