import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import client from '../api/client';
import './ArticleDetail.css';

function fmt(dateStr) {
  if (!dateStr) return '—';
  return new Date(dateStr).toLocaleString();
}

export default function ArticleDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    client.get(`/api/articles/${id}`)
      .then(r => setArticle(r.data))
      .catch(() => setArticle(null))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="page"><div className="detail-loading">Loading...</div></div>;
  if (!article) return (
    <div className="page">
      <div className="detail-loading">Article not found.</div>
      <button className="btn btn-secondary" onClick={() => navigate('/')}>Back</button>
    </div>
  );

  const faculty = article.article_faculty || [];

  return (
    <div className="page">
      <button className="btn btn-secondary detail-back" onClick={() => navigate(-1)}>
        ← Back
      </button>

      {/* Source header */}
      <div className="detail-source-header">
        {article.source_favicon_url && (
          <img
            src={article.source_favicon_url}
            alt=""
            className="detail-favicon"
            onError={e => { e.target.style.display = 'none'; }}
          />
        )}
        <span className="detail-source-name">{article.source_name}</span>
        {article.source_url && (
          <a href={article.source_url} target="_blank" rel="noreferrer" className="detail-source-link">
            View original
          </a>
        )}
      </div>

      {/* Title */}
      <h1 className="detail-title">{article.title}</h1>

      {/* Tags row */}
      <div className="detail-tags">
        {article.ai_category && (
          <span className={`tag tag-${article.ai_category}`}>{article.ai_category}</span>
        )}
        {faculty.map(f => (
          <span key={f.faculty_id} className="faculty-pill">
            {f.faculty?.name || `Faculty #${f.faculty_id}`}
          </span>
        ))}
        {article.ai_relevance && (
          <span className="detail-relevance">Relevance: {article.ai_relevance}/10</span>
        )}
        {article.is_duplicate && (
          <span className="tag tag-other">Duplicate</span>
        )}
      </div>

      {/* AI summary */}
      {article.ai_summary && (
        <div className="detail-ai-summary">
          <div className="detail-section-title">AI Summary</div>
          <p>{article.ai_summary}</p>
        </div>
      )}

      {/* Metadata grid */}
      <div className="detail-meta-grid">
        {[
          ['Source',         article.source_name],
          ['Domain',         article.source_domain],
          ['Author',         article.original_author],
          ['Published',      fmt(article.original_published_at)],
          ['Collected',      fmt(article.collected_at)],
          ['Run ID',         article.run_id],
          ['Collector',      article.collector_version],
          ['Duplicate of',   article.duplicate_of_id || '—'],
        ].map(([k, v]) => (
          <div key={k} className="meta-row">
            <span className="meta-key">{k}</span>
            <span className="meta-val">{v || '—'}</span>
          </div>
        ))}
      </div>

      {/* LinkedIn draft */}
      {article.ai_linkedin_draft && (
        <div className="detail-linkedin">
          <div className="detail-section-title">LinkedIn Draft</div>
          <p>{article.ai_linkedin_draft}</p>
          <div className="detail-linkedin-actions">
            <button className="btn btn-primary" onClick={() => {
              navigator.clipboard.writeText(article.ai_linkedin_draft);
              alert('Copied to clipboard!');
            }}>
              Copy Draft
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
