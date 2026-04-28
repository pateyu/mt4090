import React, { useState, useEffect } from 'react';
import { Card } from '../components/Card';

export const DashboardView = ({ searchQuery, onSelectPlayer }) => {
    const [kpi, setKpi] = useState({ tracked_targets: 0, high_portal_risk: 0, total_nil_market: 0, avg_swv: 0 });
    const [leaderboard, setLeaderboard] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        setLoading(true);
        const url = searchQuery
            ? `http://localhost:8000/api/players?limit=500&search=${encodeURIComponent(searchQuery)}`
            : 'http://localhost:8000/api/players?limit=500';

        Promise.all([
            fetch('http://localhost:8000/api/dashboard/kpi').then(r => r.json()),
            fetch(url).then(r => r.json()),
        ]).then(([kpiData, playersData]) => {
            setKpi(kpiData);
            setLeaderboard(playersData.players.slice(0, 9));
            setLoading(false);
        }).catch(() => setLoading(false));
    }, [searchQuery]);

    return (
        <div className="animate-fade-in px-4">
            {/* Hero */}
            <div className="mb-12 max-w-2xl pt-8">
                <div className="flex items-center gap-3 mb-6">
                    <span className="font-mono text-[10px] tracking-[0.3em] text-violet-400 uppercase border border-violet-500/10 rounded-full px-3 py-1 bg-violet-500/5 inline-flex items-center gap-2">
                        <span className="w-1.5 h-1.5 rounded-full bg-violet-500 animate-pulse" />
                        LIVE 2025-26 SYNC
                    </span>
                </div>
                <h1 className="text-4xl md:text-6xl font-extrabold tracking-tighter leading-none mb-6 uppercase italic text-white font-black">
                    Valuation Matrix<span className="text-violet-500">.</span>
                </h1>
                <p className="text-white/90 text-base leading-relaxed max-w-xl font-light">
                    Predicting pure on-court impact via advanced biometric and box-score modeling. Isolate <span className="text-white">Miner Trailblazers Value (MTV)</span>: a composite rating defining offensive production and team-level impact.
                </p>
            </div>

            {/* KPI Grid */}
            <div className="grid grid-cols-2 xl:grid-cols-4 mb-16 gap-px bg-white/5 border border-white/5 rounded-2xl overflow-hidden backdrop-blur-sm shadow-2xl">
                {[
                    { label: 'TRACKED TARGETS', value: loading ? '···' : (kpi.tracked_targets ?? 0).toLocaleString(), sub: 'D1 EVALUATED', color: 'text-cyan-400' },
                    { label: 'AGGREGATE CAP', value: loading ? '···' : `$${((kpi.total_nil_market ?? 0) / 1_000_000).toFixed(0)}M`, sub: 'TOTAL NIL POOL', color: 'text-violet-400' },
                    { label: 'MEAN D1 SWV', value: loading ? '···' : Math.round(kpi.avg_swv ?? 0), sub: 'LEAGUE AVERAGE', color: 'text-fuchsia-400' },
                    { label: 'PORTAL FLAGS', value: loading ? '···' : (kpi.high_portal_risk ?? 0), sub: 'CRITICAL FLIGHT RISK', color: 'text-amber-400' },
                ].map((card, i) => (
                    <div key={i} className="bg-transparent py-10 px-6 flex flex-col items-center justify-center text-center group hover:bg-white/[0.02] transition-all border-r border-white/5 last:border-0">
                        <div className="font-mono text-[9px] tracking-[0.4em] text-white/50 uppercase mb-4 group-hover:text-violet-400 transition-colors">{card.label}</div>
                        <div className={`text-5xl font-black font-mono tracking-tighter ${card.color}`}>{card.value}</div>
                        <div className="text-[10px] text-white/30 mt-4 font-mono tracking-[0.2em] uppercase group-hover:text-white/60 transition-colors">{card.sub}</div>
                    </div>
                ))}
            </div>

            {/* Leaderboard */}
            <div className="mb-16">
                <div className="flex items-center gap-6 mb-10">
                    <h2 className="font-mono text-[10px] tracking-[0.3em] uppercase whitespace-nowrap bg-gradient-to-r from-violet-400 to-indigo-400 bg-clip-text text-transparent font-bold">High Leverage Breakouts</h2>
                    <div className="flex-1 h-px bg-white/5" />
                </div>

                <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 transition-opacity duration-700 ${loading ? 'opacity-20 ' : 'opacity-100'}`}>
                    {leaderboard.map((player, i) => (
                        <div
                            key={i}
                            onClick={() => onSelectPlayer(player.id)}
                            className="bg-white/[0.02] border border-white/5 p-6 rounded-2xl hover:bg-violet-500/[0.04] hover:border-violet-500/20 transition-all cursor-pointer group shadow-lg active:scale-[0.98]"
                        >
                            <div className="flex items-center justify-between mb-4">
                                <span className="font-mono text-[10px] text-violet-300 bg-violet-500/10 border border-violet-500/20 px-2 py-0.5 rounded-md font-bold">ID-{(i + 1).toString().padStart(3, '0')}</span>
                                <div className="text-2xl font-black text-white font-mono tracking-tighter">{(player.swv ?? 0).toFixed(0)}</div>
                            </div>
                            <div className="mb-6">
                                <div className="text-lg font-bold text-white group-hover:text-violet-400 transition-colors uppercase italic truncate">{player.name}</div>
                                <div className="font-mono text-[10px] text-white uppercase tracking-[0.1em] mt-1">
                                    {player.team} <span className="text-white/60 mx-1">/</span> TS% {player.ts_pct}%
                                </div>
                            </div>
                            <div className="flex items-center justify-between pt-4 border-t border-white/5">
                                <div className="text-[9px] text-white/90 uppercase tracking-widest leading-none">Market Estimation</div>
                                <div className="font-mono text-xs font-bold text-emerald-400 uppercase">{player.nil_cap}</div>
                            </div>
                        </div>
                    ))}
                    {loading && [...Array(9)].map((_, i) => (
                        <div key={`skel-${i}`} className="bg-black/20 border border-white/5 rounded-2xl h-[180px] animate-pulse" />
                    ))}
                </div>
            </div>
        </div>
    );
};
