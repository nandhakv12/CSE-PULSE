import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import client from '../api/client';
import './DigestReview.css';

const CATEGORY_ORDER = ['publication', 'grant', 'talk', 'award', 'news', 'student', 'other'];

export default function DigestReview() {
  const [items, setItems]       = useState([]);
  const [selected, setSelected] = useState(new Set());
  const [loading, setLoading]   = useState(true);
  const [sent, setSent]         = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    // Load high-relevance items (7+) that have LinkedIn drafts
    client.get('/api/feed', { params: { limit: 100 } })
      .then(r => {
        const high = (r.data.items || []).filter(
          i => i.ai_relevance >= 7 && i.ai_linkedin_draft
        );
        setItems(high);
        setSelected(new Set(high.map(i => i.id)));
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  function toggle(id) {
    setSelected(prev => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  }

  function toggleAll() {
    if (selected.size === items.length) {
      setSelected(new Set());
    } else {
      setSelected(new Set(items.map(i => i.id)));
    }
  }

  function handleSend() {
    const count = selected.size;
    if (count === 0) return alert('Select at least one item.');
    if (window.confirm(`Approve and mark ${count} item(s) as reviewed?`)) {
      setSent(true);
    }
  }

  // Group by category
  const byCategory = {};
  for (const cat of CATEGORY_ORDER) {
    const group = items.filter(i => i.ai_category === cat);
    if (group.length) byCategory[cat] = group;
  }

  const today = new Date().toLocaleDateString('en-US', {
    weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
  });

  if (loading) return <div className="page"><div className="digest-loading">Loading...</div></div>;

  return (
    <div className="page">
      <div className="digest-header">
        <div>
          <h1>Digest Review</h1>
          <p>{today} — {items.length} high-relevance item{items.length !== 1 ? 's' : ''}</p>
        </div>
        <div className="digest-header-actions">
          <button className="btn btn-secondary" onClick={toggleAll}>
            {selected.size === items.length ? 'Deselect all' : 'Select all'}
          </button>
          <button className="btn btn-primary" onClick={handleSend} disabled={selected.size === 0}>
            Approve {selected.size > 0 ? `(${selected.size})` : ''} & Send
          </button>
        </div>
      </div>

      {sent && (
        <div className="digest-banner">
          {selected.size} item(s) approved for digest. Ready to send to SEAS Comms.
        </div>
      )}

      {items.length === 0 ? (
        <div className="digest-empty">
          No high-relevance items with LinkedIn drafts yet.
          <button className="btn btn-secondary digest-back" onClick={() => navigate('/')}>
            Back to Dashboard
          </button>
        </div>
      ) : (
        Object.entries(byCategory).map(([cat, group]) => (
          <div key={cat} className="digest-section">
            <div className="digest-section-header">
              <span className={`tag tag-${cat}`}>{cat}</span>
              <span className="digest-section-count">{group.length} item{group.length !== 1 ? 's' : ''}</span>
            </div>
            <div className="digest-list">
              {group.map(item => (
                <div
                  key={item.id}
                  className={`digest-item ${selected.has(item.id) ? 'selected' : ''}`}
                >
                  <input
                    type="checkbox"
                    checked={selected.has(item.id)}
                    onChange={() => toggle(item.id)}
                    className="digest-checkbox"
                  />
                  <div className="digest-item-body">
                    <div className="digest-item-title"
                      onClick={() => navigate(`/articles/${item.id}`)}>
                      {item.title}
                    </div>
                    <div className="digest-item-meta">
                      <span>{item.source_name}</span>
                      <span>Relevance: {item.ai_relevance}/10</span>
                      {(item.article_faculty || []).map(f => (
                        <span key={f.faculty_id} className="faculty-pill">
                          {f.faculty?.name}
                        </span>
                      ))}
                    </div>
                    {item.ai_linkedin_draft && (
                      <div className="digest-draft">
                        <span className="digest-draft-label">Draft: </span>
                        {item.ai_linkedin_draft}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))
      )}
    </div>
  );
}
