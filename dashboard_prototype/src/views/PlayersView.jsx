import React, { useState, useEffect } from 'react';
import { Card } from '../components/Card';

export const PlayersView = ({ searchQuery, setSearchQuery, selectedId, onSelectId }) => {
    const [players, setPlayers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [detailedPlayer, setDetailedPlayer] = useState(null);

    // Initial fetch for the roster list
    useEffect(() => {
        setLoading(true);
        const url = searchQuery
            ? `http://localhost:8000/api/players?limit=5000&search=${encodeURIComponent(searchQuery)}`
            : 'http://localhost:8000/api/players?limit=5000';

        fetch(url)
            .then(res => res.json())
            .then(data => {
                setPlayers(data.players);
                setLoading(false);
            })
            .catch(() => setLoading(false));
    }, [searchQuery]);

    // Secondary fetch for detailed autopsy if selected from global state
    useEffect(() => {
        if (!selectedId) {
            setDetailedPlayer(null);
            return;
        }

        // Optimization: check if already in list
        const inList = players.find(p => p.id === selectedId);
        if (inList) {
            setDetailedPlayer(inList);
        } else {
            // Fetch directly from API if selecting from a different view (like Dashboard)
            fetch(`http://localhost:8000/api/players/${selectedId}`)
                .then(res => res.json())
                .then(data => setDetailedPlayer(data))
                .catch(err => console.error("Detailed fetch failed", err));
        }
    }, [selectedId, players]);

    const getRoiGrade = (swv) => {
        if (swv > 95) return 'A+';
        if (swv > 85) return 'A';
        if (swv > 75) return 'B+';
        if (swv > 60) return 'B';
        return 'C+';
    };

    return (
        <div className="animate-fade-in px-4">
            {/* Hero */}
            <div className="mb-12 max-w-2xl pt-8">
                <div className="flex items-center gap-3 mb-4">
                    <span className="font-mono text-[9px] tracking-[0.2em] text-violet-400 uppercase border border-violet-500/20 rounded-full px-2.5 py-0.5 bg-violet-500/5">
                        D1 Intelligence
                    </span>
                </div>
                <h1 className="text-4xl md:text-6xl font-extrabold tracking-tighter leading-none mb-6 uppercase italic text-white">
                    Prospect Finder.
                </h1>
                <p className="text-white/80 text-base leading-relaxed max-w-xl font-light">
                    Leveraging pure on-court SWV impact against estimated NIL Market Cap to isolate high-leverage ROI disparities across Division 1.
                </p>
            </div>

            <div className="mb-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 border-b border-white/[0.04] pb-8">
                <div className="relative flex-1 max-w-md w-full group">
                    <input
                        type="text"
                        placeholder="SEARCH PROSPECTS..."
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        className="w-full bg-white/[0.03] border border-white/5 rounded-full py-3 pl-12 pr-4 text-[10px] text-white placeholder-white/20 focus:outline-none focus:bg-white/[0.06] focus:border-violet-500/30 transition-all font-mono tracking-widest"
                    />
                    <svg className="absolute left-4 top-3.5 h-4 w-4 text-white/20" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                </div>
                <div className="flex items-center gap-10">
                    <div className="flex flex-col">
                        <span className="text-[10px] font-mono text-white/90 uppercase tracking-[0.2em] mb-1">Status</span>
                        <span className="text-xs font-mono text-white flex items-center gap-1.5">
                            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
                            {loading ? 'SYNCING DATA' : 'ENGINE READY'}
                        </span>
                    </div>
                    <div className="flex flex-col">
                        <span className="text-[10px] font-mono text-white/90 uppercase tracking-[0.2em] mb-1">Results</span>
                        <span className="text-xs font-mono text-white">{players.length} PROSPECTS</span>
                    </div>
                </div>
            </div>

            <div className="flex flex-col lg:flex-row gap-8 items-start">
                {/* Table */}
                <div className="flex-1 min-w-0 bg-white/[0.01] border border-white/5 rounded-2xl overflow-hidden relative backdrop-blur-sm">
                    {loading && (
                        <div className="absolute inset-0 z-10 bg-black/60 backdrop-blur-md flex items-center justify-center">
                            <div className="flex flex-col items-center gap-3">
                                <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-violet-500"></div>
                                <span className="font-mono text-[10px] text-white tracking-[0.2em] uppercase">Recalculating Matrix</span>
                            </div>
                        </div>
                    )}
                    <div className="overflow-x-auto max-h-[850px] scrollbar-thin">
                        <table className="w-full text-left text-sm border-collapse selection:bg-violet-500/30">
                            <thead className="sticky top-0 z-20 bg-black/95 backdrop-blur-xl">
                                <tr className="border-b border-white/10 font-mono text-[10px] uppercase tracking-[0.2em] text-white/80">
                                    <th className="p-5 font-medium">Prospect Identity</th>
                                    <th className="p-5 font-medium text-right text-violet-400">SWV Score</th>
                                    <th className="p-5 font-medium text-right">O-SWV</th>
                                    <th className="p-5 font-medium text-right">D-SWV</th>
                                    <th className="p-5 font-medium text-right text-emerald-400">NIL Cap</th>
                                    <th className="p-5 font-medium text-right">Impact Detail</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-white/5 font-mono">
                                {players.map((p, i) => (
                                    <tr
                                        key={p.id}
                                        onClick={() => onSelectId(p.id)}
                                        className={`group cursor-pointer transition-all duration-200 hover:bg-white/[0.03] ${selectedId === p.id ? 'bg-violet-500/10 border-l-2 border-violet-500' : ''}`}
                                    >
                                        <td className="p-5 flex items-center gap-4">
                                            <span className="font-mono text-[10px] text-violet-400/80 bg-violet-500/5 px-2 py-0.5 rounded border border-violet-500/10 shrink-0">ID-{(i + 1).toString().padStart(3, '0')}</span>
                                            <div>
                                                <div className="font-sans text-sm font-semibold text-white group-hover:text-violet-400 transition-colors">{p.name}</div>
                                                <div className="text-[10px] text-white uppercase tracking-widest mt-0.5">{p.team}</div>
                                            </div>
                                        </td>
                                        <td className="p-5 text-right">
                                            <span className={`text-lg font-black tracking-tighter ${(p.swv ?? 0) > 90 ? 'text-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.3)]' : (p.swv ?? 0) > 75 ? 'text-amber-400' : 'text-rose-400'}`}>
                                                {(p.swv ?? 0).toFixed(0)}
                                            </span>
                                        </td>
                                        <td className="p-5 text-right text-white">{(p.o_swv ?? 0).toFixed(0)}</td>
                                        <td className="p-5 text-right text-white">{(p.d_swv ?? 0).toFixed(0)}</td>
                                        <td className="p-5 text-right font-bold text-emerald-400/80">{p.nil_cap}</td>
                                        <td className="p-5 text-right">
                                            <div className="flex flex-col items-end gap-1.5">
                                                <div className="flex items-center gap-3">
                                                    <span className="text-[9px] text-white uppercase tracking-widest font-bold">Portal Risk</span>
                                                    <span className={`text-[10px] font-black ${(p.portal_risk ?? 0) > 60 ? 'text-red-400' : (p.portal_risk ?? 0) > 30 ? 'text-amber-400' : 'text-emerald-400'}`}>
                                                        {(p.portal_risk ?? 0).toFixed(0)}%
                                                    </span>
                                                </div>
                                                <div className="w-20 bg-white/5 h-1 rounded-full overflow-hidden">
                                                    <div className={`h-full transition-all duration-700 ${(p.portal_risk ?? 0) > 60 ? 'bg-red-500' : (p.portal_risk ?? 0) > 30 ? 'bg-amber-500' : 'bg-emerald-500'}`} style={{ width: `${(p.portal_risk ?? 0).toFixed(0)}%` }} />
                                                </div>
                                            </div>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>

                {/* Scouting Panel */}
                <div className="w-full lg:w-[480px] shrink-0">
                    {detailedPlayer ? (
                        <div className="sticky top-8 bg-white/[0.02] border border-white/10 rounded-3xl p-8 backdrop-blur-2xl shadow-2xl animate-fade-in">
                            <div className="flex justify-between items-center mb-10">
                                <div>
                                    <div className="font-mono text-[10px] tracking-[0.3em] uppercase mb-2 bg-gradient-to-r from-violet-400 to-fuchsia-400 bg-clip-text text-transparent font-bold">Scouting Archive</div>
                                    <h3 className="text-2xl font-bold text-white tracking-tight">{detailedPlayer.name}</h3>
                                    <div className="text-[11px] text-violet-400 font-mono tracking-widest uppercase mt-1 flex items-center gap-2">
                                        {detailedPlayer.team}
                                        <span className="w-1.5 h-1.5 rounded-full bg-violet-500/50" />
                                        <span className="text-white/40">PROSPECT-{(players.indexOf(detailedPlayer) + 1).toString().padStart(3, '0')}</span>
                                    </div>
                                </div>
                                <div className="p-3 bg-white/5 rounded-2xl border border-white/10">
                                    <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                                    </svg>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4 mb-8">
                                <div className="bg-white/5 border border-white/5 p-5 rounded-2xl">
                                    <div className="text-[9px] font-mono text-white/90 uppercase tracking-widest mb-3 text-center">Composite SWV</div>
                                    <div className="text-4xl font-black text-center text-white tracking-tighter">
                                        {(detailedPlayer.swv ?? 0).toFixed(0)}
                                    </div>
                                    <div className="h-1 bg-white/5 rounded-full mt-4 relative overflow-hidden">
                                        <div className="absolute inset-y-0 left-0 bg-gradient-to-r from-violet-600 to-violet-400 rounded-full" style={{ width: `${(detailedPlayer.swv ?? 0)}%` }} />
                                    </div>
                                </div>
                                <div className="bg-white/5 border border-white/5 p-5 rounded-2xl">
                                    <div className="text-[9px] font-mono text-white/90 uppercase tracking-widest mb-3 text-center">NIL Market Cap</div>
                                    <div className="text-xl font-bold font-mono text-center text-emerald-400 mt-2">
                                        {detailedPlayer.nil_cap}
                                    </div>
                                    <div className="text-[10px] text-white text-center mt-2 uppercase tracking-wide">D1 Performance ROI</div>
                                </div>
                            </div>

                            <div className="space-y-6">
                                <div>
                                    <div className="flex justify-between items-center mb-3">
                                        <h4 className="text-[10px] font-mono text-white tracking-[0.2em] uppercase">Offensive Impact</h4>
                                        <span className="text-sm font-bold text-white font-mono">{(detailedPlayer.o_swv ?? 0).toFixed(0)}</span>
                                    </div>
                                    <div className="grid grid-cols-3 gap-2">
                                        <div className="p-3 bg-white/[0.03] rounded-xl border border-white/5">
                                            <div className="text-[9px] text-white/90 uppercase mb-1">TS%</div>
                                            <div className="text-sm font-bold text-white font-mono">{(detailedPlayer.ts_pct ?? 0).toFixed(1)}%</div>
                                        </div>
                                        <div className="p-3 bg-white/[0.03] rounded-xl border border-white/5">
                                            <div className="text-[9px] text-white/90 uppercase mb-1">USG%</div>
                                            <div className="text-sm font-bold text-white font-mono">{(detailedPlayer.usage_rate ?? 0).toFixed(1)}%</div>
                                        </div>
                                        <div className="p-3 bg-white/[0.03] rounded-xl border border-white/5">
                                            <div className="text-[9px] text-white/90 uppercase mb-1">PPP</div>
                                            <div className="text-sm font-bold text-white font-mono">{(detailedPlayer.ppp ?? 0).toFixed(2)}</div>
                                        </div>
                                    </div>
                                </div>

                                <div>
                                    <div className="flex justify-between items-center mb-3">
                                        <h4 className="text-[10px] font-mono text-white tracking-[0.2em] uppercase">Valuation Context</h4>
                                    </div>
                                    <div className="p-4 bg-violet-600/10 border border-violet-500/20 rounded-2xl relative overflow-hidden group">
                                        <div className="absolute top-0 right-0 p-3 opacity-10">
                                            <svg className="w-8 h-8 text-violet-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M13 10V3L4 14h7v7l9-11h-7z" />
                                            </svg>
                                        </div>
                                        <div className="flex justify-between items-center mb-2">
                                            <span className="text-xs text-white">Portal Flight Risk</span>
                                            <span className={`text-sm font-bold font-mono ${(detailedPlayer.portal_risk ?? 0) > 50 ? 'text-red-400' : 'text-emerald-400'}`}>
                                                {(detailedPlayer.portal_risk ?? 0) > 50 ? 'HIGH ADVISORY' : 'STABLE'}
                                            </span>
                                        </div>
                                        <p className="text-[10px] text-white/80 leading-relaxed font-light">
                                            Current performance metrics suggest a {(detailedPlayer.portal_risk ?? 0).toFixed(0)}% probability of entering the transfer portal. Strategic NIL alignment recommended.
                                        </p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div className="sticky top-8 bg-white/[0.02] border border-white/5 border-dashed rounded-3xl p-12 flex flex-col items-center justify-center text-center h-[600px] backdrop-blur-sm">
                            <div className="w-20 h-20 bg-white/5 rounded-full flex items-center justify-center mb-6">
                                <svg className="w-8 h-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                                </svg>
                            </div>
                            <h3 className="text-white text-lg font-bold mb-3 tracking-tight">Intelligence Terminal</h3>
                            <p className="text-white text-sm font-light max-w-[240px] leading-relaxed">
                                Select a prospect from the matrix to initialize a comprehensive SWV scouting autopsy.
                            </p>
                            <div className="mt-8 grid grid-cols-2 gap-2 w-full max-w-[280px]">
                                {[1, 2, 3, 4].map(i => <div key={i} className="h-1 bg-white/[0.03] rounded-full animate-pulse" />)}
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};
