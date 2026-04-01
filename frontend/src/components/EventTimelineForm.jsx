/**
 * Event Timeline Form Component
 * =============================
 *
 * Interactive form for submitting past life events for retrospective validation.
 * Shows timeline with age markers and provides real-time validation feedback.
 */

import React, { useState, useEffect } from 'react';

// Event categories with descriptions
const EVENT_CATEGORIES = [
  { id: 'marriage', name: 'Marriage', icon: '💒', description: 'Marriage or relationship commitment' },
  { id: 'career_start', name: 'Career Start', icon: '🎯', description: 'First job or career beginning' },
  { id: 'career_change', name: 'Career Change', icon: '🔄', description: 'Job change or promotion' },
  { id: 'child_birth', name: 'Child Birth', icon: '👶', description: 'Birth of children' },
  { id: 'health_issue', name: 'Health Issue', icon: '🏥', description: 'Significant health event' },
  { id: 'wealth_gain', name: 'Wealth Gain', icon: '💰', description: 'Major financial gain' },
  { id: 'property', name: 'Property', icon: '🏠', description: 'Property purchase' },
  { id: 'education', name: 'Education', icon: '🎓', description: 'Educational milestone' },
  { id: 'travel', name: 'Travel', icon: '✈️', description: 'Significant travel or relocation' },
  { id: 'spiritual', name: 'Spiritual', icon: '🕉️', description: 'Spiritual awakening' },
  { id: 'loss', name: 'Loss', icon: '💔', description: 'Significant loss' },
  { id: 'accident', name: 'Accident', icon: '⚠️', description: 'Accident or injury' },
];

export function EventTimelineForm({
  birthYear,
  currentAge,
  onSubmit,
  onCancel,
  initialCategory = null,
  loading = false
}) {
  const [category, setCategory] = useState(initialCategory || '');
  const [eventYear, setEventYear] = useState('');
  const [eventMonth, setEventMonth] = useState('');
  const [ageAtEvent, setAgeAtEvent] = useState('');
  const [description, setDescription] = useState('');
  const [useAge, setUseAge] = useState(false);

  // Calculate age when year changes
  useEffect(() => {
    if (eventYear && birthYear && !useAge) {
      const calculatedAge = parseInt(eventYear) - birthYear;
      if (calculatedAge >= 0 && calculatedAge <= 120) {
        setAgeAtEvent(calculatedAge.toString());
      }
    }
  }, [eventYear, birthYear, useAge]);

  // Calculate year when age changes
  useEffect(() => {
    if (ageAtEvent && birthYear && useAge) {
      const calculatedYear = birthYear + parseInt(ageAtEvent);
      setEventYear(calculatedYear.toString());
    }
  }, [ageAtEvent, birthYear, useAge]);

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!category) {
      alert('Please select an event category');
      return;
    }

    if (!eventYear && !ageAtEvent) {
      alert('Please provide event year or age');
      return;
    }

    onSubmit({
      event_category: category,
      event_year: eventYear ? parseInt(eventYear) : null,
      event_month: eventMonth ? parseInt(eventMonth) : null,
      age_at_event: ageAtEvent ? parseFloat(ageAtEvent) : null,
      description
    });
  };

  const selectedCategory = EVENT_CATEGORIES.find(c => c.id === category);

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Category Selection */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-3">
          What type of event occurred?
        </label>
        <div className="grid grid-cols-3 sm:grid-cols-4 gap-2">
          {EVENT_CATEGORIES.map((cat) => (
            <button
              key={cat.id}
              type="button"
              onClick={() => setCategory(cat.id)}
              className={`p-3 rounded-lg border text-center transition-all ${
                category === cat.id
                  ? 'border-orange-500 bg-orange-500/20 text-orange-300'
                  : 'border-gray-700 bg-gray-800 text-gray-400 hover:border-gray-600'
              }`}
            >
              <span className="text-2xl block mb-1">{cat.icon}</span>
              <span className="text-xs">{cat.name}</span>
            </button>
          ))}
        </div>
        {selectedCategory && (
          <p className="mt-2 text-sm text-gray-500">{selectedCategory.description}</p>
        )}
      </div>

      {/* Time Input Toggle */}
      <div className="flex items-center space-x-4">
        <button
          type="button"
          onClick={() => setUseAge(false)}
          className={`px-4 py-2 rounded-lg text-sm ${
            !useAge ? 'bg-orange-600 text-white' : 'bg-gray-700 text-gray-400'
          }`}
        >
          By Year
        </button>
        <button
          type="button"
          onClick={() => setUseAge(true)}
          className={`px-4 py-2 rounded-lg text-sm ${
            useAge ? 'bg-orange-600 text-white' : 'bg-gray-700 text-gray-400'
          }`}
        >
          By Age
        </button>
      </div>

      {/* Year/Age Input */}
      <div className="grid grid-cols-2 gap-4">
        {!useAge ? (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1">
                Year
              </label>
              <input
                type="number"
                value={eventYear}
                onChange={(e) => setEventYear(e.target.value)}
                min={birthYear}
                max={new Date().getFullYear()}
                placeholder={`${birthYear} - ${new Date().getFullYear()}`}
                className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white focus:border-orange-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-1">
                Month (optional)
              </label>
              <select
                value={eventMonth}
                onChange={(e) => setEventMonth(e.target.value)}
                className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white focus:border-orange-500 focus:outline-none"
              >
                <option value="">Select month</option>
                {['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].map((m, i) => (
                  <option key={i} value={i + 1}>{m}</option>
                ))}
              </select>
            </div>
          </>
        ) : (
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">
              Age when it happened
            </label>
            <input
              type="number"
              value={ageAtEvent}
              onChange={(e) => setAgeAtEvent(e.target.value)}
              min={0}
              max={currentAge}
              placeholder={`0 - ${currentAge}`}
              className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white focus:border-orange-500 focus:outline-none"
            />
          </div>
        )}
      </div>

      {/* Calculated Display */}
      {ageAtEvent && eventYear && (
        <div className="p-3 bg-gray-800/50 rounded-lg border border-gray-700">
          <span className="text-gray-400">Event at age </span>
          <span className="text-orange-400 font-medium">{ageAtEvent}</span>
          <span className="text-gray-400"> in year </span>
          <span className="text-orange-400 font-medium">{eventYear}</span>
        </div>
      )}

      {/* Description */}
      <div>
        <label className="block text-sm font-medium text-gray-300 mb-1">
          Description (optional)
        </label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Brief description of the event..."
          rows={2}
          className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white focus:border-orange-500 focus:outline-none resize-none"
        />
      </div>

      {/* Actions */}
      <div className="flex space-x-3">
        <button
          type="submit"
          disabled={loading || !category || (!eventYear && !ageAtEvent)}
          className="flex-1 py-3 bg-orange-600 hover:bg-orange-700 text-white font-medium rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? 'Validating...' : 'Validate Event'}
        </button>
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="px-6 py-3 bg-gray-700 hover:bg-gray-600 text-gray-300 rounded-lg transition-colors"
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}

