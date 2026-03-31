import React from 'react';
import { useNavigate } from 'react-router-dom';
import './FeedItem.css';

function timeAgo(dateStr) {
  if (!dateStr) return '';
  const diff = (Date.now() - new Date(dateStr)) / 1000;
  if (diff < 3600)  return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

export default function FeedItem({ item }) {
  const navigate = useNavigate();
  const faculty = item.article_faculty || [];

  return (
    <div className="feed-item" onClick={() => navigate(`/articles/${item.id}`)}>
      <div className="feed-item-header">
        {item.source_favicon_url && (
          <img
            className="feed-favicon"
            src={item.source_favicon_url}
            alt=""
            onError={e => { e.target.style.display = 'none'; }}
          />
        )}
        <span className="feed-source">{item.source_name}</span>
        <span className="feed-dot">·</span>
        <span className="feed-time">{timeAgo(item.collected_at)}</span>
        {item.ai_category && (
          <span className={`tag tag-${item.ai_category} feed-tag`}>
            {item.ai_category}
          </span>
        )}
        {item.ai_relevance && (
          <span className="feed-relevance">{item.ai_relevance}/10</span>
        )}
      </div>

      <div className="feed-title">{item.title}</div>

      {item.ai_summary && (
        <div className="feed-summary">{item.ai_summary}</div>
      )}

      {faculty.length > 0 && (
        <div className="feed-faculty">
          {faculty.map(f => (
            <span
              key={f.faculty_id}
              className="faculty-pill faculty-pill-link"
              onClick={e => { e.stopPropagation(); navigate(`/faculty/${f.faculty_id}`); }}
            >
              {f.faculty?.name || `Faculty #${f.faculty_id}`}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
