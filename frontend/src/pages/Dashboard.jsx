import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import client from '../api/client';
import StatCard from '../components/StatCard';
import FeedItem from '../components/FeedItem';
import './Dashboard.css';

const CATEGORIES = ['all', 'publication', 'grant', 'talk', 'award', 'news', 'student'];
const SOURCES = [
  { label: 'All Sources', value: 'all' },
  { label: 'UB Now',      value: 'rss_feed' },
  { label: 'Scholar',     value: 'scholar_scrape' },
];

function groupByYear(items) {
  const groups = {};
  for (const item of items) {
    const year = item.original_published_at
      ? String(item.original_published_at).slice(0, 4)
      : 'Unknown';
    if (!groups[year]) groups[year] = [];
    groups[year].push(item);
  }
  return Object.entries(groups).sort((a, b) => b[0].localeCompare(a[0]));
}

export default function Dashboard() {
  const [stats, setStats]         = useState(null);
  const [items, setItems]         = useState([]);
  const [category, setCategory]   = useState('all');
  const [source, setSource]       = useState('all');
  const [loading, setLoading]     = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    client.get('/api/stats').then(r => setStats(r.data)).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    const params = { limit: 100, offset: 0 };
    if (category !== 'all') params.category = category;
    if (source !== 'all')   params.source_type = source;
    client.get('/api/feed', { params })
      .then(r => setItems(r.data.items || []))
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, [category, source]);

  function handleTrigger(src) {
    client.post(`/api/runs/trigger?source=${src}`)
      .then(() => alert(`${src} collection triggered!`))
      .catch(() => alert('Failed to trigger collection'));
  }

  const isScholar = source === 'scholar_scrape';
  const yearGroups = isScholar ? groupByYear(items) : null;

  return (
    <div className="page">
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Live faculty activity feed — UB CSE Department</p>
      </div>

      {/* Stats row */}
      <div className="stats-row">
        <StatCard label="Items this week"   value={stats?.items_this_week}   sub="non-duplicate articles" />
        <StatCard label="Faculty mentioned" value={stats?.faculty_mentioned} sub="unique this week" />
        <StatCard label="Sources active"    value={stats?.sources_active}    sub="collectors running" />
        <StatCard label="Pending review"    value={stats?.pending_review}    sub="high-relevance drafts" />
      </div>

      <div className="dashboard-body">
        {/* Left: feed */}
        <div className="feed-col">

          {/* Source toggle */}
          <div className="filter-bar">
            {SOURCES.map(s => (
              <button
                key={s.value}
                className={`filter-btn ${source === s.value ? 'active' : ''}`}
                onClick={() => setSource(s.value)}
              >
                {s.label}
              </button>
            ))}
          </div>

          {/* Category filter */}
          <div className="filter-bar filter-bar-secondary">
            {CATEGORIES.map(cat => (
              <button
                key={cat}
                className={`filter-btn filter-btn-sm ${category === cat ? 'active' : ''}`}
                onClick={() => setCategory(cat)}
              >
                {cat.charAt(0).toUpperCase() + cat.slice(1)}
              </button>
            ))}
          </div>

          {loading ? (
            <div className="feed-loading">Loading...</div>
          ) : items.length === 0 ? (
            <div className="feed-empty">
              No items yet. Trigger a collection to get started.
            </div>
          ) : isScholar ? (
            // Scholar: grouped by year
            yearGroups.map(([year, group]) => (
              <div key={year} className="year-group">
                <div className="year-group-header">{year} <span className="year-group-count">({group.length})</span></div>
                <div className="feed-list">
                  {group.map(item => <FeedItem key={item.id} item={item} />)}
                </div>
              </div>
            ))
          ) : (
            <div className="feed-list">
              {items.map(item => <FeedItem key={item.id} item={item} />)}
            </div>
          )}
        </div>

        {/* Right sidebar */}
        <div className="sidebar-col">
          <div className="card sidebar-card">
            <div className="sidebar-title">Manual Trigger</div>
            <button
              className="btn btn-primary sidebar-btn"
              onClick={() => handleTrigger('ubnow_rss')}
            >
              Run UB Now RSS
            </button>
            <button
              className="btn btn-secondary sidebar-btn"
              onClick={() => handleTrigger('google_scholar')}
            >
              Run Google Scholar
            </button>
          </div>

          <div className="card sidebar-card">
            <div className="sidebar-title">Quick Links</div>
            <button
              className="btn btn-secondary sidebar-btn"
              onClick={() => navigate('/digest')}
            >
              Review Digest
            </button>
            <button
              className="btn btn-secondary sidebar-btn"
              onClick={() => navigate('/sources')}
            >
              Source Health
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
