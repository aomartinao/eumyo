const filters = ["Hackathons", "Mentoring", "Grants", "Courses", "Conferences", "Ages 16-26", "Remote"];

export default function HomePage() {
  return (
    <main className="shell">
      <header className="hero">
        <p className="eyebrow">EUMYO</p>
        <h1>Opportunity Landscape Map for Young People in Europe</h1>
        <p className="lead">
          Discover STEM, innovation, and entrepreneurship opportunities with fast filtering by type, place, eligibility,
          and timeline.
        </p>
      </header>

      <section className="filters" aria-label="Opportunity filters">
        {filters.map((filter) => (
          <button key={filter} className="chip" type="button">
            {filter}
          </button>
        ))}
      </section>

      <section className="grid">
        <article className="panel map-panel" aria-label="Map preview">
          <div className="map-canvas">
            <div className="pulse p1" />
            <div className="pulse p2" />
            <div className="pulse p3" />
            <div className="pulse p4" />
          </div>
          <p className="caption">Interactive map canvas placeholder (Mapbox/Leaflet integration in next step).</p>
        </article>

        <aside className="panel list-panel" aria-label="Opportunity list preview">
          <h2>Live Opportunity Stream</h2>
          <ul>
            <li>
              <strong>European Youth Tech Hack 2026</strong>
              <span>Berlin, Germany</span>
            </li>
            <li>
              <strong>STEM Innovators Mentoring Cohort</strong>
              <span>Prague, Czechia</span>
            </li>
            <li>
              <strong>Climate Founders Seed Grant</strong>
              <span>Remote, Europe-wide</span>
            </li>
          </ul>
        </aside>
      </section>
    </main>
  );
}
