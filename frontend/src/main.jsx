import { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { ArrowDownRight, ArrowRight, ArrowUpRight, BarChart3, BookOpen,
  Check, ChevronDown, Compass, FileText, Layers3, Search, Sparkles, X } from 'lucide-react';
import './styles.css';

const emotions = { colere: 'Colère', degout: 'Dégoût', joie: 'Joie', neutre: 'Neutre', peur: 'Peur', surprise: 'Surprise', tristesse: 'Tristesse' };
const pages = { explorer: 'Explorer', assistant: 'Assistant', modeles: 'Résultats', activite: 'Tableau de bord' };
const toolNames = { plan: 'Planification', search_documents: 'Recherche documentaire', predict_emotion: 'Prédiction d’émotion', summarize_documents: 'Sélection des sources' };
const session = sessionStorage.getItem('sde-session') || crypto.randomUUID();
sessionStorage.setItem('sde-session', session);

async function api(path, payload, signal) {
  const result = await fetch(`/api/${path}`, { signal, ...(payload === undefined ? {} : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
  }) });
  if (!result.ok) {
    const body = await result.json().catch(() => null);
    throw new Error(typeof body?.detail === 'string' ? body.detail : 'Le service n’a pas pu répondre. Réessayez dans un instant.');
  }
  return result.json();
}

function useData(path) {
  const [state, setState] = useState({ data: null, error: '', loading: true });
  useEffect(() => {
    const controller = new AbortController();
    setState({ data: null, error: '', loading: true });
    api(path, undefined, controller.signal).then(data => setState({ data, error: '', loading: false })).catch(error => {
      if (!controller.signal.aborted) setState({ data: null, error: error.message, loading: false });
    });
    return () => controller.abort();
  }, [path]);
  return state;
}

const rate = (count, total) => total ? percentage(count / total) : '—';
const percentage = value => new Intl.NumberFormat('fr-FR', { style: 'percent', maximumFractionDigits: 2 }).format(value);
const quantity = value => new Intl.NumberFormat('fr-FR').format(value);

function Badge({ label }) {
  return label ? <span className={`emotion emotion-${label}`}><i aria-hidden="true" />{emotions[label]}</span> : null;
}

function Brand() {
  return <a className="brand" href="#explorer"><span className="brand-symbol"><Layers3 size={19} strokeWidth={2.15} /></span><span>Smart Document<span className="brand-accent"> Explorer</span></span></a>;
}

function PreviewArt() {
  return <div className="hero-art" aria-hidden="true">
    <div className="paper paper-back" />
    <div className="paper paper-front">
      <div className="paper-header"><span className="paper-icon"><FileText size={23} /></span><Badge label="peur" /></div>
      <div className="paper-quote">« Le silence de la forêt la nuit est peuplé de mille bruits imaginaires. »</div>
      <div className="paper-footer"><span>fe-train-08134</span></div>
    </div>
  </div>;
}

function Notice({ children, error = false, busy = false }) {
  return <div className={error ? 'notice error' : 'notice'} role={error ? 'alert' : 'status'}>
    {busy && <span className="spinner" aria-hidden="true" />}{children}
  </div>;
}

function ResultCard({ hit, index, onOpen }) {
  return <button className="result-card" onClick={() => onOpen(hit, index)}>
    <span className="result-top"><span className="result-icon"><FileText size={18} /></span><Badge label={hit.label} /></span>
    <span className="result-text">{hit.text}</span>
    <span className="result-meta"><span>{hit.id}</span><span className="result-link">Consulter <ArrowUpRight size={15} /></span></span>
  </button>;
}

function DocumentDialog({ document, close }) {
  const ref = useRef(null);
  useEffect(() => { ref.current.showModal(); ref.current.focus(); }, []);
  return <dialog ref={ref} tabIndex={-1} aria-labelledby="document-title" className="document-dialog" onCancel={event => { event.preventDefault(); close(); }} onClick={event => { if (event.target === ref.current) close(); }}>
    <div className="dialog-content">
      <button className="icon-button" aria-label="Fermer" onClick={close}><X size={21} /></button>
      <span className="eyebrow">Texte du corpus</span>
      <h2 id="document-title">{document.id}</h2>
      <p className="dialog-quote">{document.text}</p>
      <dl><div><dt>Étiquette d’origine</dt><dd><Badge label={document.label} /></dd></div>
      {document.cosine != null && <div><dt>Similarité cosinus</dt><dd>{document.cosine.toLocaleString('fr-FR', { maximumFractionDigits: 3 })}</dd></div>}</dl>
    </div>
  </dialog>;
}

