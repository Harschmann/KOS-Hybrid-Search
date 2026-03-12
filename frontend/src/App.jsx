import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Search from './Search';
import Dashboard from './Dashboard';

const App = () => {
  return (
    <Router>
      <div className="min-h-screen bg-slate-50 font-sans text-slate-900">
        <nav className="bg-slate-900 text-white shadow-lg sticky top-0 z-50">
          <div className="container mx-auto px-6 py-4 flex items-center justify-between">
            <Link to="/" className="text-2xl font-black tracking-tighter text-white hover:text-indigo-400 transition-colors">
              KOS Search
            </Link>
            <div className="flex gap-8 items-center font-medium">
              <Link to="/" className="hover:text-indigo-400 transition-all duration-200">Search</Link>
              <Link to="/dash" className="hover:text-indigo-400 transition-all duration-200">Dashboard</Link>
            </div>
          </div>
        </nav>

        <main className="container mx-auto px-4 py-8 max-w-6xl">
          <Routes>
            <Route path="/" element={<Search />} />
            <Route path="/dash" element={<Dashboard />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
};

export default App;
