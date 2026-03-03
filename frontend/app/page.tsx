"use client";

import { useEffect, useMemo, useState } from "react";

type Opportunity = {
  id: string;
  title: string;
  summary: string;
  source_url: string;
  opportunity_type: string;
  country_code: string;
  city: string | null;
  min_age: number | null;
  max_age: number | null;
  deadline_at: string | null;
  quality_score: number;
};

type OpportunityListResponse = {
  items: Opportunity[];
  total: number;
  limit: number;
  offset: number;
};

type OpportunityFiltersResponse = {
  types: string[];
  countries: string[];
};

type Marker = {
  id: string;
  title: string;
  location: string;
  type: string;
  x: number;
  y: number;
};

const COUNTRY_MARKER_POINTS: Record<string, { x: number; y: number }> = {
  DE: { x: 44, y: 34 },
  CZ: { x: 49, y: 39 },
  NL: { x: 38, y: 29 },
  FR: { x: 34, y: 44 },
  ES: { x: 28, y: 62 },
  IT: { x: 47, y: 58 },
  PL: { x: 55, y: 33 },
  BE: { x: 37, y: 32 },
  AT: { x: 48, y: 42 },
  SK: { x: 52, y: 40 },
  HU: { x: 54, y: 45 },
};

const COUNTRY_LABELS: Record<string, string> = {
  DE: "Germany",
  CZ: "Czechia",
  NL: "Netherlands",
  FR: "France",
  ES: "Spain",
  IT: "Italy",
  PL: "Poland",
  BE: "Belgium",
  AT: "Austria",
  SK: "Slovakia",
  HU: "Hungary",
};

function typeLabel(value: string): string {
  return value
    .split("_")
    .join(" ")
    .split(" ")
    .filter((part) => part.length > 0)
    .map((part) => part[0].toUpperCase() + part.slice(1))
    .join(" ");
}

function locationLabel(item: Opportunity): string {
  const country = COUNTRY_LABELS[item.country_code] ?? item.country_code;
  if (item.city && item.city.trim().length > 0) {
    return `${item.city}, ${country}`;
  }
  return country;
}

function markerPosition(countryCode: string, index: number): { x: number; y: number } {
  const known = COUNTRY_MARKER_POINTS[countryCode];
  if (known) {
    return known;
  }
  return {
    x: 30 + ((index * 7) % 40),
    y: 26 + ((index * 5) % 36),
  };
}

