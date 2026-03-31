import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import client from '../api/client';
import FeedItem from '../components/FeedItem';
import './FacultyDetail.css';

const TABS = ['Papers', 'News & Activity'];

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

export default function FacultyDetail() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [faculty, setFaculty]   = useState(null);
  const [articles, setArticles] = useState([]);
  const [loading, setLoading]   = useState(true);
  const [tab, setTab]           = useState('Papers');

  useEffect(() => {
    Promise.all([
      client.get(`/api/faculty/${id}`),
      client.get('/api/feed', { params: { faculty_id: id, limit: 100 } }),
    ])
      .then(([fRes, aRes]) => {
        setFaculty(fRes.data);
        setArticles(aRes.data.items || []);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="page"><div className="fd-loading">Loading...</div></div>;
  if (!faculty) return (
    <div className="page">
      <div className="fd-loading">Faculty not found.</div>
      <button className="btn btn-secondary" onClick={() => navigate('/faculty')}>Back</button>
    </div>
  );

  const papers  = articles.filter(a => a.source_type === 'scholar_scrape');
  const news    = articles.filter(a => a.source_type !== 'scholar_scrape');
  const current = tab === 'Papers' ? papers : news;
  const yearGroups = tab === 'Papers' ? groupByYear(papers) : null;

  const latestDate = articles.length
    ? articles.reduce((a, b) =>
        (a.collected_at > b.collected_at ? a : b)).collected_at
    : null;

  return (
    <div className="page">
      <button className="btn btn-secondary fd-back" onClick={() => navigate(-1)}>
        ← Back
      </button>

      {/* Header */}
      <div className="fd-header">
        <div className="fd-avatar">
          {faculty.name.split(' ').filter(Boolean).map(w => w[0]).slice(0, 2).join('').toUpperCase()}
        </div>
        <div className="fd-info">
          <h1 className="fd-name">{faculty.name}</h1>
          {faculty.title && <div className="fd-title">{faculty.title}</div>}
          {faculty.area  && <div className="fd-area">{faculty.area}</div>}
          <div className="fd-links">
            {faculty.email       && <a href={`mailto:${faculty.email}`}>{faculty.email}</a>}
            {faculty.profile_url && <a href={faculty.profile_url} target="_blank" rel="noreferrer">UB Profile</a>}
            {faculty.website     && <a href={faculty.website}     target="_blank" rel="noreferrer">Website</a>}
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="fd-stats">
        <div className="fd-stat">
          <span className="fd-stat-val">{articles.length}</span>
          <span className="fd-stat-label">Total Items</span>
        </div>
        <div className="fd-stat">
          <span className="fd-stat-val">{papers.length}</span>
          <span className="fd-stat-label">Publications</span>
        </div>
        <div className="fd-stat">
          <span className="fd-stat-val">{news.length}</span>
          <span className="fd-stat-label">News</span>
        </div>
        <div className="fd-stat">
          <span className="fd-stat-val">
            {latestDate ? new Date(latestDate).toLocaleDateString() : '—'}
          </span>
          <span className="fd-stat-label">Latest Activity</span>
        </div>
      </div>

      {/* Tabs */}
      <div className="fd-tabs">
        {TABS.map(t => (
          <button
            key={t}
            className={`fd-tab ${tab === t ? 'active' : ''}`}
            onClick={() => setTab(t)}
          >
            {t}
            <span className="fd-tab-count">
              {t === 'Papers' ? papers.length : news.length}
            </span>
          </button>
        ))}
      </div>

      {/* Content */}
      {current.length === 0 ? (
        <div className="fd-empty">No {tab.toLowerCase()} found for this faculty member.</div>
      ) : tab === 'Papers' ? (
        yearGroups.map(([year, group]) => (
          <div key={year} className="fd-year-group">
            <div className="fd-year-header">
              {year} <span className="fd-year-count">({group.length})</span>
            </div>
            <div className="fd-list">
              {group.map(item => {
                const coauthors = (item.article_faculty || [])
                  .filter(f => f.faculty_id !== id && f.faculty?.name);
                return (
                  <div key={item.id}>
                    <FeedItem item={item} />
                    {coauthors.length > 0 && (
                      <div className="fd-coauthor-tag">
                        Co-authored with UB faculty:&nbsp;
                        {coauthors.map((f, i) => (
                          <span
                            key={f.faculty_id}
                            className="fd-coauthor-name"
                            onClick={() => navigate(`/faculty/${f.faculty_id}`)}
                          >
                            {f.faculty.name}{i < coauthors.length - 1 ? ', ' : ''}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        ))
      ) : (
        <div className="fd-list">
          {current.map(item => <FeedItem key={item.id} item={item} />)}
        </div>
      )}
    </div>
  );
}
