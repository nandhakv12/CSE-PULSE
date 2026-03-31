import React from 'react';
import { useNavigate } from 'react-router-dom';
import './FacultyCard.css';

function initials(name) {
  return name
    .split(' ')
    .filter(Boolean)
    .map(w => w[0].toUpperCase())
    .slice(0, 2)
    .join('');
}

export default function FacultyCard({ faculty, onEdit }) {
  const navigate = useNavigate();
  return (
    <div className="faculty-card" onClick={() => navigate(`/faculty/${faculty.id}`)} style={{ cursor: 'pointer' }}>
      <div className="faculty-avatar">{initials(faculty.name)}</div>
      <div className="faculty-info">
        <div className="faculty-name">{faculty.name}</div>
        {faculty.area && <div className="faculty-area">{faculty.area}</div>}
        {faculty.email && (
          <a className="faculty-email" href={`mailto:${faculty.email}`}>
            {faculty.email}
          </a>
        )}
        {faculty.profile_url && (
          <a
            className="faculty-profile-link"
            href={faculty.profile_url}
            target="_blank"
            rel="noreferrer"
          >
            View profile
          </a>
        )}
      </div>
      <div className="faculty-actions">
        {onEdit && (
          <button className="btn btn-secondary" onClick={() => onEdit(faculty)}>
            Edit
          </button>
        )}
      </div>
    </div>
  );
}
