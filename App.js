import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [query, setQuery] = useState('');
  const [model, setModel] = useState('llama');
  const [sqlQuery, setSqlQuery] = useState('');
  const [results, setResults] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSqlQuery('');
    setResults('');

    try {
      const response = await axios.post('http://localhost:8000/generate-sql/', {
        user_query: query,
        model_choice: model,
      });

      if (response.data.status === 'success') {
        setSqlQuery(response.data.sql || 'SQL query generated.');
        setResults(JSON.stringify(response.data.results, null, 2));
      } else {
        setSqlQuery(response.data.sql || 'No SQL query returned.');
        setError(response.data.message);
      }
    } catch (err) {
      setError(err.response?.data?.message || err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <h1 className="title">SQL Query Generator</h1>
      <form onSubmit={handleSubmit} className="form-container">
        <div className="input-group">
          <label className="label">Natural Language Query</label>
          <textarea
            className="textarea"
            rows="4"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., List all customers from Germany"
          />
        </div>
        <div className="input-group">
          <label className="label">Model</label>
          <select
            className="select"
            value={model}
            onChange={(e) => setModel(e.target.value)}
          >
            <option value="llama">LLaMA</option>
            <option value="qwen">Qwen</option>
          </select>
        </div>
        <button className="button" type="submit" disabled={loading}>
          {loading ? 'Generating...' : 'Generate SQL'}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {(sqlQuery || results) && (
        <div className="result-container">
          <h2 className="result-title">Generated SQL Query</h2>
          <pre className="result-text">{sqlQuery}</pre>

          <h2 className="result-title">Query Results</h2>
          <pre className="result-text">{results}</pre>
        </div>
      )}
    </div>
  );
}

export default App;
