import { motion } from 'framer-motion'

// Face shape SVG paths for different Lagna types
const FACE_SHAPES = {
  oval: {
    path: "M50 10 C75 10 90 30 90 55 C90 80 75 95 50 95 C25 95 10 80 10 55 C10 30 25 10 50 10",
    label: "Oval Face",
    signs: ["Gemini", "Libra", "Aquarius"]
  },
  round: {
    path: "M50 10 C80 10 90 40 90 50 C90 80 70 90 50 90 C30 90 10 80 10 50 C10 40 20 10 50 10",
    label: "Round Face",
    signs: ["Cancer", "Taurus", "Pisces"]
  },
  square: {
    path: "M20 15 L80 15 C85 15 90 20 90 25 L90 75 C90 85 85 90 75 90 L25 90 C15 90 10 85 10 75 L10 25 C10 20 15 15 20 15",
    label: "Square/Angular",
    signs: ["Aries", "Capricorn", "Scorpio"]
  },
  oblong: {
    path: "M50 5 C70 5 82 25 82 50 C82 75 70 98 50 98 C30 98 18 75 18 50 C18 25 30 5 50 5",
    label: "Oblong/Long",
    signs: ["Sagittarius", "Leo", "Virgo"]
  },
  heart: {
    path: "M50 95 L15 55 C5 40 15 15 35 15 C45 15 50 25 50 25 C50 25 55 15 65 15 C85 15 95 40 85 55 L50 95",
    label: "Heart-shaped",
    signs: ["Leo", "Libra"]
  }
}

const LAGNA_FACE_MAPPING = {
  Aries: "square",
  Taurus: "round",
  Gemini: "oval",
  Cancer: "round",
  Leo: "oblong",
  Virgo: "oval",
  Libra: "oval",
  Scorpio: "square",
  Sagittarius: "oblong",
  Capricorn: "square",
  Aquarius: "oval",
  Pisces: "round"
}

export default function FaceShapeDiagram({ lagna, selectedShape, onSelect, showComparison = false }) {
  const expectedShape = LAGNA_FACE_MAPPING[lagna] || "oval"
  const shapes = showComparison
    ? Object.keys(FACE_SHAPES)
    : [expectedShape]

  return (
    <div className="space-y-4">
      {!showComparison && (
        <div className="text-center mb-4">
          <p className="text-on-surface-variant text-sm font-body">Expected face shape for {lagna} Lagna:</p>
          <p className="text-primary font-label font-semibold">{FACE_SHAPES[expectedShape]?.label}</p>
        </div>
      )}

      <div className={`grid ${showComparison ? 'grid-cols-3 gap-3' : 'grid-cols-1 justify-items-center'}`}>
        {shapes.map(shapeKey => {
          const shape = FACE_SHAPES[shapeKey]
          const isExpected = shapeKey === expectedShape
          const isSelected = selectedShape === shapeKey

          return (
            <motion.button
              key={shapeKey}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => onSelect?.(shapeKey)}
              className={`relative p-4 rounded-2xl border-2 transition-all ${
                isSelected
                  ? 'border-primary bg-primary-container'
                  : isExpected && showComparison
                    ? 'border-secondary/50 bg-secondary-container/30'
                    : 'border-outline-variant/30 hover:border-outline-variant bg-surface-container-low'
              }`}
            >
              <svg
                viewBox="0 0 100 100"
                className={`w-20 h-24 mx-auto ${showComparison ? '' : 'w-32 h-36'}`}
              >
                {/* Face outline */}
                <motion.path
                  d={shape.path}
                  fill="none"
                  stroke={isSelected ? "#8C250A" : isExpected ? "#B8860B" : "#78716c"}
                  strokeWidth="2.5"
                  initial={{ pathLength: 0 }}
                  animate={{ pathLength: 1 }}
                  transition={{ duration: 1, ease: "easeInOut" }}
                />

                {/* Facial features */}
                <g opacity="0.6">
                  {/* Eyes */}
                  <ellipse cx="35" cy="45" rx="8" ry="4" fill="none" stroke="#78716c" strokeWidth="1.5" />
                  <ellipse cx="65" cy="45" rx="8" ry="4" fill="none" stroke="#78716c" strokeWidth="1.5" />
                  <circle cx="35" cy="45" r="2" fill="#78716c" />
                  <circle cx="65" cy="45" r="2" fill="#78716c" />

                  {/* Nose */}
                  <path d="M50 50 L50 62 L45 65 M50 62 L55 65" fill="none" stroke="#78716c" strokeWidth="1.5" />

                  {/* Mouth */}
                  <path d="M38 75 Q50 82 62 75" fill="none" stroke="#78716c" strokeWidth="1.5" />

                  {/* Eyebrows */}
                  <path d="M27 38 Q35 35 43 38" fill="none" stroke="#78716c" strokeWidth="1.5" />
                  <path d="M57 38 Q65 35 73 38" fill="none" stroke="#78716c" strokeWidth="1.5" />
                </g>

                {isExpected && showComparison && (
                  <circle cx="85" cy="15" r="8" fill="#B8860B" opacity="0.8" />
                )}
              </svg>

              <p className={`text-xs mt-2 text-center font-label ${
                isSelected ? 'text-on-primary-container' : 'text-on-surface-variant'
              }`}>
                {shape.label}
              </p>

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
