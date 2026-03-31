import React from 'react';
import { NavLink } from 'react-router-dom';
import './Navbar.css';

const links = [
  { to: '/',        label: 'Dashboard' },
  { to: '/faculty', label: 'Faculty'   },
  { to: '/digest',  label: 'Digest'    },
  { to: '/sources', label: 'Sources'   },
];

export default function Navbar() {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <span className="navbar-logo">&#9711;</span>
        <span className="navbar-title">CSE Pulse</span>
        <span className="navbar-subtitle">UB CSE Faculty Monitor</span>
      </div>
      <ul className="navbar-links">
        {links.map(({ to, label }) => (
          <li key={to}>
            <NavLink
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                'navbar-link' + (isActive ? ' active' : '')
              }
            >
              {label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}
