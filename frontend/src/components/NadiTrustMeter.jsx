import { motion } from 'framer-motion'
import { Shield, Lock, Unlock, Sparkles } from 'lucide-react'

export default function NadiTrustMeter({
  score,
  reliabilityMultiplier = 0.8,
  lagnaConfirmed = false,
  eventsConfirmed = 0,
  showGate = true,
  gateOverride = null  // Allow backend to override gate status
}) {
  const actualScore = score * reliabilityMultiplier

  // Multiple unlock paths (matches backend logic)
  const standardGate = lagnaConfirmed && eventsConfirmed >= 3 && actualScore >= 65
  const deepValidationGate = eventsConfirmed >= 4 && score >= 35
  const eventBasedGate = eventsConfirmed >= 3 && lagnaConfirmed
  const expertGate = eventsConfirmed >= 6
  const lowReliabilityGate = eventsConfirmed >= 4 && reliabilityMultiplier < 0.5 && score >= 30

  // Use backend override if provided, otherwise calculate locally
  const gateUnlocked = gateOverride !== null
    ? gateOverride
    : (standardGate || deepValidationGate || eventBasedGate || expertGate || lowReliabilityGate)

  // Determine which path unlocked it
  const unlockPath = standardGate ? 'Standard' :
                     deepValidationGate ? 'Deep Validation' :
                     eventBasedGate ? 'Event-Based' :
                     expertGate ? 'Expert' :
                     lowReliabilityGate ? 'Low Reliability' : null

  return (
    <div className="space-y-4">
      {/* Main Trust Score Display */}
      <div className="relative">
        {/* Circular progress */}
        <div className="relative w-32 h-32 mx-auto">
          <svg className="w-full h-full transform -rotate-90" viewBox="0 0 128 128">
            {/* Background circle */}
            <circle
              cx="64" cy="64" r="56"
              fill="none"
              stroke="var(--color-surface-container-high, #e8e0d5)"
              strokeWidth="12"
            />
            {/* Progress circle */}
            <motion.circle
              cx="64" cy="64" r="56"
              fill="none"
              stroke="url(#nadiTrustGradient)"
              strokeWidth="12"
              strokeLinecap="round"
              strokeDasharray={`${2 * Math.PI * 56}`}
              initial={{ strokeDashoffset: 2 * Math.PI * 56 }}
              animate={{
                strokeDashoffset: 2 * Math.PI * 56 * (1 - actualScore / 100)
              }}
              transition={{ duration: 1, ease: "easeOut" }}
            />
            <defs>
              <linearGradient id="nadiTrustGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#8C250A" />
                <stop offset="50%" stopColor="#B8860B" />
                <stop offset="100%" stopColor="#FFB300" />
              </linearGradient>
            </defs>
          </svg>

          {/* Center content */}
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <motion.span
              className="text-3xl font-headline font-bold text-on-surface"
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: "spring", delay: 0.3 }}
            >
              {Math.round(actualScore)}
            </motion.span>
            <span className="text-xs text-on-surface-variant font-label">Trust Score</span>
          </div>
        </div>

        {/* Sparkle effect when high trust */}
        {actualScore >= 65 && (
          <motion.div
            className="absolute top-0 right-1/4"
            animate={{ rotate: 360, scale: [1, 1.2, 1] }}
            transition={{ duration: 3, repeat: Infinity }}
          >
            <Sparkles className="w-5 h-5 text-secondary" />
          </motion.div>
        )}
      </div>

      {/* Reliability indicator */}
      <div className="flex items-center justify-center gap-2 text-xs font-label">
        <span className="text-on-surface-variant">Raw: {score}</span>
        <span className="text-outline-variant">×</span>
        <span className="text-primary">{reliabilityMultiplier} reliability</span>
        <span className="text-outline-variant">=</span>
        <span className="text-on-surface font-medium">{Math.round(actualScore)}%</span>
      </div>

      {/* Verification checklist */}
      <div className="bg-surface-container-low rounded-xl shadow-card p-3 space-y-2">
        <div className="flex items-center gap-2 text-sm">
          <div className={`w-5 h-5 rounded-full flex items-center justify-center ${
            lagnaConfirmed ? 'bg-tertiary-container text-on-tertiary-container' : 'bg-surface-container-high text-on-surface-variant'
          }`}>
            {lagnaConfirmed ? '✓' : '○'}
          </div>
          <span className={`font-body ${lagnaConfirmed ? 'text-on-surface' : 'text-on-surface-variant'}`}>
            Lagna verified
          </span>
        </div>

        <div className="flex items-center gap-2 text-sm">
          <div className={`w-5 h-5 rounded-full flex items-center justify-center ${
            eventsConfirmed >= 3 ? 'bg-tertiary-container text-on-tertiary-container' : 'bg-surface-container-high text-on-surface-variant'
          }`}>
            {eventsConfirmed >= 3 ? '✓' : eventsConfirmed}
          </div>
          <span className={`font-body ${eventsConfirmed >= 3 ? 'text-on-surface' : 'text-on-surface-variant'}`}>
            Events verified ({eventsConfirmed}/3 minimum)
          </span>
        </div>

        <div className="flex items-center gap-2 text-sm">
          <div className={`w-5 h-5 rounded-full flex items-center justify-center ${
            actualScore >= 65 ? 'bg-tertiary-container text-on-tertiary-container' : 'bg-surface-container-high text-on-surface-variant'
          }`}>
            {actualScore >= 65 ? '✓' : '○'}
          </div>
          <span className={`font-body ${actualScore >= 65 ? 'text-on-surface' : 'text-on-surface-variant'}`}>
            Trust threshold (65%+)
          </span>
        </div>
      </div>

      {/* Prediction Gate */}
      {showGate && (
        <motion.div
          className={`flex items-center justify-center gap-3 p-4 rounded-2xl border-2 ${
            gateUnlocked
              ? 'border-secondary/50 bg-secondary-container'
              : 'border-outline-variant/30 bg-surface-container-low'
          }`}
          animate={gateUnlocked ? { scale: [1, 1.02, 1] } : {}}
          transition={{ duration: 1, repeat: gateUnlocked ? Infinity : 0 }}
        >
          {gateUnlocked ? (
            <>
              <Unlock className="w-6 h-6 text-secondary" />
              <div>
                <p className="text-secondary font-label font-semibold">Predictions Unlocked!</p>
                <p className="text-xs text-on-surface-variant font-body">
                  {unlockPath ? `Via ${unlockPath} path` : 'Deep insights are now available'}
                </p>
              </div>
            </>
          ) : (
            <>
              <Lock className="w-6 h-6 text-on-surface-variant" />
              <div>
                <p className="text-on-surface-variant font-label font-medium">Prediction Gate Locked</p>
                <p className="text-xs text-on-surface-variant/70 font-body">
                  {eventsConfirmed >= 3 && !lagnaConfirmed
                    ? 'Verify lagna to unlock'
                    : eventsConfirmed < 3
                      ? `Add ${3 - eventsConfirmed} more events`
                      : actualScore < 65
                        ? 'Add 1 more event or verify family data'
                        : 'Complete verification to unlock'}
                </p>
              </div>
            </>
          )}
        </motion.div>
      )}
    </div>
  )
}
