import React from 'react';

export const Card = ({ children, title, subtitle, className = "", action, accent }) => (
    <div className={`relative bg-transparent border border-white/[0.04] rounded-none p-6 hs-card ${className}`}>
        {accent && (
            <div className="absolute top-0 left-0 w-12 h-px bg-violet-500/40" />
        )}
        {(title || action) && (
            <div className="flex items-center justify-between mb-5">
                <div>
                    {title && (
                        <h3 className="text-[11px] font-mono font-bold text-white/40 tracking-[0.2em] uppercase">{title}</h3>
                    )}
                    {subtitle && <p className="text-[10px] text-white/20 mt-1 max-w-md">{subtitle}</p>}
                </div>
                {action && <div>{action}</div>}
            </div>
        )}
        <div className="flex-1">
            {children}
        </div>
    </div>
);