export default function HomePage() {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [query, setQuery] = useState<string>("");
  const [typeFilter, setTypeFilter] = useState<string>("all");
  const [countryFilter, setCountryFilter] = useState<string>("all");
  const [minAge, setMinAge] = useState<string>("");
  const [maxAge, setMaxAge] = useState<string>("");
  const [availableTypes, setAvailableTypes] = useState<string[]>([]);
  const [availableCountries, setAvailableCountries] = useState<string[]>([]);
  const [items, setItems] = useState<Opportunity[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const loadFilters = async () => {
      try {
        const response = await fetch("/api/opportunity-filters", { cache: "no-store" });
        if (!response.ok) {
          throw new Error(`Unable to load filters (${response.status})`);
        }
        const payload = (await response.json()) as OpportunityFiltersResponse;
        if (!active) {
          return;
        }
        setAvailableTypes(payload.types);
        setAvailableCountries(payload.countries);
      } catch {
        if (!active) {
          return;
        }
        setAvailableTypes([]);
        setAvailableCountries([]);
      }
    };
    void loadFilters();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;
    const loadItems = async () => {
      setIsLoading(true);
      setError(null);

      const params = new URLSearchParams();
      params.set("limit", "200");
      if (typeFilter !== "all") {
        params.set("type", typeFilter);
      }
      if (countryFilter !== "all") {
        params.set("country", countryFilter);
      }
      if (minAge.length > 0) {
        params.set("min_age", minAge);
      }
      if (maxAge.length > 0) {
        params.set("max_age", maxAge);
      }

      try {
        const response = await fetch(`/api/opportunities?${params.toString()}`, { cache: "no-store" });
        if (!response.ok) {
          throw new Error(`Unable to load opportunities (${response.status})`);
        }
        const payload = (await response.json()) as OpportunityListResponse;

        const needle = query.trim().toLowerCase();
        const filteredItems =
          needle.length === 0
            ? payload.items
            : payload.items.filter(
                (item) =>
                  item.title.toLowerCase().includes(needle) || item.summary.toLowerCase().includes(needle),
              );

        if (!active) {
          return;
        }
        setItems(filteredItems);
        setTotal(needle.length === 0 ? payload.total : filteredItems.length);
      } catch (loadError) {
        if (!active) {
          return;
        }
        setItems([]);
        setTotal(0);
        setError(loadError instanceof Error ? loadError.message : "Failed to load opportunities");
      } finally {
        if (active) {
          setIsLoading(false);
        }
      }
    };

    void loadItems();
    return () => {
      active = false;
    };
  }, [countryFilter, maxAge, minAge, query, typeFilter]);

  useEffect(() => {
    if (items.length === 0) {
      setSelectedId(null);
      return;
    }
    if (!selectedId || !items.some((item) => item.id === selectedId)) {
      setSelectedId(items[0].id);
    }
  }, [items, selectedId]);

  const visibleMarkers = useMemo<Marker[]>(
    () =>
      items.map((item, index) => {
        const position = markerPosition(item.country_code, index);
        return {
          id: item.id,
          title: item.title,
          location: locationLabel(item),
          type: typeLabel(item.opportunity_type),
          x: position.x,
          y: position.y,
        };
      }),
    [items],
  );

  const selectedMarker = visibleMarkers.find((marker) => marker.id === selectedId) ?? visibleMarkers[0] ?? null;
  const selectedItem = items.find((item) => item.id === selectedId) ?? null;

  return (
    <main className="shell">
      <header className="hero">
        <p className="eyebrow">EUMYO</p>
        <h1>Opportunity Landscape Map for Young People in Europe</h1>
        <p className="lead">
          Discover STEM, innovation, and entrepreneurship opportunities with fast filtering by type, place, eligibility,
          and timeline.
        </p>
        <a className="mvp-link" href="/mvp-test">
          Open MVP Test Console
        </a>
      </header>

      <section className="filters" aria-label="Opportunity filters">
        <input
          className="input"
          type="search"
          placeholder="Search title or summary"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <select className="input" value={typeFilter} onChange={(event) => setTypeFilter(event.target.value)}>
          <option value="all">All Types</option>
          {availableTypes.map((type) => (
            <option key={type} value={type}>
              {typeLabel(type)}
            </option>
          ))}
        </select>
        <select className="input" value={countryFilter} onChange={(event) => setCountryFilter(event.target.value)}>
          <option value="all">All Countries</option>
          {availableCountries.map((country) => (
            <option key={country} value={country}>
              {COUNTRY_LABELS[country] ?? country}
            </option>
          ))}
        </select>
        <input
          className="input input-small"
          type="number"
          min={0}
          max={120}
          placeholder="Min age"
          value={minAge}
          onChange={(event) => setMinAge(event.target.value)}
        />
        <input
          className="input input-small"
          type="number"
          min={0}
          max={120}
          placeholder="Max age"
          value={maxAge}
          onChange={(event) => setMaxAge(event.target.value)}
        />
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
          <p className="caption">
            Live API markers ({visibleMarkers.length} shown, {total} total for current filters).
          </p>
        </article>

        <aside className="panel list-panel" aria-label="Opportunity details">
          <h2>Selected Opportunity</h2>
          {selectedMarker ? (
            <div className="selected-card">
              <strong>{selectedMarker.title}</strong>
              <span>{selectedMarker.location}</span>
              <em>{selectedMarker.type}</em>
              {selectedItem?.deadline_at ? <small>Deadline: {selectedItem.deadline_at.slice(0, 10)}</small> : null}
            </div>
          ) : (
            <p>No opportunity matches this filter.</p>
          )}

          {isLoading ? <p className="status">Loading opportunities...</p> : null}
          {error ? <p className="status status-error">{error}</p> : null}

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
