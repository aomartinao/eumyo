"use client";

import { useMemo, useState } from "react";

type Marker = {
  id: string;
  title: string;
  location: string;
  type: string;
  x: number;
  y: number;
};

const allMarkers: Marker[] = [
  { id: "opp-001", title: "European Youth Tech Hack 2026", location: "Berlin, Germany", type: "Hackathons", x: 42, y: 38 },
  { id: "opp-002", title: "STEM Innovators Mentoring Cohort", location: "Prague, Czechia", type: "Mentoring", x: 50, y: 44 },
  { id: "opp-003", title: "Climate Founders Seed Grant", location: "Remote, Europe-wide", type: "Grants", x: 58, y: 34 },
  { id: "opp-004", title: "Founders Product Sprint", location: "Amsterdam, Netherlands", type: "Courses", x: 34, y: 31 }
];

const filters = ["All", "Hackathons", "Mentoring", "Grants", "Courses"];

export default function HomePage() {
  const [activeFilter, setActiveFilter] = useState<string>("All");
  const [selectedId, setSelectedId] = useState<string>(allMarkers[0].id);

  const visibleMarkers = useMemo(() => {
    if (activeFilter === "All") {
      return allMarkers;
    }
    return allMarkers.filter((marker) => marker.type === activeFilter);
  }, [activeFilter]);

  const selectedMarker = visibleMarkers.find((marker) => marker.id === selectedId) ?? visibleMarkers[0] ?? null;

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
          <button
            key={filter}
            className={`chip ${filter === activeFilter ? "chip-active" : ""}`}
            type="button"
            onClick={() => {
              setActiveFilter(filter);
              const firstVisible = (filter === "All" ? allMarkers : allMarkers.filter((item) => item.type === filter))[0];
              if (firstVisible) {
                setSelectedId(firstVisible.id);
              }
            }}
          >
            {filter}
          </button>
        ))}
      </section>

      <section className="grid">
        <article className="panel map-panel" aria-label="Interactive map preview">
          <div className="map-canvas" role="application" aria-label="Opportunity map">
            {visibleMarkers.map((marker) => (
              <button
                key={marker.id}
                type="button"
                className={`map-marker ${selectedMarker?.id === marker.id ? "map-marker-active" : ""}`}
                style={{ left: `${marker.x}%`, top: `${marker.y}%` }}
                onClick={() => setSelectedId(marker.id)}
                aria-label={`${marker.title} in ${marker.location}`}
              />
            ))}
          </div>
          <p className="caption">Marker map preview. Next step wires this to live API and real basemap tiles.</p>
        </article>

        <aside className="panel list-panel" aria-label="Opportunity details">
          <h2>Selected Opportunity</h2>
          {selectedMarker ? (
            <div className="selected-card">
              <strong>{selectedMarker.title}</strong>
              <span>{selectedMarker.location}</span>
              <em>{selectedMarker.type}</em>
            </div>
          ) : (
            <p>No opportunity matches this filter.</p>
          )}

          <h3>Visible Results</h3>
          <ul>
            {visibleMarkers.map((marker) => (
              <li key={marker.id}>
                <button type="button" className="list-row" onClick={() => setSelectedId(marker.id)}>
                  <strong>{marker.title}</strong>
                  <span>{marker.location}</span>
                </button>
              </li>
            ))}
          </ul>
        </aside>
      </section>
    </main>
  );
}