/**
 * Timeline Marker Component
 * Shows a visual timeline with age markers
 */
export function TimelineMarker({ birthYear, currentAge, events = [] }) {
  const decades = [];
  for (let age = 0; age <= currentAge; age += 10) {
    decades.push(age);
  }
  if (decades[decades.length - 1] < currentAge) {
    decades.push(currentAge);
  }

  return (
    <div className="relative py-4">
      {/* Timeline line */}
      <div className="absolute top-1/2 left-0 right-0 h-0.5 bg-gray-700 transform -translate-y-1/2" />

      {/* Decade markers */}
      <div className="relative flex justify-between">
        {decades.map((age) => (
          <div key={age} className="flex flex-col items-center">
            <div className="w-3 h-3 bg-gray-600 rounded-full border-2 border-gray-800 z-10" />
            <span className="mt-2 text-xs text-gray-500">{age}</span>
            <span className="text-xs text-gray-600">{birthYear + age}</span>
          </div>
        ))}
      </div>

      {/* Event markers */}
      {events.map((event, idx) => {
        const position = (event.age / currentAge) * 100;
        return (
          <div
            key={idx}
            className="absolute top-1/2 transform -translate-y-1/2 z-20"
            style={{ left: `${Math.min(position, 95)}%` }}
          >
            <div
              className={`w-4 h-4 rounded-full border-2 ${
                event.validated
                  ? 'bg-green-500 border-green-400'
                  : event.contradicted
                  ? 'bg-red-500 border-red-400'
                  : 'bg-orange-500 border-orange-400'
              }`}
              title={`${event.category} at age ${event.age}`}
            />
          </div>
        );
      })}
    </div>
  );
}

/**
 * Validation Result Card
 * Shows the result of a retrospective validation
 */
export function ValidationResultCard({ result, onDismiss }) {
  const isPositive = result.match_strength === 'strong' || result.match_strength === 'perfect';
  const isNegative = result.match_strength === 'mismatch';

  return (
    <div className={`p-4 rounded-lg border ${
      isPositive ? 'bg-green-900/20 border-green-700' :
      isNegative ? 'bg-red-900/20 border-red-700' :
      'bg-orange-900/20 border-orange-700'
    }`}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-2">
            <span className="text-2xl">
              {isPositive ? '✓' : isNegative ? '✗' : '~'}
            </span>
            <div>
              <h4 className="font-medium text-white capitalize">
                {result.event_category.replace('_', ' ')} at age {result.age_at_event}
              </h4>
              <p className="text-sm text-gray-400">
                During {result.dasha_period} dasha
              </p>
            </div>
          </div>

          <p className="mt-2 text-sm text-gray-300">
            {result.match_details}
          </p>

          <div className="mt-3 flex items-center space-x-4 text-sm">
            <span className={`${
              result.trust_delta > 0 ? 'text-green-400' :
              result.trust_delta < 0 ? 'text-red-400' : 'text-gray-400'
            }`}>
              Trust: {result.trust_delta > 0 ? '+' : ''}{result.trust_delta.toFixed(1)}%
            </span>
            <span className="text-gray-500">
              Match: {(result.match_score * 100).toFixed(0)}%
            </span>
            <span className={`px-2 py-0.5 rounded text-xs ${
              isPositive ? 'bg-green-800 text-green-300' :
              isNegative ? 'bg-red-800 text-red-300' :
              'bg-orange-800 text-orange-300'
            }`}>
              {result.match_strength}
            </span>
          </div>
        </div>

        {onDismiss && (
          <button
            onClick={onDismiss}
            className="text-gray-500 hover:text-gray-300"
          >
            ×
          </button>
        )}
      </div>
    </div>
  );
}

export default EventTimelineForm;
