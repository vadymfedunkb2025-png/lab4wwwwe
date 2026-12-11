import { useEffect, useState } from 'react';
import Reviews from './components/Reviews';
import ContactForm from './components/ContactForm';
import Footer from './components/Footer';
import './App.css';

export default function App() {
  const [theme, setTheme] = useState('dark');

  useEffect(() => {
    const hours = new Date().getHours();
    if (hours >= 7 && hours < 21) {
      setTheme('light');
    } else {
      setTheme('dark');
    }
  }, []);

  useEffect(() => {
    document.body.className = theme;
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'light' ? 'dark' : 'light'));
  };

  return (
    <div className="container">
      <header className="card header-main">
        <div>
          <h1 className="title">Федунь Вадим12</h1>
          <p className="subtitle">Frontend Developer (React) / Cybersecurity Student</p>
          <p className="contact-info">
            Email: <a href="mailto:vadym.fedun.kb.2025@lpnu.ua">vadym.fedun.kb.2025@lpnu.ua</a> | 
            Тел: +380 97 123 45 67 | 
            GitHub: <a href="https://github.com/vadymfedunkb2025-png/laba4-web" target="_blank" rel="noreferrer">github.com/vadymfedunkb2025-png</a>
          </p>
        </div>
        <button onClick={toggleTheme} className="theme-btn">
          {theme === 'light' ? '🌙 Dark Mode' : '☀️ Light Mode'}
        </button>
      </header>

      <main style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <section className="card">
          <h2>Досвід роботи</h2>
          <div className="project-card">
            <h3>Junior Frontend Developer — IT Solutions</h3>
            <small className="accent-text">2025 – Дотепер</small>
            <p>Розробка семантичної розмітки, адаптивна верстка під мобільні пристрої, інтеграція REST API та робота з Git.</p>
          </div>
        </section>

        <section className="card">
          <h2>Освіта</h2>
          <div className="project-card">
            <h3>Бакалавр з кібербезпеки та захисту інформації</h3>
            <small className="accent-text">НУ «Львівська політехніка» (2025 – Дотепер)</small>
            <p>Кафедра «Захист інформації», група КБ-202.</p>
          </div>
        </section>

        <Reviews variant={22} />
      </main>

      <Footer />
      <ContactForm />
    </div>
  );
}