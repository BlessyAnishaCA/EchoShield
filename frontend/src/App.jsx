import { useState } from 'react'

// Change this to false to use your teammate's real backend.
const USE_MOCK = true

// FAKE backend: waits 2 seconds, then returns hardcoded data.
function mockAnalyze() {
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        risk_score: 72,
        verdict: 'Likely AI-Generated',
        reasons: [
          'Unusually flat pitch variation',
          'Missing natural breathing pauses',
        ],
      })
    }, 2000)
  })
}

// REAL backend: sends the file to POST /analyze
async function realAnalyze(file) {
  const formData = new FormData()
  formData.append('audio_file', file)

  const response = await fetch('/analyze', {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    throw new Error('Server error: ' + response.status)
  }
  return response.json()
}

function analyzeAudio(file) {
  return USE_MOCK ? mockAnalyze() : realAnalyze(file)
}

// Picks colors based on the score: red (high), yellow (medium), green (low)
function getRiskColors(score) {
  if (score >= 60) return { bar: 'bg-red-500', text: 'text-red-400' }
  if (score >= 30) return { bar: 'bg-yellow-400', text: 'text-yellow-300' }
  return { bar: 'bg-green-500', text: 'text-green-400' }
}

function App() {
  const [file, setFile] = useState(null)
  const [dragging, setDragging] = useState(false)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  function chooseFile(newFile) {
    setFile(newFile)
    setResult(null)
    setError(null)
  }

  function handleDrop(e) {
    e.preventDefault()
    setDragging(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped) chooseFile(dropped)
  }

  function handleSelect(e) {
    const selected = e.target.files[0]
    if (selected) chooseFile(selected)
  }

  async function handleAnalyze() {
    setLoading(true)
    setResult(null)
    setError(null)
    try {
      const data = await analyzeAudio(file)
      setResult(data)
    } catch (err) {
      setError('Could not analyze the audio. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  const colors = result ? getRiskColors(result.risk_score) : null

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col items-center justify-center p-6 text-white">
      <h1 className="text-4xl font-bold mb-2">EchoShield</h1>
      <p className="text-slate-400 mb-8">
        Upload an audio clip to check if the voice is AI-generated
      </p>

      <label
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        className={`w-full max-w-md border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition ${
          dragging ? 'border-blue-400 bg-slate-800' : 'border-slate-600'
        }`}
      >
        <p className="text-lg">Drag and drop an audio file here</p>
        <p className="text-slate-400 text-sm mt-1">or click to choose a file</p>
        <input
          type="file"
          accept="audio/*"
          onChange={handleSelect}
          className="hidden"
        />
      </label>

      {file && <p className="mt-6 text-green-400">Selected: {file.name}</p>}

      {file && !loading && (
        <button
          onClick={handleAnalyze}
          className="mt-6 bg-blue-600 hover:bg-blue-500 px-6 py-3 rounded-lg font-semibold"
        >
          Analyze
        </button>
      )}

      {loading && (
        <div className="mt-8 flex items-center gap-3">
          <div className="w-6 h-6 border-4 border-slate-600 border-t-blue-400 rounded-full animate-spin"></div>
          <p className="text-slate-300">Analyzing audio...</p>
        </div>
      )}

      {error && <p className="mt-6 text-red-400">{error}</p>}

      {result && (
        <div className="mt-8 w-full max-w-md bg-slate-800 rounded-xl p-6">
          <p className="text-slate-400 text-sm">Risk score</p>
          <p className={`text-5xl font-bold ${colors.text}`}>
            {result.risk_score}%
          </p>

          <div className="w-full h-4 bg-slate-700 rounded-full mt-4 overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-700 ${colors.bar}`}
              style={{ width: `${result.risk_score}%` }}
            ></div>
          </div>

          <p className={`text-xl font-semibold mt-4 ${colors.text}`}>
            {result.verdict}
          </p>
          <ul className="list-disc list-inside mt-4 text-slate-300">
            {result.reasons.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

export default App
