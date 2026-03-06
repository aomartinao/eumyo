"use client";

declare global {
  interface Window {
    google?: any;
    __eumyoGoogleMapsLoading?: Promise<void>;
  }
}

export type Opportunity = {
  id: string;
  title: string;
  summary: string;
  source_url: string;
  opportunity_type: string;
  country_code: string;
  city: string | null;
  latitude: number | null;
  longitude: number | null;
  min_age: number | null;
  max_age: number | null;
  deadline_at: string | null;
  quality_score: number;
};

export type OpportunityListResponse = {
  items: Opportunity[];
  total: number;
  limit: number;
  offset: number;
};

export type OpportunityFiltersResponse = {
  types: string[];
  countries: string[];
};

export type Coordinates = {
  lat: number;
  lng: number;
};

export type Marker = {
  id: string;
  title: string;
  location: string;
  type: string;
  sourceUrl: string;
  coordinates: Coordinates;
  x: number;
  y: number;
};

const COUNTRY_LABELS: Record<string, string> = {
  EU: "European Union",
  IE: "Ireland",
  GB: "United Kingdom",
  PT: "Portugal",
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
  CH: "Switzerland",
  DK: "Denmark",
  NO: "Norway",
  SE: "Sweden",
  FI: "Finland",
  EE: "Estonia",
  LV: "Latvia",
  LT: "Lithuania",
  SI: "Slovenia",
  HR: "Croatia",
  RO: "Romania",
  BG: "Bulgaria",
  RS: "Serbia",
  UA: "Ukraine",
  MD: "Moldova",
  US: "United States",
  CA: "Canada",
  CN: "China",
  HK: "Hong Kong",
  SG: "Singapore",
  TH: "Thailand",
  MY: "Malaysia",
  JP: "Japan",
  KR: "South Korea",
  AU: "Australia",
  AE: "United Arab Emirates",
  IS: "Iceland",
};

export function typeLabel(value: string): string {
  return value
    .split("_")
    .join(" ")
    .split(" ")
    .filter((part) => part.length > 0)
    .map((part) => part[0].toUpperCase() + part.slice(1))
    .join(" ");
}

export function countryLabel(countryCode: string): string {
  return COUNTRY_LABELS[countryCode] ?? countryCode;
}

export function locationLabel(city: string | null, countryCode: string): string {
  const country = countryLabel(countryCode);
  if (city && city.trim().length > 0) {
    return `${city}, ${country}`;
  }
  return country;
}

function hashString(value: string): number {
  let hash = 0;
  for (let i = 0; i < value.length; i += 1) {
    hash = (hash * 31 + value.charCodeAt(i)) >>> 0;
  }
  return hash;
}

function jitterCoordinates(base: Coordinates, seed: string): Coordinates {
  const hash = hashString(seed);
  const latOffset = (((hash % 1000) / 1000) - 0.5) * 0.6;
  const lngOffset = ((((Math.floor(hash / 1000)) % 1000) / 1000) - 0.5) * 0.8;
  return {
    lat: base.lat + latOffset,
    lng: base.lng + lngOffset,
  };
}

function coordinatesToCanvas(coordinates: Coordinates): { x: number; y: number } {
  const minLat = -40;
  const maxLat = 75;
  const minLng = -130;
  const maxLng = 150;

  const xRaw = ((coordinates.lng - minLng) / (maxLng - minLng)) * 100;
  const yRaw = ((maxLat - coordinates.lat) / (maxLat - minLat)) * 100;

  return {
    x: Math.min(95, Math.max(5, xRaw)),
    y: Math.min(93, Math.max(6, yRaw)),
  };
}

export function buildMarkers(items: Opportunity[]): Marker[] {
  return items.flatMap((item) => {
    if (item.latitude == null || item.longitude == null) {
      return [];
    }

    const jittered = jitterCoordinates({ lat: item.latitude, lng: item.longitude }, item.id);
    const position = coordinatesToCanvas(jittered);
    return [
      {
        id: item.id,
        title: item.title,
        location: locationLabel(item.city, item.country_code),
        type: typeLabel(item.opportunity_type),
        sourceUrl: item.source_url,
        coordinates: jittered,
        x: position.x,
        y: position.y,
      },
    ];
  });
}

export function isDisplayableOpportunity(item: Opportunity): boolean {
  const title = item.title.toLowerCase();
  const url = item.source_url.toLowerCase();

  if (title.includes("| opportunities corners")) {
    return false;
  }

  const blockedTitleFragments = [
    "terms and conditions",
    "privacy policy",
    "cookie policy",
    "disclaimer",
    "about us",
    "contact us",
    "whatsapp groups",
  ];
  if (blockedTitleFragments.some((fragment) => title.includes(fragment))) {
    return false;
  }

  if (
    url.includes("/category/") ||
    url.endsWith("/about-us") ||
    url.endsWith("/contact-us") ||
    url.endsWith("/privacy-policy") ||
    url.endsWith("/cookie-policy") ||
    url.endsWith("/disclaimer") ||
    url.endsWith("/terms-and-conditions") ||
    url.endsWith("/whatsapp-groups")
  ) {
    return false;
  }

  return true;
}

export function loadGoogleMapsScript(apiKey: string): Promise<void> {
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
