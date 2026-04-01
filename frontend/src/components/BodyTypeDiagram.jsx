import { motion } from 'framer-motion'

const BODY_TYPES = {
  athletic: {
    label: "Athletic / Medium",
    description: "Well-proportioned, active build",
    shoulders: 45,
    waist: 35,
    hips: 38,
    signs: ["Aries", "Mars", "Sagittarius"]
  },
  stocky: {
    label: "Stocky / Sturdy",
    description: "Solid, well-grounded frame",
    shoulders: 50,
    waist: 45,
    hips: 48,
    signs: ["Taurus", "Cancer"]
  },
  slim: {
    label: "Slim / Slender",
    description: "Lean, refined build",
    shoulders: 38,
    waist: 28,
    hips: 32,
    signs: ["Gemini", "Virgo", "Aquarius"]
  },
  wellbuilt: {
    label: "Well-built / Commanding",
    description: "Strong, impressive presence",
    shoulders: 52,
    waist: 40,
    hips: 42,
    signs: ["Leo", "Scorpio"]
  },
  proportioned: {
    label: "Well-proportioned",
    description: "Balanced, harmonious build",
    shoulders: 42,
    waist: 32,
    hips: 38,
    signs: ["Libra", "Pisces"]
  },
  lean: {
    label: "Lean / Thin",
    description: "Angular, disciplined frame",
    shoulders: 40,
    waist: 28,
    hips: 30,
    signs: ["Capricorn", "Saturn"]
  }
}

const LAGNA_BODY_MAPPING = {
  Aries: "athletic",
  Taurus: "stocky",
  Gemini: "slim",
  Cancer: "stocky",
  Leo: "wellbuilt",
  Virgo: "slim",
  Libra: "proportioned",
  Scorpio: "wellbuilt",
  Sagittarius: "athletic",
  Capricorn: "lean",
  Aquarius: "slim",
  Pisces: "proportioned"
}

function BodySilhouette({ type, isSelected, isExpected }) {
  const body = BODY_TYPES[type]
  const color = isSelected ? "#8C250A" : isExpected ? "#B8860B" : "#78716c"

  return (
    <svg viewBox="0 0 100 180" className="w-full h-full">
      {/* Head */}
      <motion.ellipse
        cx="50" cy="20" rx="15" ry="18"
        fill="none" stroke={color} strokeWidth="2"
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ delay: 0.1 }}
      />

      {/* Neck */}
      <motion.path
        d={`M42 38 L42 48 M58 38 L58 48`}
        stroke={color} strokeWidth="2"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ delay: 0.2 }}
      />

      {/* Shoulders */}
      <motion.path
        d={`M${50 - body.shoulders/2} 52 Q50 48 ${50 + body.shoulders/2} 52`}
        fill="none" stroke={color} strokeWidth="2"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ delay: 0.3 }}
      />

      {/* Arms */}
      <motion.path
        d={`M${50 - body.shoulders/2} 52 L${50 - body.shoulders/2 - 10} 90 L${50 - body.shoulders/2 - 8} 100`}
        fill="none" stroke={color} strokeWidth="2"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ delay: 0.4 }}
      />
      <motion.path
        d={`M${50 + body.shoulders/2} 52 L${50 + body.shoulders/2 + 10} 90 L${50 + body.shoulders/2 + 8} 100`}
        fill="none" stroke={color} strokeWidth="2"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ delay: 0.4 }}
      />

      {/* Torso */}
      <motion.path
        d={`M${50 - body.shoulders/2} 52
           L${50 - body.waist/2} 85
           L${50 - body.hips/2} 105
           L${50 - body.hips/2 - 2} 160
           M${50 + body.shoulders/2} 52
           L${50 + body.waist/2} 85
           L${50 + body.hips/2} 105
           L${50 + body.hips/2 + 2} 160`}
        fill="none" stroke={color} strokeWidth="2"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ delay: 0.5, duration: 0.8 }}
      />

      {/* Waist line */}
      <motion.path
        d={`M${50 - body.waist/2} 85 Q50 88 ${50 + body.waist/2} 85`}
        fill="none" stroke={color} strokeWidth="1.5" opacity="0.5"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ delay: 0.6 }}
      />

      {/* Hips line */}
      <motion.path
        d={`M${50 - body.hips/2} 105 Q50 110 ${50 + body.hips/2} 105`}
        fill="none" stroke={color} strokeWidth="1.5" opacity="0.5"
        initial={{ pathLength: 0 }}
        animate={{ pathLength: 1 }}
        transition={{ delay: 0.7 }}
      />
    </svg>
  )
}

export default function BodyTypeDiagram({ lagna, selectedType, onSelect, showAll = false }) {
  const expectedType = LAGNA_BODY_MAPPING[lagna] || "proportioned"
  const types = showAll ? Object.keys(BODY_TYPES) : [expectedType]

  return (
    <div className="space-y-4">
      {!showAll && (
        <div className="text-center mb-4">
          <p className="text-on-surface-variant text-sm font-body">Expected body type for {lagna} Lagna:</p>
          <p className="text-primary font-label font-semibold">{BODY_TYPES[expectedType]?.label}</p>
          <p className="text-on-surface-variant/70 text-xs mt-1 font-body">{BODY_TYPES[expectedType]?.description}</p>
        </div>
      )}

      <div className={`grid ${showAll ? 'grid-cols-3 gap-3' : 'grid-cols-1 justify-items-center'}`}>
        {types.map(typeKey => {
          const bodyType = BODY_TYPES[typeKey]
          const isExpected = typeKey === expectedType
          const isSelected = selectedType === typeKey

          return (
            <motion.button
              key={typeKey}
              whileHover={{ scale: 1.03 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => onSelect?.(typeKey)}
              className={`relative p-3 rounded-2xl border-2 transition-all ${
                isSelected
                  ? 'border-primary bg-primary-container'
                  : isExpected && showAll
                    ? 'border-secondary/50 bg-secondary-container/30'
                    : 'border-outline-variant/30 hover:border-outline-variant bg-surface-container-low'
              }`}
            >
              <div className={`${showAll ? 'h-32' : 'h-48'} w-full`}>
                <BodySilhouette
                  type={typeKey}
                  isSelected={isSelected}
                  isExpected={isExpected && showAll}
                />
              </div>

              <div className="text-center mt-2">
                <p className={`text-xs font-label font-medium ${isSelected ? 'text-on-primary-container' : 'text-on-surface'}`}>
                  {bodyType.label}
                </p>
                {showAll && (
                  <p className="text-xs text-on-surface-variant mt-0.5 font-body">{bodyType.description}</p>
                )}
              </div>

              {isSelected && (
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  className="absolute -top-2 -right-2 w-6 h-6 bg-primary rounded-full flex items-center justify-center"
                >
                  <svg className="w-4 h-4 text-on-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                </motion.div>
              )}
            </motion.button>
          )
        })}
      </div>
    </div>
  )
}
