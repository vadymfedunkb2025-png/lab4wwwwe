import { useEffect, useState } from 'react';

export default function ContactForm() {
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsOpen(true);
    }, 60000);

    return () => clearTimeout(timer);
  }, []);

  if (!isOpen) return null;

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <button onClick={() => setIsOpen(false)} className="close-btn">
          &times;
        </button>
        <h2>Зворотний зв'язок</h2>
        <form action="https://formspree.io/f/mvkajjgz" method="POST">
          <input type="text" name="name" placeholder="Ваше ім'я" required className="form-input" />
          <input type="email" name="email" placeholder="Ваш Email" required className="form-input" />
          <input type="tel" name="phone" placeholder="Ваш номер телефону" required className="form-input" />
          <textarea name="message" placeholder="Ваше повідомлення" rows="4" required className="form-input"></textarea>
          <button type="submit" className="submit-btn">Надіслати</button>
        </form>
      </div>
    </div>
  );
}