"use client";

import { useEffect, useMemo, useRef, useState } from "react";

declare global {
  interface Window {
    google?: any;
    __eumyoGoogleMapsLoading?: Promise<void>;
  }
}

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
  countryCode: string;
  x: number;
  y: number;
};

type Coordinates = {
  lat: number;
  lng: number;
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

const COUNTRY_COORDINATES: Record<string, Coordinates> = {
  DE: { lat: 52.52, lng: 13.405 },
  CZ: { lat: 50.0755, lng: 14.4378 },
  NL: { lat: 52.3676, lng: 4.9041 },
  FR: { lat: 48.8566, lng: 2.3522 },
  ES: { lat: 40.4168, lng: -3.7038 },
  IT: { lat: 41.9028, lng: 12.4964 },
  PL: { lat: 52.2297, lng: 21.0122 },
  BE: { lat: 50.8503, lng: 4.3517 },
  AT: { lat: 48.2082, lng: 16.3738 },
  SK: { lat: 48.1486, lng: 17.1077 },
  HU: { lat: 47.4979, lng: 19.0402 },
};

const GOOGLE_MAPS_API_KEY = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY ?? "";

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

function markerCoordinates(countryCode: string, index: number): Coordinates {
  const known = COUNTRY_COORDINATES[countryCode];
  if (known) {
    return known;
  }

  return {
    lat: 45 + ((index * 3.1) % 15),
    lng: 2 + ((index * 5.3) % 28),
  };
}

function loadGoogleMapsScript(apiKey: string): Promise<void> {
  if (typeof window === "undefined") {
    return Promise.reject(new Error("Google Maps can only load in browser"));
  }

  if (window.google?.maps) {
    return Promise.resolve();
  }

  if (window.__eumyoGoogleMapsLoading) {
    return window.__eumyoGoogleMapsLoading;
  }

  window.__eumyoGoogleMapsLoading = new Promise<void>((resolve, reject) => {
    const script = document.createElement("script");
    script.src = `https://maps.googleapis.com/maps/api/js?key=${apiKey}`;
    script.async = true;
    script.defer = true;
    script.onload = () => resolve();
    script.onerror = () => reject(new Error("Failed to load Google Maps script"));
    document.head.appendChild(script);
  });

  return window.__eumyoGoogleMapsLoading;
}

function HelpTip({ text }: { text: string }) {
  return (
    <span className="help-tip" tabIndex={0} aria-label={text}>
      ?
      <span className="help-tip-popover">{text}</span>
    </span>
  );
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
  const [googleMapsReady, setGoogleMapsReady] = useState<boolean>(false);
  const [googleMapsError, setGoogleMapsError] = useState<string | null>(null);
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const googleMapRef = useRef<any>(null);
  const googleMarkersRef = useRef<any[]>([]);

  const googleMapsEnabled = GOOGLE_MAPS_API_KEY.trim().length > 0;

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
    if (!googleMapsEnabled) {
      setGoogleMapsReady(false);
      setGoogleMapsError(null);
      return;
    }

    let active = true;
    void loadGoogleMapsScript(GOOGLE_MAPS_API_KEY)
      .then(() => {
        if (!active) {
          return;
        }
        setGoogleMapsReady(true);
        setGoogleMapsError(null);
      })
      .catch((loadError) => {
        if (!active) {
          return;
        }
        setGoogleMapsReady(false);
        setGoogleMapsError(loadError instanceof Error ? loadError.message : "Failed to load Google Maps");
      });

    return () => {
      active = false;
    };
  }, [googleMapsEnabled]);

  useEffect(() => {
    if (!googleMapsEnabled || !googleMapsReady || !mapContainerRef.current || googleMapRef.current) {
      return;
    }

    googleMapRef.current = new window.google.maps.Map(mapContainerRef.current, {
      center: { lat: 50.08, lng: 12.5 },
      zoom: 4,
      mapTypeControl: false,
      streetViewControl: false,
      fullscreenControl: true,
    });
  }, [googleMapsEnabled, googleMapsReady]);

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
          countryCode: item.country_code,
          x: position.x,
          y: position.y,
        };
      }),
    [items],
  );

  const selectedMarker = visibleMarkers.find((marker) => marker.id === selectedId) ?? visibleMarkers[0] ?? null;
  const selectedItem = items.find((item) => item.id === selectedId) ?? null;

  useEffect(() => {
    if (!googleMapsEnabled || !googleMapsReady || !googleMapRef.current || !window.google?.maps) {
      return;
    }

    for (const marker of googleMarkersRef.current) {
      marker.setMap(null);
    }
    googleMarkersRef.current = [];

    const bounds = new window.google.maps.LatLngBounds();
    const map = googleMapRef.current;

    visibleMarkers.forEach((marker, index) => {
      const position = markerCoordinates(marker.countryCode, index);
      const gMarker = new window.google.maps.Marker({
        map,
        position,
        title: marker.title,
        animation: selectedId === marker.id ? window.google.maps.Animation.BOUNCE : null,
      });

      gMarker.addListener("click", () => setSelectedId(marker.id));
      googleMarkersRef.current.push(gMarker);
      bounds.extend(position);
    });

    if (visibleMarkers.length > 1) {
      map.fitBounds(bounds, 60);
    } else if (visibleMarkers.length === 1) {
      const position = markerCoordinates(visibleMarkers[0].countryCode, 0);
      map.setCenter(position);
      map.setZoom(6);
    } else {
      map.setCenter({ lat: 50.08, lng: 12.5 });
      map.setZoom(4);
    }
  }, [googleMapsEnabled, googleMapsReady, visibleMarkers, selectedId]);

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
        <label className="filter-field">
          <span className="filter-label">
            Keyword
            <HelpTip text="Searches in title and summary text." />
          </span>
          <input
            className="input"
            type="search"
            placeholder="Search title or summary"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </label>
        <label className="filter-field">
          <span className="filter-label">
            Type
            <HelpTip text="Filters opportunities by category, like hackathon or mentoring." />
          </span>
          <select className="input" value={typeFilter} onChange={(event) => setTypeFilter(event.target.value)}>
            <option value="all">All Types</option>
            {availableTypes.map((type) => (
              <option key={type} value={type}>
                {typeLabel(type)}
              </option>
            ))}
          </select>
        </label>
        <label className="filter-field">
          <span className="filter-label">
            Country
            <HelpTip text="Limits results to opportunities in the selected country." />
          </span>
          <select className="input" value={countryFilter} onChange={(event) => setCountryFilter(event.target.value)}>
            <option value="all">All Countries</option>
            {availableCountries.map((country) => (
              <option key={country} value={country}>
                {COUNTRY_LABELS[country] ?? country}
              </option>
            ))}
          </select>
        </label>
        <label className="filter-field">
          <span className="filter-label">
            Min Age
            <HelpTip text="Shows opportunities where the maximum allowed age is at least this value." />
          </span>
          <input
            className="input input-small"
            type="number"
            min={0}
            max={120}
            placeholder="Min age"
            value={minAge}
            onChange={(event) => setMinAge(event.target.value)}
          />
        </label>
        <label className="filter-field">
          <span className="filter-label">
            Max Age
            <HelpTip text="Shows opportunities where the minimum age is at most this value." />
          </span>
          <input
            className="input input-small"
            type="number"
            min={0}
            max={120}
            placeholder="Max age"
            value={maxAge}
            onChange={(event) => setMaxAge(event.target.value)}
          />
        </label>
      </section>

      <section className="grid">
        <article className="panel map-panel" aria-label="Interactive map preview">
          <h2 className="section-title">
            Map
            <HelpTip text="Click markers to select opportunities. If Google Maps key is configured, this panel uses real map tiles." />
          </h2>
          {googleMapsEnabled ? (
            <div className="map-google-wrap">
              {googleMapsError ? (
                <p className="status status-error">{googleMapsError}</p>
              ) : (
                <div ref={mapContainerRef} className="map-google" role="application" aria-label="Opportunity map" />
              )}
            </div>
          ) : (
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
          )}
          <p className="caption">
            Live API markers ({visibleMarkers.length} shown, {total} total for current filters).
          </p>
          {!googleMapsEnabled ? (
            <p className="caption">
              Add `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` in `.env` and restart frontend to enable Google Maps.
            </p>
          ) : null}
        </article>

        <aside className="panel list-panel" aria-label="Opportunity details">
          <h2 className="section-title">
            Selected Opportunity
            <HelpTip text="Shows details for the currently selected marker or list row." />
          </h2>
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

          <h3 className="section-title">
            Visible Results
            <HelpTip text="Current result list after all filters and search are applied." />
          </h3>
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
