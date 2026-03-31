import React, { useEffect, useState } from 'react';
import client from '../api/client';
import SourceCard from '../components/SourceCard';
import StatCard from '../components/StatCard';
import './Sources.css';

export default function Sources() {
  const [runs, setRuns]     = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    client.get('/api/runs', { params: { limit: 50 } })
      .then(r => setRuns(r.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  // Get latest run per source
  const latestBySource = {};
  for (const run of runs) {
    if (!latestBySource[run.source]) {
      latestBySource[run.source] = run;
    }
  }
  const sources = Object.values(latestBySource);

  const active  = sources.filter(s => s.status === 'success').length;
  const warning = sources.filter(s => s.status === 'running').length;
  const offline = sources.filter(s => s.status === 'error').length;

  function handleTrigger(source) {
    const sourceKey = source === 'UB Now' ? 'ubnow_rss' : 'google_scholar';
    client.post(`/api/runs/trigger?source=${sourceKey}`)
      .then(() => alert(`${source} collection triggered!`))
      .catch(() => alert('Failed to trigger'));
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1>Sources</h1>
        <p>Monitor collector health and run status</p>
      </div>

      <div className="sources-stats">
        <StatCard label="Active"  value={active}  sub="last run succeeded" />
        <StatCard label="Running" value={warning} sub="currently in progress" />
        <StatCard label="Errors"  value={offline} sub="last run failed" />
      </div>

      {loading ? (
        <div className="sources-loading">Loading...</div>
      ) : sources.length === 0 ? (
        <div className="sources-empty">
          No collection runs yet. Trigger one from the Dashboard.
        </div>
      ) : (
        <div className="sources-grid">
          {sources.map(source => (
            <div key={source.source} className="source-wrapper">
              <SourceCard source={source} />
              <button
                className="btn btn-secondary source-trigger-btn"
                onClick={() => handleTrigger(source.source)}
              >
                Run now
              </button>
            </div>
          ))}
        </div>
      )}

      <div className="runs-history">
        <div className="runs-history-title">Recent Runs</div>
        <div className="runs-table">
          <div className="runs-header">
            <span>Source</span>
            <span>Started</span>
            <span>Status</span>
            <span>Found</span>
            <span>New</span>
            <span>Dupes</span>
          </div>
          {runs.slice(0, 20).map(run => (
            <div key={run.id} className={`runs-row status-${run.status}`}>
              <span>{run.source}</span>
              <span>{run.started_at ? new Date(run.started_at).toLocaleString() : '—'}</span>
              <span className={`run-status run-status-${run.status}`}>{run.status}</span>
              <span>{run.items_found ?? 0}</span>
              <span>{run.items_new ?? 0}</span>
              <span>{run.items_duplicate ?? 0}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
