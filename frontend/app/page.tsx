"use client";

import { useEffect, useMemo, useRef, useState } from "react";

import { HelpTip } from "./_components/help-tip";
import { OpportunityFilters } from "./_components/opportunity-filters";
import { OpportunityMapPanel } from "./_components/opportunity-map-panel";
import { OpportunitySidebar } from "./_components/opportunity-sidebar";
import {
  buildMarkers,
  countryLabel,
  isDisplayableOpportunity,
  loadGoogleMapsScript,
  type Opportunity,
  type OpportunityFiltersResponse,
  type OpportunityListResponse,
  type Marker,
  typeLabel,
} from "./_lib/opportunities";

const GOOGLE_MAPS_API_KEY = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY ?? "";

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
        const filteredByText =
          needle.length === 0
            ? payload.items
            : payload.items.filter(
                (item) =>
                  item.title.toLowerCase().includes(needle) || item.summary.toLowerCase().includes(needle),
              );
        const filteredItems = filteredByText.filter(isDisplayableOpportunity);

        if (!active) {
          return;
        }
        setItems(filteredItems);
        setTotal(filteredItems.length);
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
    () => buildMarkers(items),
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

    visibleMarkers.forEach((marker) => {
      const position = marker.coordinates;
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
      const position = visibleMarkers[0].coordinates;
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

      <OpportunityFilters
        query={query}
        onQueryChange={setQuery}
        typeFilter={typeFilter}
        onTypeFilterChange={setTypeFilter}
        countryFilter={countryFilter}
        onCountryFilterChange={setCountryFilter}
        minAge={minAge}
        onMinAgeChange={setMinAge}
        maxAge={maxAge}
        onMaxAgeChange={setMaxAge}
        availableTypes={availableTypes}
        availableCountries={availableCountries}
        typeLabel={typeLabel}
        countryLabel={countryLabel}
      />

      <section className="grid">
        <OpportunityMapPanel
          googleMapsEnabled={googleMapsEnabled}
          googleMapsError={googleMapsError}
          mapContainerRef={mapContainerRef}
          visibleMarkers={visibleMarkers}
          selectedMarkerId={selectedMarker?.id ?? null}
          onSelectMarker={setSelectedId}
          total={total}
        />

        <OpportunitySidebar
          selectedMarker={selectedMarker}
          selectedItem={selectedItem}
          visibleMarkers={visibleMarkers}
          isLoading={isLoading}
          error={error}
          onSelectMarker={setSelectedId}
        />
      </section>
    </main>
  );
}
