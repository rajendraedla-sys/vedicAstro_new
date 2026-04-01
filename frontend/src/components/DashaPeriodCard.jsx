/**
 * Dasha Period Card
 * =================
 *
 * Displays current dasha period information with
 * visual timeline and interpretation.
 */

import React from 'react';

const PLANET_CONFIG = {
  Sun: { symbol: '☉', color: 'text-orange-400', bg: 'bg-orange-500' },
  Moon: { symbol: '☽', color: 'text-blue-300', bg: 'bg-blue-400' },
  Mars: { symbol: '♂', color: 'text-red-400', bg: 'bg-red-500' },
  Mercury: { symbol: '☿', color: 'text-green-400', bg: 'bg-green-500' },
  Jupiter: { symbol: '♃', color: 'text-yellow-400', bg: 'bg-yellow-500' },
  Venus: { symbol: '♀', color: 'text-pink-400', bg: 'bg-pink-500' },
  Saturn: { symbol: '♄', color: 'text-gray-400', bg: 'bg-gray-500' },
  Rahu: { symbol: '☊', color: 'text-purple-400', bg: 'bg-purple-500' },
  Ketu: { symbol: '☋', color: 'text-indigo-400', bg: 'bg-indigo-500' },
};

const DASHA_YEARS = {
  Sun: 6, Moon: 10, Mars: 7, Mercury: 17, Jupiter: 16,
  Venus: 20, Saturn: 19, Rahu: 18, Ketu: 7,
};

export function PlanetBadge({ planet, size = 'md' }) {
  const config = PLANET_CONFIG[planet] || { symbol: '?', color: 'text-gray-400', bg: 'bg-gray-500' };
  const sizeClasses = {
    sm: 'w-6 h-6 text-xs',
    md: 'w-8 h-8 text-sm',
    lg: 'w-10 h-10 text-base',
  };

  return (
    <div
      className={`${sizeClasses[size]} ${config.bg} rounded-full flex items-center justify-center text-white font-bold`}
      title={planet}
    >
      {config.symbol}
    </div>
  );
}

