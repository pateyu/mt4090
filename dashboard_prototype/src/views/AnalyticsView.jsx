import React, { useState, useEffect } from 'react';

export const AnalyticsView = ({ searchQuery, onSelectPlayer }) => {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(true);

    const parseNil = (nilStr) => {
        if (!nilStr) return 1;
        const s = nilStr.toUpperCase();
        const val = parseFloat(s.replace('$', '').replace('M', '').replace('K', ''));
        if (s.includes('M')) return val * 1000000;
        if (s.includes('K')) return val * 1000;
        return val;
    };

    useEffect(() => {
        setLoading(true);
        const url = searchQuery
            ? `http://localhost:8000/api/players?limit=5000&search=${encodeURIComponent(searchQuery)}`
            : 'http://localhost:8000/api/players?limit=5000';

        fetch(url)
            .then(res => res.json())
            .then(json => {
                const players = json.players.map(p => {
                    const cap = parseNil(p.nil_cap);
                    return {
                        ...p,
                        nilValue: cap,
                        roi: ((p.swv ?? 0) / Math.max(0.5, cap / 100000)).toFixed(1)
                    };
                });
                players.sort((a, b) => b.roi - a.roi);
                setData(players);
                setLoading(false);
            })
            .catch(() => setLoading(false));
    }, [searchQuery]);

    return (
        <div className="animate-fade-in px-4">
            {/* Hero */}
            <div className="mb-12 max-w-2xl pt-8">
                <div className="flex items-center gap-3 mb-4">
                    <span className="font-mono text-[9px] tracking-[0.2em] text-violet-400 uppercase border border-violet-500/20 rounded-full px-2.5 py-0.5 bg-violet-500/5">
                        Market Alpha
                    </span>
                </div>
                <h1 className="text-4xl md:text-6xl font-extrabold tracking-tighter leading-none mb-6 text-white uppercase italic">
                    ROI Matrix<span className="text-violet-500">.</span>
                </h1>
                <p className="text-white/70 text-base leading-relaxed max-w-xl font-light">
                    Isolating <span className="text-white font-bold italic">Market Disparities</span>. This matrix ranks players by their efficiency output (SWV) relative to their estimated NIL market cap. High ROI indicates undervalued production.
                </p>
            </div>

            <div className="grid grid-cols-1 gap-8 mb-20">
                <div className="bg-white/[0.01] border border-white/10 rounded-3xl overflow-hidden backdrop-blur-md">
                    <div className="p-8 border-b border-white/5 bg-white/[0.02] flex items-center justify-between">
                        <div>
                            <h3 className="font-mono text-[10px] tracking-[0.3em] text-white/90 uppercase">Market Efficiency Leaderboard</h3>
                            <p className="text-[11px] text-white/70 uppercase tracking-widest mt-1">Sorting by SWV-to-Dollar Alpha</p>
                        </div>
                        <div className="flex items-center gap-4">
                            <div className="h-8 w-px bg-white/5 mx-4" />
                            <div className="text-right">
                                <div className="text-[9px] font-mono text-violet-400 uppercase tracking-widest mb-1">Matrix Active</div>
                                <div className="text-xs font-bold text-white uppercase italic">2026 Season Cycle</div>
                            </div>
                        </div>
                    </div>

                    <div className="overflow-x-auto">
                        <table className="w-full text-left border-collapse">
                            <thead>
                                <tr className="text-[10px] font-mono text-white/80 uppercase tracking-[0.2em] bg-white/[0.01]">
                                    <th className="p-6 font-normal">ROI Rank</th>
                                    <th className="p-6 font-normal">Identity</th>
                                    <th className="p-6 font-normal text-right">SWV Output</th>
                                    <th className="p-6 font-normal text-right">Market Cap</th>
                                    <th className="p-6 font-normal text-right text-violet-400 italic">Alpha Score</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-white/5">
                                {loading ? (
                                    [...Array(10)].map((_, i) => (
                                        <tr key={i} className="animate-pulse">
                                            <td colSpan={5} className="p-6 h-16 bg-white/[0.01]" />
                                        </tr>
                                    ))
                                ) : (
                                    data.map((p, i) => (
                                        <tr
                                            key={p.id}
                                            onClick={() => onSelectPlayer(p.id)}
                                            className="group hover:bg-violet-500/[0.04] transition-all cursor-pointer border-b border-white/[0.04] last:border-0"
                                        >
                                            <td className="p-6 font-mono text-[10px] text-white/70 italic">ALPHA-{(i + 1).toString().padStart(3, '0')}</td>
                                            <td className="p-6">
                                                <div className="text-sm font-bold text-white uppercase italic group-hover:text-violet-400 transition-colors">{p.name}</div>
                                                <div className="text-[10px] text-white/70 uppercase tracking-widest mt-1">{p.team}</div>
                                            </td>
                                            <td className="p-6 text-right font-black text-lg text-white tracking-tighter">{(p.swv ?? 0).toFixed(0)}</td>
                                            <td className="p-6 text-right font-bold text-emerald-400/80 font-mono text-xs">{p.nil_cap}</td>
                                            <td className="p-6 text-right">
                                                <span className="font-mono text-sm font-black text-violet-400 bg-violet-500/10 px-3 py-1.5 rounded-lg border border-violet-500/20 shadow-[0_0_15px_rgba(139,92,246,0.1)]">
                                                    {p.roi}x
                                                </span>
                                            </td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    );
};
