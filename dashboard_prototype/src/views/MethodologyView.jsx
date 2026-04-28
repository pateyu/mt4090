import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Card } from '../components/Card';

const DEFAULT_WEIGHTS = {
    w_porpag: 30, w_usg: 20, w_ts: 15, w_ppp: 15, w_win: 10, w_wiki: 10
};

const SLIDER_CONFIG = [
    { key: 'w_porpag', label: 'Offensive Efficiency', metric: 'PORPAG', desc: 'Points Over Replacement — per-minute production adjusted for pace.' },
    { key: 'w_usg', label: 'Usage Rate', metric: 'USG%', desc: 'Percentage of team possessions handled by the player.' },
    { key: 'w_ts', label: 'Scoring Efficiency', metric: 'TS%', desc: 'True Shooting — true scoring reality including FTs and 3PTs.' },
    { key: 'w_ppp', label: 'PPP Nuance', metric: 'PPP', desc: 'Points Per Possession — the gold standard for efficiency.' },
    { key: 'w_win', label: 'Winning Impact', metric: 'Win%', desc: "Contribution coefficient to team victory outcomes." },
    { key: 'w_wiki', label: 'Brand Velocity', metric: 'Views', desc: 'Wikipedia interest — proxies NIL brand value.' },
];

export const MethodologyView = () => {
    const [weights, setWeights] = useState(DEFAULT_WEIGHTS);
    const [preview, setPreview] = useState([]);
    const [kpi, setKpi] = useState({ total_nil_market: 0, avg_swv: 0 });
    const [loading, setLoading] = useState(false);
    const debounceRef = useRef(null);

    const fetchWithWeights = useCallback((w) => {
        if (debounceRef.current) clearTimeout(debounceRef.current);
        debounceRef.current = setTimeout(() => {
            setLoading(true);
            const params = new URLSearchParams(w).toString();
            Promise.all([
                fetch(`http://localhost:8000/api/dashboard/kpi?${params}`).then(r => r.json()),
                fetch(`http://localhost:8000/api/players?limit=10&${params}`).then(r => r.json()),
            ]).then(([kpiData, playersData]) => {
                setKpi(kpiData);
                setPreview(playersData.players);
                setLoading(false);
            }).catch(() => setLoading(false));
        }, 400);
    }, []);

    useEffect(() => { fetchWithWeights(weights); }, [weights, fetchWithWeights]);

    const totalWeight = Object.values(weights).reduce((a, b) => a + b, 0);
    const handleSliderChange = (key, value) => setWeights(prev => ({ ...prev, [key]: parseInt(value) }));
    const resetWeights = () => setWeights(DEFAULT_WEIGHTS);

    return (
        <div className="animate-fade-in px-4">
            <div className="mb-12 max-w-2xl pt-8">
                <div className="flex items-center gap-3 mb-4">
                    <span className="font-mono text-[9px] tracking-[0.2em] text-violet-400 uppercase border border-violet-500/20 rounded-full px-2.5 py-0.5 bg-violet-500/5">
                        Valuation Protocol
                    </span>
                </div>
                <h1 className="text-4xl md:text-6xl font-extrabold tracking-tighter leading-none mb-6 uppercase italic text-white">
                    Core Logic<span className="text-violet-500">.</span>
                </h1>
                <p className="text-white/90 text-base leading-relaxed max-w-xl font-light">
                    Miner Trailblazers Value (MTV) is an multi-variate assessment of relative D1 impact. We vectorize all athletes against their peers to isolate true market value.
                </p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 mb-20">
                <div className="lg:col-span-12 xl:col-span-7 space-y-8">
                    <div className="bg-white/[0.01] border border-white/10 rounded-3xl p-10 backdrop-blur-xl shadow-2xl">
                        <div className="flex items-center justify-between mb-12">
                            <div>
                                <h3 className="font-mono text-[10px] tracking-[0.3em] text-white/70 uppercase mb-2">Algorithm Tuning</h3>
                                <p className="text-xs text-violet-400 font-bold uppercase tracking-widest italic">Define your specific "Elite" criteria</p>
                            </div>
                            <button onClick={resetWeights} className="px-5 py-2 bg-white/5 border border-white/10 rounded-xl font-mono text-[10px] text-white/70 hover:text-white hover:bg-white/10 transition-all uppercase tracking-widest">
                                Reset Factory Defaults
                            </button>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-x-12 gap-y-10">
                            {SLIDER_CONFIG.map(s => {
                                const pct = totalWeight > 0 ? (((weights[s.key] ?? 0) / Math.max(1, totalWeight)) * 100).toFixed(0) : 0;
                                return (
                                    <div key={s.key} className="group">
                                        <div className="flex justify-between items-center mb-6">
                                            <div className="flex flex-col">
                                                <span className="text-xs font-bold text-white uppercase tracking-wider group-hover:text-violet-400 transition-colors italic">{s.label}</span>
                                                <span className="text-[10px] text-white/50 font-mono tracking-widest mt-1">{s.metric}</span>
                                            </div>
                                            <div className="text-right">
                                                <div className="text-2xl font-black text-white font-mono tracking-tighter">{weights[s.key]}</div>
                                                <div className="text-[9px] font-mono text-violet-500 font-bold tracking-widest">{pct}% INFLUENCE</div>
                                            </div>
                                        </div>
                                        <div className="relative h-1.5 w-full bg-white/5 rounded-full mb-2">
                                            <input
                                                type="range"
                                                min="0"
                                                max="100"
                                                value={weights[s.key]}
                                                onChange={(e) => handleSliderChange(s.key, e.target.value)}
                                                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                                            />
                                            <div className="absolute inset-y-0 left-0 bg-violet-500 rounded-full transition-all duration-300 shadow-[0_0_10px_rgba(139,92,246,0.3)]" style={{ width: `${weights[s.key]}%` }} />
                                            <div className="absolute top-1/2 -translate-y-1/2 h-4 w-4 bg-white border-2 border-violet-500 rounded-full shadow-lg pointer-events-none transition-all duration-300" style={{ left: `calc(${weights[s.key]}% - 8px)` }} />
                                        </div>
                                        <p className="text-[10px] text-white/40 leading-relaxed font-mono mt-4 opacity-0 group-hover:opacity-100 transition-opacity uppercase">{s.desc}</p>
                                    </div>
                                );
                            })}
                        </div>
                    </div>

                    <div className="bg-white/[0.01] border border-white/10 rounded-3xl p-10">
                        <h3 className="font-mono text-[10px] tracking-[0.3em] text-violet-400 uppercase mb-8">Metric Glossary</h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">MTV (Miner Trailblazers Value)</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    The "Master Grade." A weighted composite of 6+ efficiency metrics, percentiled against the entire D1 population. Scores of 90+ indicate "Day 1 Pro Rotation" caliber talent.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">PORPAG</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    Points Over Replacement Per Adjusted Game. It isolates a player's individual contribution to the scoreboard compared to a baseline average D1 roster player.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">Usage Rate (USG%)</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    Defines workload. Measures the percentage of team possessions a player finishes while on the floor. High SWV requires maintaining efficiency at 24%+ usage.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">TS% (True Shooting)</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    The most accurate measure of scoring skill. It accounts for 2-pointers, 3-pointers, and free throws in a single efficiency percentage.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">Points Per Possession (PPP)</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    The "Scout's Gold Standard." Calculated by dividing points by total possessions. Elite prospects (1.25+) generate maximum value from every touch.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">Volume PPG</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    Raw scoring floor. Reflects a player's ability to provide consistent bucket-getting at the High-Major level regardless of individual efficiency variances.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">Win Impact</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    The "Winning Basketball" modifier. Rewards players who contribute to high team victory percentages and post-season success.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">Brand Velocity</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    Public interest proxy. We track Wikipedia page view velocity to measure the active growth of a player's public brand—a key driver of NIL Market Cap.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">Portal Flight Risk</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    Predicts transfer likelihood. Calculates the probability of a player entering the portal based on rotation density and performance trends.
                                </p>
                            </div>
                            <div className="bg-white/[0.02] p-6 rounded-2xl border border-white/5">
                                <h4 className="text-white font-bold mb-3 uppercase text-xs italic tracking-widest">Market Alpha Score</h4>
                                <p className="text-white/60 text-[11px] leading-relaxed font-light">
                                    The ROI Indicator. Identifies "Value for Money" by dividing a player's performance grade (SWV) by their price tag (NIL Cost).
                                </p>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="lg:col-span-12 xl:col-span-5 space-y-8">
                    <div className="bg-violet-600/5 border border-violet-500/20 rounded-3xl p-10 backdrop-blur-md">
                        <h3 className="font-mono text-[10px] tracking-[0.4em] text-violet-400 uppercase mb-8">Plain English Logic</h3>
                        <div className="space-y-6">
                            <div className="flex gap-6">
                                <div className="text-2xl font-black text-violet-500/30 font-mono">01</div>
                                <p className="text-sm text-white/80 leading-relaxed pt-1">
                                    We rank every D1 player (9,000+) across several key categories like scoring efficiency and winning impact.
                                </p>
                            </div>
                            <div className="flex gap-6">
                                <div className="text-2xl font-black text-violet-500/30 font-mono">02</div>
                                <p className="text-sm text-white/80 leading-relaxed pt-1">
                                    We convert those ranks into <span className="text-white font-bold">Percentiles</span>. If you're better than 90% of the league at usage, you get a "90" score in that category.
                                </p>
                            </div>
                            <div className="flex gap-6">
                                <div className="text-2xl font-black text-violet-500/30 font-mono">03</div>
                                <p className="text-sm text-white/80 leading-relaxed pt-1">
                                    Your custom <span className="text-white font-bold italic">Atomic Weights</span> are applied to these percentiles to calculate your final <span className="text-violet-400 font-bold">SWV Score</span>.
                                </p>
                            </div>
                        </div>
                    </div>

                    <div className="bg-black/20 border border-white/5 rounded-3xl overflow-hidden backdrop-blur-sm">
                        <div className="p-6 border-b border-white/5 flex items-center justify-between">
                            <span className="font-mono text-[9px] text-white/60 tracking-widest uppercase italic">Simulated Leaderboard</span>
                            <div className="flex items-center gap-2">
                                <span className={`text-[10px] font-mono ${loading ? 'text-amber-400 animate-pulse' : 'text-emerald-400'}`}>{loading ? 'RE-VECTORIZING' : 'STABLE'}</span>
                            </div>
                        </div>
                        <div className="overflow-x-auto">
                            <table className="w-full text-left text-sm border-collapse font-mono">
                                <tbody className="divide-y divide-white/[0.03]">
                                    {(loading ? [...Array(6)] : preview.slice(0, 6)).map((p, i) => (
                                        <tr key={p?.id || i} className="hover:bg-white/[0.01]">
                                            <td className="p-4 pl-6 text-white/30 text-[9px]">#{i + 1}</td>
                                            <td className="p-4">
                                                <div className="text-xs font-bold text-white uppercase italic">{p?.name || '---'}</div>
                                                <div className="text-[8px] text-white/40 uppercase tracking-widest mt-0.5">{p?.team || '---'}</div>
                                            </td>
                                            <td className="p-4 text-right pr-6">
                                                <div className="text-base font-black text-white tracking-tighter">{p ? (p.swv ?? 0).toFixed(0) : '--'}</div>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};
