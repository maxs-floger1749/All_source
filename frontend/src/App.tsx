import { useEffect, useState } from "react";

type Source = {
  id: string;
  title: string;
  uri?: string | null;
  kind: string;
  description?: string | null;
  status: string;
  created_at: string;
};

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export default function App() {
  const [sources, setSources] = useState<Source[]>([]);
  const [query, setQuery] = useState("");
  const [title, setTitle] = useState("");
  const [uri, setUri] = useState("");
  const [kind, setKind] = useState("open_web");
  const [error, setError] = useState("");

  async function load() {
    const response = await fetch(`${API}/api/v1/sources?q=${encodeURIComponent(query)}`);
    if (!response.ok) throw new Error("Не удалось загрузить реестр");
    setSources(await response.json());
  }

  useEffect(() => { load().catch((e) => setError(e.message)); }, [query]);

  async function addSource(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    try {
      const response = await fetch(`${API}/api/v1/sources`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, uri: uri || null, kind }),
      });
      if (!response.ok) throw new Error("Не удалось добавить источник");
      setTitle("");
      setUri("");
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Неизвестная ошибка");
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <div><span className="eyebrow">АНАЛИТИЧЕСКАЯ ПЛАТФОРМА</span><h1>All-Source <span>/ ЕИП</span></h1></div>
        <span className="status"><i /> Система готова</span>
      </header>
      <section className="intro">
        <div><p className="eyebrow">ЕДИНОЕ ИНФОРМАЦИОННОЕ ПРОСТРАНСТВО</p><h2>Реестр источников</h2>
          <p>Управление происхождением, описанием и статусом проверки материалов.</p></div>
        <div className="metric"><strong>{sources.length}</strong><span>записей в выборке</span></div>
      </section>
      <section className="panel">
        <div className="panel-head"><h3>Добавить источник</h3><span>Новая запись</span></div>
        <form onSubmit={addSource} className="source-form">
          <label>Название<input value={title} onChange={e => setTitle(e.target.value)} required minLength={2} placeholder="Название документа или набора данных" /></label>
          <label>Ссылка<input value={uri} onChange={e => setUri(e.target.value)} placeholder="https://…" /></label>
          <label>Тип<select value={kind} onChange={e => setKind(e.target.value)}>
            <option value="open_web">Открытый веб-источник</option><option value="document">Документ</option>
            <option value="public_dataset">Открытый набор данных</option><option value="authorized_archive">Разрешённый архив</option>
          </select></label>
          <button type="submit">Добавить запись</button>
        </form>
      </section>
      <section className="panel">
        <div className="panel-head"><h3>Каталог материалов</h3><input className="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="Поиск по названию и описанию…" /></div>
        {error && <p className="error">{error}</p>}
        {sources.length === 0 ? <div className="empty">Пока нет записей. Добавьте первый источник выше.</div> :
          <div className="table-wrap"><table><thead><tr><th>Название</th><th>Тип</th><th>Статус</th><th>Создан</th></tr></thead>
            <tbody>{sources.map(s => <tr key={s.id}><td><strong>{s.title}</strong>{s.uri && <a href={s.uri} target="_blank" rel="noreferrer">{s.uri}</a>}</td>
              <td>{s.kind}</td><td><span className="pill">{s.status}</span></td><td>{new Date(s.created_at).toLocaleString("ru-RU")}</td></tr>)}</tbody>
          </table></div>}
      </section>
      <footer>All-Source / ЕИП · начальная версия 0.1.0</footer>
    </main>
  );
}
