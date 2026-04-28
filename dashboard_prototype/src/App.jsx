import React, { useState } from 'react';
import { DashboardView } from './views/DashboardView';
import { PlayersView } from './views/PlayersView';
import { MethodologyView } from './views/MethodologyView';
import { AnalyticsView } from './views/AnalyticsView';
import './App.css';

const MinerTrailblazersLogo = ({ size = 28 }) => (
  <img src="/secondwind-logo.png" alt="Miner Trailblazers" width={size} height={size} className="object-contain" />
);

const NAV_ITEMS = [
  { key: 'Dashboard', label: 'DASHBOARD' },
  { key: 'Players', label: 'PROSPECT FINDER' },
  { key: 'Methodology', label: 'METHODOLOGY' },
  { key: 'Market', label: 'ROI MATRIX' },
];

function App() {
  const [activeTab, setActiveTab] = useState('Dashboard');
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedPlayerId, setSelectedPlayerId] = useState(null);

  const handleSelectPlayer = (id) => {
    setSelectedPlayerId(id);
    setActiveTab('Players');
  };

  const renderContent = () => {
    switch (activeTab) {
      case 'Dashboard': return <DashboardView searchQuery={searchTerm} onSelectPlayer={handleSelectPlayer} />;
      case 'Players': return <PlayersView searchQuery={searchTerm} setSearchQuery={setSearchTerm} selectedId={selectedPlayerId} onSelectId={setSelectedPlayerId} />;
      case 'Methodology': return <MethodologyView />;
      case 'Market': return <AnalyticsView searchQuery={searchTerm} onSelectPlayer={handleSelectPlayer} />;
      default: return <DashboardView searchQuery={searchTerm} />;
    }
  };

  return (
    <div className="min-h-screen bg-black text-[#e8e4df] selection:bg-violet-500/20 flex flex-col">
      {/* Hyperstudio-style nav */}
      <nav className="border-b border-white/[0.04] bg-black/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6">
          <div className="flex items-center justify-between h-14">
            {/* Logo */}
            <button
              onClick={() => setActiveTab('Dashboard')}
              className="flex items-center gap-2.5 group"
            >
              <MinerTrailblazersLogo />
              <span className="font-mono text-[13px] font-bold tracking-[0.08em] text-white/80 group-hover:text-white transition-colors">
                Miner Trailblazers
              </span>
            </button>

            {/* Center Nav */}
            <div className="hidden lg:flex items-center">
              <div className="h-4 w-px bg-white/[0.06] mr-6" />
              {NAV_ITEMS.map(item => (
                <button
                  key={item.key}
                  onClick={() => setActiveTab(item.key)}
                  className={`font-mono text-[10px] tracking-[0.15em] px-4 py-1.5 transition-all ${activeTab === item.key
                    ? 'text-white underline decoration-violet-500 underline-offset-8'
                    : 'text-white/40 hover:text-white/80'
                    }`}
                >
                  {item.label}
                </button>
              ))}
            </div>

            {/* Global Search */}
            <div className="hidden md:flex flex-1 max-w-sm mx-8">
              <div className="relative w-full group">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <svg className="h-3.5 w-3.5 text-white/20 group-focus-within:text-violet-400 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                </div>
                <input
                  type="text"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  placeholder="SEARCH PROSPECTS, TEAMS..."
                  className="block w-full bg-white/[0.03] border border-white/5 rounded-full py-1.5 pl-10 pr-3 text-[10px] font-mono text-white placeholder-white/20 focus:outline-none focus:bg-white/[0.06] focus:border-violet-500/50 transition-all tracking-widest"
                />
              </div>
            </div>

            {/* Right pill */}
            <div className="hidden md:flex">
              <button
                onClick={() => setActiveTab('Methodology')}
                className="font-mono text-[10px] tracking-[0.12em] uppercase text-white/60 hover:text-white border border-white/[0.08] hover:border-white/20 rounded-full px-4 py-1.5 transition-all flex items-center gap-2"
              >
                <span className="w-1.5 h-1.5 rounded-full bg-violet-500" />
                PROTOCOL
              </button>
            </div>

            {/* Mobile nav */}
            <div className="md:hidden flex items-center gap-4">
              {NAV_ITEMS.map(item => (
                <button
                  key={item.key}
                  onClick={() => setActiveTab(item.key)}
                  className={`font-mono text-[9px] tracking-[0.1em] transition-all ${activeTab === item.key ? 'text-white' : 'text-white/25'
                    }`}
                >
                  {item.label.split(' ')[0]}
                </button>
              ))}
            </div>
          </div>
        </div>
      </nav>

      {/* Content */}
      <main className="max-w-6xl mx-auto px-6 py-12 flex-1 w-full">
        {renderContent()}
      </main>

      {/* Footer — barely visible, Hyperstudio-minimal */}
      <footer className="border-t border-white/[0.03] py-8">
        <div className="max-w-6xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <MinerTrailblazersLogo />
            <span className="font-mono text-[9px] tracking-[0.15em] text-white/15 uppercase">&copy; {new Date().getFullYear()} Miner Trailblazers</span>
          </div>
          <div className="flex items-center gap-4 font-mono text-[9px] tracking-[0.1em] text-white/15 uppercase">
            <span>Terminal Core v1.0.2</span>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
