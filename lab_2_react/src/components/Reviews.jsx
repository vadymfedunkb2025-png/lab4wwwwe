import { useEffect, useState } from 'react';

export default function Reviews({ variant = 22 }) {
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    fetch(`https://jsonplaceholder.typicode.com/posts/${variant}/comments`)
      .then((res) => {
        if (!res.ok) throw new Error('Network error');
        return res.json();
      })
      .then((data) => {
        setComments(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error(err);
        setError(true);
        setLoading(false);
      });
  }, [variant]);

  return (
    <section className="card">
      <h2>Відгуки роботодавців (Comments)</h2>
      {loading && <p>Завантаження коментарів...</p>}
      {error && <p style={{ color: '#ef4444' }}>Помилка завантаження коментарів.</p>}
      {!loading && !error && (
        <div>
          {comments.map((comment) => (
            <div key={comment.id} className="project-card">
              <h3>{comment.name}</h3>
              <small className="accent-text">{comment.email}</small>
              <p>{comment.body}</p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}