import React from 'react';
import './SourceCard.css';

function timeAgo(dateStr) {
  if (!dateStr) return 'never';
  const diff = (Date.now() - new Date(dateStr)) / 1000;
  if (diff < 3600)  return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

export default function SourceCard({ source }) {
  const statusClass =
    source.status === 'success' ? 'dot-green' :
    source.status === 'running' ? 'dot-amber' : 'dot-red';

  return (
    <div className="source-card">
      <div className="source-header">
        <span className={`dot ${statusClass}`} />
        <span className="source-name">{source.source}</span>
        <span className="source-status">{source.status}</span>
      </div>
      <div className="source-meta">
        <span>Last run: {timeAgo(source.started_at)}</span>
        <span>New items: {source.items_new ?? 0}</span>
        <span>Dupes: {source.items_duplicate ?? 0}</span>
      </div>
      {source.error_message && (
        <div className="source-error">{source.error_message}</div>
      )}
    </div>
  );
}