function Explorer() {
  const example = useData('example');
  const [query, setQuery] = useState('');
  const [emotion, setEmotion] = useState('');
  const [limit, setLimit] = useState(6);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [selected, setSelected] = useState(null);
  const searchInput = useRef(null);
  const found = result || example.data;

  function focusSearch() {
    searchInput.current.focus({ preventScroll: true });
    searchInput.current.closest('section').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  async function submit(event) {
    event.preventDefault();
    if (busy) return;
    if (!query.trim() && !emotion) { setError('Saisissez un thème ou choisissez une émotion.'); return; }
    setBusy(true); setError('');
    try { setResult(await api('search', { session, query: query.trim(), emotion: emotion || null, limit })); }
    catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }

  function open(hit, index) {
    setSelected(hit);
    if (result?.operation) api('search/click', { session, operation: result.operation, rank: index + 1 }).catch(() => {});
  }

  return <>
    <section className="hero shell">
      <div className="hero-copy">
        <span className="eyebrow"><Compass size={16} /> Exploration documentaire</span>
        <h1>Explorez les textes.<br /><span>Suivez l’émotion.</span></h1>
        <p>Retrouvez les phrases qui parlent d’un sujet et explorez leur tonalité.</p>
        <button className="primary hero-button" onClick={focusSearch}>Explorer le corpus <ArrowDownRight size={18} /></button>
      </div>
      <PreviewArt />
    </section>
    <section className="shell find-section" aria-labelledby="find-title">
      <div className="section-heading"><h2 id="find-title">Rechercher dans le corpus</h2><span>9 798 textes indexés · 7 émotions</span></div>
      <form className="search-panel" onSubmit={submit}>
        <div className="search-line">
          <label className="search-input"><Search size={20} /><input ref={searchInput} value={query} onChange={event => setQuery(event.target.value)} maxLength={240} aria-label="Thème ou mots-clés" placeholder="Ex. un bruit inquiétant dans la nuit" /></label>
          <label className="select-limit"><select value={limit} onChange={event => setLimit(Number(event.target.value))} aria-label="Nombre de résultats">{[3, 6, 10, 20].map(n => <option key={n} value={n}>{n} résultats</option>)}</select><ChevronDown size={14} /></label>
          <button className="primary" disabled={busy}>{busy ? 'Recherche…' : 'Rechercher'}<ArrowRight size={17} /></button>
        </div>
        <div className="emotion-filters" role="group" aria-label="Filtrer par émotion">{[['', 'Toutes'], ...Object.entries(emotions)].map(([value, name]) => <button key={value} type="button" aria-pressed={emotion === value} className={emotion === value ? 'filter selected' : 'filter'} onClick={() => setEmotion(value)}>{name}</button>)}</div>
      </form>
      {error && <Notice error>{error}</Notice>}
    </section>
    <section className="shell examples" aria-labelledby="examples-title">
      <div className="section-heading"><h2 id="examples-title">{result ? `${result.hits.length} résultat${result.hits.length === 1 ? '' : 's'}` : 'Un exemple de recherche'}</h2>{found && <span>{found.query || 'Filtre seul'}{found.emotion ? ` · ${emotions[found.emotion]}` : ''}</span>}</div>
      {example.loading && !result && <Notice busy>Chargement de l’exemple…</Notice>}
      {example.error && !result && <Notice error>{example.error}</Notice>}
      {found && (found.hits.length ? <div className="results-grid">{found.hits.map((hit, index) => <ResultCard key={hit.id} hit={hit} index={index} onOpen={open} />)}</div> : <Notice>Aucun texte trouvé. Essayez des mots plus généraux ou changez le filtre.</Notice>)}
    </section>
    {selected && <DocumentDialog document={selected} close={() => setSelected(null)} />}
  </>;
}

function PageIntro({ icon: Icon, label, title, children }) {
  return <header className="page-intro shell"><span className="eyebrow"><Icon size={17} /> {label}</span><h1>{title}</h1><p>{children}</p></header>;
}

function Prediction({ data }) {
  return data?.label_predite ? <div className="prediction"><span>Émotion prédite</span><Badge label={data.label_predite} /></div> : <Notice>Le classifieur ne reconnaît pas assez de mots dans ce texte.</Notice>;
}

function Assistant() {
  const [mode, setMode] = useState('agent');
  const [input, setInput] = useState({ agent: 'Résume les textes exprimant la peur autour des bruits dans la nuit.', classify: '' });
  const [result, setResult] = useState({});
  const [pending, setPending] = useState('');
  const [error, setError] = useState({});
  const [feedback, setFeedback] = useState('');
  const current = result[mode];

  async function submit(event) {
    event.preventDefault();
    const value = input[mode].trim();
    if (!value || pending) return;
    const target = mode;
    setPending(target); setError(p => ({ ...p, [target]: '' }));
    setResult(p => ({ ...p, [target]: null }));
    try {
      const response = await api(target, target === 'agent' ? { session, request: value } : { text: value });
      setResult(p => ({ ...p, [target]: response }));
      if (target === 'agent') setFeedback('');
    } catch (failure) { setError(p => ({ ...p, [target]: failure.message })); }
    finally { setPending(''); }
  }

  async function vote(useful) {
    setFeedback('pending');
    try { await api('agent/feedback', { session, operation: current.operation, useful }); setFeedback('sent'); }
    catch { setFeedback('error'); }
  }

  return <>
    <PageIntro icon={Sparkles} label="Ollama · Qwen2.5" title="Assistant documentaire">Demandez une synthèse sourcée ou estimez l’émotion dominante d’un passage.</PageIntro>
    <section className="shell work-area">
      <div className="segments" role="group" aria-label="Mode de l’assistant"><button aria-pressed={mode === 'agent'} onClick={() => setMode('agent')}>Demande à l’agent</button><button aria-pressed={mode === 'classify'} onClick={() => setMode('classify')}>Classer un texte</button></div>
      <form className="surface assistant-form" onSubmit={submit}><label htmlFor="assistant-input">{mode === 'agent' ? 'Votre demande' : 'Texte à classer'}</label>
        <textarea id="assistant-input" maxLength={mode === 'agent' ? 700 : 1000} value={input[mode]} onChange={e => setInput({ ...input, [mode]: e.target.value })} placeholder={mode === 'agent' ? 'Quels textes parlent de réussir un examen ?' : 'Ce petit succès me réjouit.'} />
        <button className="primary" disabled={Boolean(pending) || !input[mode].trim()}>{mode === 'agent' ? 'Interroger l’agent' : 'Prédire l’émotion'}<ArrowRight size={18} /></button>
      </form>
      {pending === mode && <Notice busy>{mode === 'agent' ? 'L’agent examine votre demande. Le modèle local peut prendre quelques dizaines de secondes.' : 'Classification en cours.'}</Notice>}
      {error[mode] && <Notice error>{error[mode]}</Notice>}
      {current && (mode === 'classify' ? <Prediction data={current} /> : <div className="agent-output">
        {current.status === 'tool_error' && <Notice error>Un outil de l’agent est indisponible. Vérifiez qu’Ollama est actif ou relancez la demande.</Notice>}
        {current.status === 'clarify' && <Notice>Précisez le thème ou le passage à classer.</Notice>}
        {current.status === 'out' && <Notice>L’agent peut explorer les textes du corpus et classer leur tonalité.</Notice>}
        {['insufficient', 'partial'].includes(current.status) && <Notice>Les textes retrouvés ne suffisent pas pour répondre à l’ensemble de cette demande.</Notice>}
        {current.prediction && <Prediction data={current.prediction} />}
        {(current.sources.length > 0 || current.status === 'tool_error' && current.retrieved.length > 0) && <div className="sources"><h2>{current.sources.length ? 'Sources sélectionnées' : 'Textes retrouvés avant l’erreur'}</h2>{(current.sources.length ? current.sources : current.retrieved).map(s => <article className="surface source" key={s.id}><Badge label={s.label_corpus || s.label} /><p>{s.excerpt || s.text}</p><small>{s.id}</small></article>)}</div>}
        <details className="surface tool-trace"><summary>Outils appelés <span>{current.wall_seconds.toFixed(1)} s</span></summary><ul>{current.steps.length ? current.steps.map((step, i) => <li key={i}>{toolNames[step.tool]} <span>{step.status === 'error' ? 'Échec' : 'Terminé'}</span></li>) : <li>Aucun outil documentaire appelé.</li>}</ul></details>
        {feedback === 'sent' ? <p className="feedback"><Check size={16} /> Merci pour votre avis.</p> : <div className="feedback"><span>Cette réponse vous a-t-elle aidé ?</span><button className="quiet" disabled={feedback === 'pending'} onClick={() => vote(true)}>Utile</button><button className="quiet" disabled={feedback === 'pending'} onClick={() => vote(false)}>Peu utile</button>{feedback === 'error' && <span>Avis indisponible.</span>}</div>}
      </div>)}
    </section>
  </>;
}

function Metrics({ values }) {
  return <dl className="metric-grid">{values.map(([label, value]) => <div className="surface metric" key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>;
}

function Experiments() {
  const { data, error, loading } = useData('experiments');
  return <>
    <PageIntro icon={BookOpen} label="Étude expérimentale" title="Résultats des modèles">Consultez la comparaison des méthodes et la structure des groupes de textes.</PageIntro>
    <section className="shell work-area">
      {loading && <Notice busy>Chargement des résultats…</Notice>}{error && <Notice error>{error}</Notice>}
      {data && <>
        <Metrics values={[["Textes de validation", quantity(data.validation_rows)], ["F1 macro · TF-IDF + Naïve Bayes", percentage(data.classification[2].f1)], ["Silhouette maximale", data.clustering.best_silhouette.toLocaleString('fr-FR', { maximumFractionDigits: 4 })], ["Agent · grille de développement", `${data.agent.agent.successes}/${data.agent.agent.scenarios}`]]} />
        <div className="surface analysis-panel"><h2>Classification sur la validation</h2><div className="table-wrap"><table><thead><tr><th>Modèle</th><th>F1 macro</th><th>Exactitude</th></tr></thead><tbody>{data.classification.map(row => <tr key={row.name}><th scope="row">{row.name}</th><td>{percentage(row.f1)}</td><td>{percentage(row.accuracy)}</td></tr>)}</tbody></table></div></div>
        <div className="surface analysis-panel"><h2>Groupes de textes</h2><p>Projection des {quantity(data.clustering.sample_rows)} phrases d’entraînement utilisées pour comparer K-means et la CAH.</p><img src="/api/clustering-figure" alt="Projection PCA et répartition des émotions par groupe pour K-means et la CAH" loading="lazy" /></div>
      </>}
    </section>
  </>;
}

function Bars({ title, data, name }) {
  const max = Math.max(1, ...data.map(row => row.count));
  return <article className="surface chart"><h2>{title}</h2>{data.length ? <ul>{data.map(row => <li key={row.name || row.day}>
    <span>{name(row)}</span><div className="bar-track"><div style={{ width: `${100 * row.count / max}%` }} /></div><strong>{row.count}</strong>
  </li>)}</ul> : <p>Aucun événement dans cette vue.</p>}</article>;
}

function Analytics() {
  const [origin, setOrigin] = useState('local');
  const { data, error, loading } = useData(`analytics/${origin}`);
  return <>
    <PageIntro icon={BarChart3} label="Web Analytics" title="Tableau de bord">Suivez les recherches, les clics et les usages de l’agent.</PageIntro>
    <section className="shell work-area">
      <div className="segments" role="group" aria-label="Type de données"><button aria-pressed={origin === 'local'} onClick={() => setOrigin('local')}>Activité locale</button><button aria-pressed={origin === 'demo'} onClick={() => setOrigin('demo')}>Démonstration simulée</button></div>
      {origin === 'demo' ? <Notice>Les événements simulés illustrent le tableau de bord.</Notice> : <p className="privacy-copy">Le journal conserve des mesures et des identifiants aléatoires. Vos requêtes et textes saisis restent hors des statistiques.</p>}
      {loading && <Notice busy>Chargement des indicateurs…</Notice>}{error && <Notice error>{error}</Notice>}
      {data && <>
        {!data.sessions && <Notice>Aucun événement local. Lancez une recherche ou interrogez l’agent pour alimenter cette vue.</Notice>}
        <Metrics values={[["Recherches", quantity(data.searches)], ["Sans résultat", rate(data.empty_searches, data.searches)], ["Recherches avec clic", rate(data.searches_with_click, data.searches)], ["Sessions", quantity(data.sessions)]]} />
        <Metrics values={[["Demandes à l’agent", quantity(data.agent_runs)], ["Demandes abouties", rate(data.completed_runs, data.agent_runs)], ["Durée médiane", data.median_duration_ms == null ? '—' : `${(data.median_duration_ms / 1000).toLocaleString('fr-FR', { maximumFractionDigits: 1 })} s`], ["Avis utiles", rate(data.positive_feedback, data.feedback)]]} />
        <div className="chart-grid"><Bars title="Émotions filtrées" data={data.emotions} name={row => emotions[row.name]} /><Bars title="Outils sollicités" data={data.tools} name={row => toolNames[row.name]} /><Bars title="Recherches par jour · UTC" data={data.dates} name={row => row.day} /></div>
      </>}
    </section>
  </>;
}

function getPage() { const page = location.hash.slice(1); return Object.hasOwn(pages, page) ? page : 'explorer'; }

function App() {
  const [page, setPage] = useState(getPage);
  useEffect(() => {
    const onHash = () => { setPage(getPage()); window.scrollTo(0, 0); };
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, []);
  const View = { explorer: Explorer, assistant: Assistant, modeles: Experiments, activite: Analytics }[page];
  return <>
    <a className="skip-link" href="#content" onClick={event => { event.preventDefault(); document.getElementById('content').focus(); }}>Aller au contenu</a>
    <header className="site-header"><div className="shell nav"><Brand /><nav aria-label="Navigation principale">{Object.entries(pages).map(([key, title]) => <a href={`#${key}`} key={key} aria-current={page === key ? 'page' : undefined}>{title}</a>)}</nav></div></header>
    <main id="content" tabIndex={-1}><View /></main>
    <footer className="shell footer"><span>Smart Document Explorer</span><span>Projet NLP et Web Analytics · IRISI 3</span></footer>
  </>;
}

createRoot(document.getElementById('root')).render(<App />);