export function DashaPeriodCard({
  mahadasha,
  antardasha,
  pratyantardasha,
  startDate,
  endDate,
  theme,
  bestFor = [],
  caution = [],
  onViewPast,
  onViewFuture,
}) {
  const mdConfig = PLANET_CONFIG[mahadasha] || {};
  const adConfig = PLANET_CONFIG[antardasha] || {};

  const calculateProgress = () => {
    if (!startDate || !endDate) return 50;
    const start = new Date(startDate);
    const end = new Date(endDate);
    const now = new Date();
    const total = end - start;
    const elapsed = now - start;
    return Math.min(100, Math.max(0, (elapsed / total) * 100));
  };

  const progress = calculateProgress();

  const formatDateRange = () => {
    if (!startDate || !endDate) return 'Current Period';
    const start = new Date(startDate);
    const end = new Date(endDate);
    return `${start.getFullYear()} - ${end.getFullYear()}`;
  };

  return (
    <div className="bg-gray-800/50 backdrop-blur rounded-xl border border-gray-700 overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-medium text-gray-400">CURRENT DASHA</h3>
          <span className="text-xs text-gray-500">{formatDateRange()}</span>
        </div>
      </div>

      {/* Dasha Hierarchy */}
      <div className="p-4 space-y-3">
        {/* Mahadasha */}
        <div className="flex items-center gap-3">
          <PlanetBadge planet={mahadasha} size="lg" />
          <div className="flex-1">
            <div className="flex items-center gap-2">
              <span className={`font-semibold ${mdConfig.color}`}>{mahadasha}</span>
              <span className="text-gray-500 text-sm">Mahadasha</span>
            </div>
            <div className="text-xs text-gray-500">
              {DASHA_YEARS[mahadasha]} year cycle
            </div>
          </div>
        </div>

        {/* Antardasha */}
        <div className="flex items-center gap-3 pl-4 border-l-2 border-gray-700">
          <PlanetBadge planet={antardasha} size="md" />
          <div className="flex-1">
            <div className="flex items-center gap-2">
              <span className={`font-medium ${adConfig.color}`}>{antardasha}</span>
              <span className="text-gray-500 text-sm">Antardasha</span>
            </div>
          </div>
        </div>

        {/* Pratyantardasha */}
        {pratyantardasha && (
          <div className="flex items-center gap-3 pl-8 border-l-2 border-gray-700">
            <PlanetBadge planet={pratyantardasha} size="sm" />
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-300">{pratyantardasha}</span>
              <span className="text-gray-500 text-xs">Pratyantardasha</span>
            </div>
          </div>
        )}

        {/* Progress Bar */}
        <div className="mt-4">
          <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
            <span>Period Progress</span>
            <span>{Math.round(progress)}%</span>
          </div>
          <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
            <div
              className={`h-full ${mdConfig.bg} transition-all duration-500`}
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      </div>

      {/* Theme & Guidance */}
      {theme && (
        <div className="px-4 pb-4">
          <div className="p-3 bg-gray-900/50 rounded-lg">
            <p className="text-sm text-gray-300 italic">"{theme}"</p>
          </div>
        </div>
      )}

      {/* Best For & Caution */}
      {(bestFor.length > 0 || caution.length > 0) && (
        <div className="px-4 pb-4 grid grid-cols-2 gap-3">
          {bestFor.length > 0 && (
            <div>
              <span className="text-xs text-green-400 font-medium">Best for:</span>
              <div className="mt-1 flex flex-wrap gap-1">
                {bestFor.map((item, idx) => (
                  <span key={idx} className="text-xs px-2 py-0.5 bg-green-900/30 text-green-300 rounded">
                    {item}
                  </span>
                ))}
              </div>
            </div>
          )}
          {caution.length > 0 && (
            <div>
              <span className="text-xs text-orange-400 font-medium">Caution:</span>
              <div className="mt-1 flex flex-wrap gap-1">
                {caution.map((item, idx) => (
                  <span key={idx} className="text-xs px-2 py-0.5 bg-orange-900/30 text-orange-300 rounded">
                    {item}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Actions */}
      <div className="px-4 pb-4 flex gap-2">
        <button
          onClick={onViewPast}
          className="flex-1 py-2 text-sm text-gray-400 hover:text-white border border-gray-700 hover:border-gray-600 rounded-lg transition-colors"
        >
          Past Dashas
        </button>
        <button
          onClick={onViewFuture}
          className="flex-1 py-2 text-sm text-indigo-400 hover:text-indigo-300 border border-indigo-700 hover:border-indigo-600 rounded-lg transition-colors"
        >
          Future Periods
        </button>
      </div>
    </div>
  );
}

export function DashaTimeline({ periods, currentDate }) {
  const current = new Date(currentDate || Date.now());

  return (
    <div className="bg-gray-800/50 backdrop-blur rounded-xl border border-gray-700 p-4">
      <h3 className="text-sm font-medium text-gray-400 mb-4">DASHA TIMELINE</h3>

      <div className="relative">
        {/* Timeline Line */}
        <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-700" />

        {/* Periods */}
        <div className="space-y-4">
          {periods.map((period, idx) => {
            const config = PLANET_CONFIG[period.planet] || {};
            const isActive = new Date(period.start) <= current && current <= new Date(period.end);

            return (
              <div key={idx} className="relative flex items-start gap-4">
                {/* Dot */}
                <div
                  className={`relative z-10 w-8 h-8 rounded-full flex items-center justify-center text-sm
                    ${isActive ? config.bg : 'bg-gray-700'} text-white`}
                >
                  {config.symbol}
                </div>

                {/* Content */}
                <div className={`flex-1 ${isActive ? 'opacity-100' : 'opacity-60'}`}>
                  <div className="flex items-center justify-between">
                    <span className={`font-medium ${isActive ? config.color : 'text-gray-400'}`}>
                      {period.planet} {period.type}
                    </span>
                    <span className="text-xs text-gray-500">
                      {new Date(period.start).getFullYear()} - {new Date(period.end).getFullYear()}
                    </span>
                  </div>
                  {period.theme && (
                    <p className="text-sm text-gray-500 mt-1">{period.theme}</p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export default DashaPeriodCard;
