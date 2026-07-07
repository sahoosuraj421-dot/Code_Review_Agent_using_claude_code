import { useState } from 'react'

function App() {
  const [task, setTask] = useState('')
  const [code, setCode] = useState('')
  const [reviewInstructions, setReviewInstructions] = useState('')
  const [output, setOutput] = useState('')
  const [status, setStatus] = useState('')
  const [files, setFiles] = useState([])

  const runTask = async () => {
    setStatus('Running task...')
    setOutput('')

    try {
      const response = await fetch('/api/run-task', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task }),
      })

      const data = await response.json()
      if (!response.ok) {
        setStatus('Error')
        setOutput(data.detail || JSON.stringify(data))
        return
      }

      setStatus(data.status)
      setOutput(data.final_output || data.execution_result || 'Task completed.')
      setFiles(data.files)
    } catch (error) {
      setStatus('Error')
      setOutput(error.message)
    }
  }

  const reviewCode = async () => {
    setStatus('Reviewing code...')
    setOutput('')

    try {
      const response = await fetch('/api/review-code', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, instructions: reviewInstructions }),
      })

      const data = await response.json()
      if (!response.ok) {
        setStatus('Error')
        setOutput(data.detail || JSON.stringify(data))
        return
      }

      setStatus('Review complete')
      setOutput(data.review)
    } catch (error) {
      setStatus('Error')
      setOutput(error.message)
    }
  }

  return (
    <div className="app-container">
      <header>
        <h1>Autonomous Coding Agent</h1>
        <p>Run tasks, generate code, and review pasted source code.</p>
      </header>

      <main>
        <section className="panel">
          <h2>Run a coding task</h2>
          <textarea
            placeholder="Describe the task to build or fix code..."
            value={task}
            onChange={(e) => setTask(e.target.value)}
          />
          <button onClick={runTask}>Run Task</button>
        </section>

        <section className="panel">
          <h2>Code review chatbot</h2>
          <textarea
            className="big"
            placeholder="Paste code here for review..."
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
          <input
            type="text"
            placeholder="Optional review instructions"
            value={reviewInstructions}
            onChange={(e) => setReviewInstructions(e.target.value)}
          />
          <button onClick={reviewCode}>Review Code</button>
        </section>

        <section className="panel output-panel">
          <h2>Status</h2>
          <p>{status || 'Idle'}</p>

          <h2>Output</h2>
          <pre>{output}</pre>

          <h2>Sandbox Files</h2>
          <ul>
            {files.map((file) => (
              <li key={file}>{file}</li>
            ))}
          </ul>
        </section>
      </main>
    </div>
  )
}

export default App
