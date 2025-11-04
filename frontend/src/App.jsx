import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://127.0.0.1:5001';

function App() {
  const [status, setStatus] = useState({});
  const [config, setConfig] = useState({});
  const [report, setReport] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    console.log("Component mounted, fetching data...");
    fetchStatus();
    fetchConfig();
  }, []);

  const fetchStatus = async () => {
    console.log("Fetching status...");
    try {
      const response = await axios.get(`${API_URL}/status`);
      setStatus(response.data);
    } catch (error) {
      console.error('Error fetching status:', error);
    }
  };

  const fetchConfig = async () => {
    try {
      const response = await axios.get(`${API_URL}/config`);
      setConfig(response.data);
    } catch (error) {
      console.error('Error fetching config:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStart = async () => {
    try {
      await axios.post(`${API_URL}/start`);
      fetchStatus();
    } catch (error) {
      console.error('Error starting bot:', error);
    }
  };

  const handleStop = async () => {
    try {
      await axios.post(`${API_URL}/stop`);
      fetchStatus();
    } catch (error) {
      console.error('Error stopping bot:', error);
    }
  };

  const handleConfigChange = (e) => {
    const { name, value } = e.target;
    setConfig((prevConfig) => ({ ...prevConfig, [name]: value }));
  };

  const handleConfigSave = async () => {
    try {
      await axios.post(`${API_URL}/config`, config);
      alert('Configuration saved!');
    } catch (error) {
      console.error('Error saving config:', error);
      alert('Failed to save configuration.');
    }
  };

  const fetchReport = async () => {
    try {
      const response = await axios.get(`${API_URL}/report`);
      setReport(response.data.report);
    } catch (error) {
      console.error('Error fetching report:', error);
      setReport('Could not fetch report.');
    }
  };

  if (loading) {
    return <div className="container mt-4">Loading...</div>;
  }

  return (
    <div className="container mt-4">
      <h1 className="mb-4">EMA Crossover Trading Bot</h1>

      {/* Control Panel */}
      <div className="card mb-4">
        <div className="card-header">Control Panel</div>
        <div className="card-body">
          <button className="btn btn-success me-2" onClick={handleStart} disabled={status.running}>
            Start Bot
          </button>
          <button className="btn btn-danger" onClick={handleStop} disabled={!status.running}>
            Stop Bot
          </button>
        </div>
      </div>

      {/* Status Display */}
      <div className="card mb-4">
        <div className="card-header">Bot Status</div>
        <div className="card-body">
          <p><strong>Status:</strong> {status.running ? 'Running' : 'Stopped'}</p>
          <p><strong>Position:</strong> {status.current_position || 'None'}</p>
          <p><strong>Last Signal:</strong> {status.last_signal || 'None'}</p>
          <p><strong>Last Price:</strong> {status.last_ltp}</p>
          <p><strong>Server Time:</strong> {status.server_time}</p>
          <button className="btn btn-primary" onClick={fetchStatus}>Refresh Status</button>
        </div>
      </div>

      {/* Configuration */}
      <div className="card mb-4">
        <div className="card-header">Configuration</div>
        <div className="card-body">
          <div className="row">
            {Object.keys(config).map((key) => (
              <div className="col-md-6 mb-3" key={key}>
                <label className="form-label">{key.replace('_', ' ')}</label>
                <input
                  type="text"
                  className="form-control"
                  name={key}
                  value={config[key] || ''}
                  onChange={handleConfigChange}
                  disabled={status.running}
                />
              </div>
            ))}
          </div>
          <button className="btn btn-primary" onClick={handleConfigSave} disabled={status.running}>
            Save Configuration
          </button>
        </div>
      </div>

      {/* Report */}
      <div className="card">
        <div className="card-header">Daily Report</div>
        <div className="card-body">
          <button className="btn btn-info mb-3" onClick={fetchReport}>
            Fetch Latest Report
          </button>
          <pre>{report}</pre>
        </div>
      </div>
    </div>
  );
}

export default App;
