import React, { useEffect, useState } from 'react';
import client from '../api/client';
import FacultyCard from '../components/FacultyCard';
import './Faculty.css';

const EMPTY_FORM = { name: '', email: '', scholar_id: '', area: '', profile_url: '' };

export default function Faculty() {
  const [faculty, setFaculty]   = useState([]);
  const [search, setSearch]     = useState('');
  const [showForm, setShowForm] = useState(false);
  const [form, setForm]         = useState(EMPTY_FORM);
  const [editing, setEditing]   = useState(null);
  const [saving, setSaving]     = useState(false);

  function load() {
    client.get('/api/faculty').then(r => setFaculty(r.data)).catch(() => {});
  }

  useEffect(() => { load(); }, []);

  const filtered = faculty.filter(f =>
    f.name.toLowerCase().includes(search.toLowerCase()) ||
    (f.area || '').toLowerCase().includes(search.toLowerCase())
  );

  function openAdd() {
    setEditing(null);
    setForm(EMPTY_FORM);
    setShowForm(true);
  }

  function openEdit(f) {
    setEditing(f.id);
    setForm({
      name:        f.name        || '',
      email:       f.email       || '',
      scholar_id:  f.scholar_id  || '',
      area:        f.area        || '',
      profile_url: f.profile_url || '',
    });
    setShowForm(true);
  }

  function handleChange(e) {
    setForm(prev => ({ ...prev, [e.target.name]: e.target.value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    if (!form.name.trim()) return;
    setSaving(true);
    try {
      if (editing) {
        await client.put(`/api/faculty/${editing}`, form);
      } else {
        await client.post('/api/faculty', form);
      }
      setShowForm(false);
      load();
    } catch {
      alert('Failed to save faculty member');
    } finally {
      setSaving(false);
    }
  }

  async function handleDeactivate(id) {
    if (!window.confirm('Remove this faculty member?')) return;
    await client.delete(`/api/faculty/${id}`);
    load();
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1>Faculty</h1>
        <p>Manage the faculty roster tracked by CSE Pulse</p>
      </div>

      <div className="faculty-toolbar">
        <input
          type="text"
          placeholder="Search by name or area..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          className="faculty-search"
        />
        <button className="btn btn-primary" onClick={openAdd}>
          + Add Faculty
        </button>
      </div>

      {showForm && (
        <form className="card faculty-form" onSubmit={handleSubmit}>
          <div className="faculty-form-title">
            {editing ? 'Edit Faculty Member' : 'Add Faculty Member'}
          </div>
          <div className="faculty-form-grid">
            <div className="form-group">
              <label>Name *</label>
              <input name="name" value={form.name} onChange={handleChange} required />
            </div>
            <div className="form-group">
              <label>Email</label>
              <input name="email" type="email" value={form.email} onChange={handleChange} />
            </div>
            <div className="form-group">
              <label>Research Area</label>
              <input name="area" value={form.area} onChange={handleChange} />
            </div>
            <div className="form-group">
              <label>Google Scholar ID</label>
              <input name="scholar_id" value={form.scholar_id} onChange={handleChange} placeholder="e.g. ABC123XYZ" />
            </div>
            <div className="form-group form-group-full">
              <label>Profile URL</label>
              <input name="profile_url" value={form.profile_url} onChange={handleChange} placeholder="https://..." />
            </div>
          </div>
          <div className="faculty-form-actions">
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? 'Saving...' : (editing ? 'Update' : 'Add')}
            </button>
            <button type="button" className="btn btn-secondary" onClick={() => setShowForm(false)}>
              Cancel
            </button>
          </div>
        </form>
      )}

      <div className="faculty-grid">
        {filtered.length === 0 ? (
          <div className="faculty-empty">
            {search ? 'No faculty match your search.' : 'No faculty yet. Add one above.'}
          </div>
        ) : (
          filtered.map(f => (
            <div key={f.id} className="faculty-card-wrapper">
              <FacultyCard faculty={f} onEdit={openEdit} />
              <button
                className="btn btn-danger faculty-remove-btn"
                onClick={() => handleDeactivate(f.id)}
              >
                Remove
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
