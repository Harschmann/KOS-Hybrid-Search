import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const Card = ({ title, val }) => (
  <div className="bg-white border border-slate-100 p-6 rounded-2xl shadow-sm flex-1 text-center">
    <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-2">{title}</h3>
    <p className="text-3xl font-black text-slate-900">{val}</p>
  </div>
);

const Dashboard = () => {
  const [dat, setDat] = useState({ vol: 0, p50: 0, p95: 0, top_q: [], zero_q: [], trend: [] });
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    const fetchDat = async () => {
      try {
        const res = await axios.get('http://localhost:8080/api/dashboard');
        setDat(res.data);
      } catch (err) {
        console.error("Failed to fetch dash data:", err);
      }
    };
    fetchDat();
  }, []);

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await axios.get('http://localhost:8080/api/logs');
        setLogs(res.data);
      } catch (err) {
        console.error("Failed to fetch logs:", err);
      }
    };
    fetchLogs();
  }, []);

  return (
    <div className="space-y-8">
      <div className="space-y-4">
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">System Performance</h1>
        <p className="text-slate-500">Real-time metrics and historical nDCG trends.</p>
      </div>

      <div className="flex flex-col md:flex-row gap-6">
        <Card title="Total Volume" val={dat.vol} />
        <Card title="p50 Latency" val={`${dat.p50.toFixed(1)}ms`} />
        <Card title="p95 Latency" val={`${dat.p95.toFixed(1)}ms`} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white p-8 rounded-3xl border border-slate-100 shadow-sm">
          <h2 className="text-xl font-bold text-slate-800 mb-6">nDCG @10 Experiment Trend</h2>
          <div className="w-full h-72">
            <ResponsiveContainer>
              <LineChart data={dat.trend}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis
                  dataKey="ts"
                  tick={{ fontSize: 10 }}
                  tickFormatter={(t) => t.split('T')[1].substring(0, 5)}
                  stroke="#94a3b8"
                />
                <YAxis domain={[0, 1]} tick={{ fontSize: 10 }} stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgba(0,0,0,0.1)' }}
                />
                <Line type="monotone" dataKey="ndcg" stroke="#2563eb" strokeWidth={3} dot={{ r: 4, fill: '#2563eb' }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm">
            <h2 className="text-lg font-bold text-slate-800 mb-4">Top Queries</h2>
            <div className="space-y-3">
              {dat.top_q.length > 0 ? dat.top_q.map((t, i) => (
                <div key={i} className="flex justify-between items-center p-2 bg-slate-50 rounded-xl">
                  <span className="text-xs font-bold text-slate-700 truncate mr-2">{t.q}</span>
                  <span className="bg-slate-200 text-slate-600 text-[10px] font-black px-2 py-1 rounded-md">{t.n} REQS</span>
                </div>
              )) : <p className="text-slate-400 text-xs italic">No data.</p>}
            </div>
          </div>
          <div className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm">
            <h2 className="text-lg font-bold text-slate-800 mb-4">Zero-Result Queries</h2>
            <div className="space-y-3">
              {dat.zero_q.length > 0 ? dat.zero_q.map((t, i) => (
                <div key={i} className="flex justify-between items-center p-2 bg-rose-50 rounded-xl">
                  <span className="text-xs font-bold text-rose-700 truncate mr-2">{t.q}</span>
                  <span className="bg-rose-200 text-rose-600 text-[10px] font-black px-2 py-1 rounded-md">{t.n} FAIL</span>
                </div>
              )) : <p className="text-slate-400 text-xs italic">No data.</p>}
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white p-8 rounded-3xl border border-slate-100 shadow-sm overflow-hidden">
        <h2 className="text-xl font-bold text-slate-800 mb-6">Debug Logs (Raw Telemetry)</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-100">
                <th className="pb-4 font-bold text-slate-400 uppercase tracking-widest text-[10px]">Query</th>
                <th className="pb-4 font-bold text-slate-400 uppercase tracking-widest text-[10px]">Lat (ms)</th>
                <th className="pb-4 font-bold text-slate-400 uppercase tracking-widest text-[10px]">Results</th>
                <th className="pb-4 font-bold text-slate-400 uppercase tracking-widest text-[10px]">Errors</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-50">
              {logs.map((l, i) => (
                <tr key={i} className="hover:bg-slate-50 transition-colors">
                  <td className="py-4 font-medium text-slate-700">{l.q}</td>
                  <td className="py-4 text-slate-500 font-mono">{l.lat_ms.toFixed(1)}</td>
                  <td className="py-4 text-slate-500">{l.res_cnt}</td>
                  <td className="py-4 text-rose-500 italic">{l.err || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
