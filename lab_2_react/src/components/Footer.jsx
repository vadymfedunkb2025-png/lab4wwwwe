import { useEffect, useState } from 'react';

export default function Footer() {
  const [sysInfo, setSysInfo] = useState('');

  useEffect(() => {
    const info = `${navigator.userAgent} (${navigator.platform || 'Unknown OS'})`;
    localStorage.setItem('system_info', info);
    setSysInfo(localStorage.getItem('system_info') || info);
  }, []);

  return (
    <footer className="card footer-card">
      <p>© 2026 Федунь Вадим. Лабораторна робота №4 (Варіант 22).</p>
      {sysInfo && (
        <div className="sys-info">
          <b>System Info:</b> {sysInfo}
        </div>
      )}
    </footer>
  );
}