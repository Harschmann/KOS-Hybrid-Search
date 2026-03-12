import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const data = [
  { ts: "10:06", ndcg: 0.40 },
  { ts: "10:10", ndcg: 0.45 },
  { ts: "10:15", ndcg: 0.42 },
  { ts: "10:20", ndcg: 0.48 }
];

const Card = ({ title, val }) => (
  <div style={{ border: '1px solid #ddd', padding: '15px', borderRadius: '8px', flex: '1', margin: '10px', textAlign: 'center' }}>
    <h3 style={{ margin: '0 0 10px 0', fontSize: '14px', color: '#666' }}>{title}</h3>
    <p style={{ fontSize: '24px', fontWeight: 'bold', margin: '0' }}>{val}</p>
  </div>
);

const Dashboard = () => {
  return (
    <div style={{ padding: '20px', maxWidth: '1000px', margin: 'auto', fontFamily: 'sans-serif' }}>
      <h1>KPI Dashboard</h1>
      
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '30px' }}>
        <Card title="Request Volume" val="1,284" />
        <Card title="p95 Latency" val="142ms" />
        <Card title="Top Queries" val="150" />
      </div>

      <div style={{ background: '#f9f9f9', padding: '20px', borderRadius: '8px', border: '1px solid #ddd' }}>
        <h2>nDCG @10 Trend</h2>
        <div style={{ width: '100%', height: 300 }}>
          <ResponsiveContainer>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="ts" />
              <YAxis domain={[0, 1]} />
              <Tooltip />
              <Line type="monotone" dataKey="ndcg" stroke="#8884d8" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
