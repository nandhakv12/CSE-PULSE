import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import Faculty from './pages/Faculty';
import FacultyDetail from './pages/FacultyDetail';
import ArticleDetail from './pages/ArticleDetail';
import DigestReview from './pages/DigestReview';
import Sources from './pages/Sources';
import './App.css';

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/"                element={<Dashboard />} />
        <Route path="/faculty"         element={<Faculty />} />
        <Route path="/faculty/:id"     element={<FacultyDetail />} />
        <Route path="/articles/:id"    element={<ArticleDetail />} />
        <Route path="/digest"          element={<DigestReview />} />
        <Route path="/sources"         element={<Sources />} />
      </Routes>
    </BrowserRouter>
  );
}
