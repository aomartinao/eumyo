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

const COUNTRY_COORDINATES: Record<string, Coordinates> = {
  EU: { lat: 50.08, lng: 12.5 },
  IE: { lat: 53.3498, lng: -6.2603 },
  GB: { lat: 51.5074, lng: -0.1278 },
  PT: { lat: 38.7223, lng: -9.1393 },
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
  CH: { lat: 46.948, lng: 7.4474 },
  DK: { lat: 55.6761, lng: 12.5683 },
  NO: { lat: 59.9139, lng: 10.7522 },
  SE: { lat: 59.3293, lng: 18.0686 },
  FI: { lat: 60.1699, lng: 24.9384 },
  EE: { lat: 59.437, lng: 24.7536 },
  LV: { lat: 56.9496, lng: 24.1052 },
  LT: { lat: 54.6872, lng: 25.2797 },
  SI: { lat: 46.0569, lng: 14.5058 },
  HR: { lat: 45.815, lng: 15.9819 },
  RO: { lat: 44.4268, lng: 26.1025 },
  BG: { lat: 42.6977, lng: 23.3219 },
  RS: { lat: 44.7866, lng: 20.4489 },
  UA: { lat: 50.4501, lng: 30.5234 },
  MD: { lat: 47.0105, lng: 28.8638 },
  US: { lat: 38.9072, lng: -77.0369 },
  CA: { lat: 45.4215, lng: -75.6972 },
  CN: { lat: 39.9042, lng: 116.4074 },
  HK: { lat: 22.3193, lng: 114.1694 },
  SG: { lat: 1.3521, lng: 103.8198 },
  TH: { lat: 13.7563, lng: 100.5018 },
  MY: { lat: 3.139, lng: 101.6869 },
  JP: { lat: 35.6762, lng: 139.6503 },
  KR: { lat: 37.5665, lng: 126.978 },
  AU: { lat: -35.2809, lng: 149.13 },
  AE: { lat: 24.4539, lng: 54.3773 },
  IS: { lat: 64.1466, lng: -21.9426 },
};

const LOCATION_HINTS: Array<{ pattern: RegExp; coordinates: Coordinates; countryCode: string; city?: string }> = [
  { pattern: /\bprague|praha|czechia|czech republic\b/i, coordinates: COUNTRY_COORDINATES.CZ, countryCode: "CZ" },
  { pattern: /\bbrussels|belgium\b/i, coordinates: COUNTRY_COORDINATES.BE, countryCode: "BE", city: "Brussels" },
  { pattern: /\bberlin|germany\b/i, coordinates: COUNTRY_COORDINATES.DE, countryCode: "DE" },
  { pattern: /\bamsterdam|netherlands|dutch\b/i, coordinates: COUNTRY_COORDINATES.NL, countryCode: "NL" },
  { pattern: /\bparis|france|french\b/i, coordinates: COUNTRY_COORDINATES.FR, countryCode: "FR", city: "Paris" },
  { pattern: /\bmadrid|barcelona|spain|spanish\b/i, coordinates: COUNTRY_COORDINATES.ES, countryCode: "ES" },
  { pattern: /\brome|milan|italy|italian\b/i, coordinates: COUNTRY_COORDINATES.IT, countryCode: "IT" },
  { pattern: /\bwarsaw|krakow|poland|polish\b/i, coordinates: COUNTRY_COORDINATES.PL, countryCode: "PL" },
  { pattern: /\bvienna|austria\b/i, coordinates: COUNTRY_COORDINATES.AT, countryCode: "AT" },
  { pattern: /\bbratislava|slovakia|slovak\b/i, coordinates: COUNTRY_COORDINATES.SK, countryCode: "SK" },
  { pattern: /\bbudapest|hungary|hungarian\b/i, coordinates: COUNTRY_COORDINATES.HU, countryCode: "HU" },
  { pattern: /\bzurich|bern|switzerland\b/i, coordinates: COUNTRY_COORDINATES.CH, countryCode: "CH" },
  { pattern: /\bcopenhagen|denmark|danish\b/i, coordinates: COUNTRY_COORDINATES.DK, countryCode: "DK" },
  { pattern: /\boslo|norway|norwegian\b/i, coordinates: COUNTRY_COORDINATES.NO, countryCode: "NO" },
  { pattern: /\bstockholm|sweden|swedish\b/i, coordinates: COUNTRY_COORDINATES.SE, countryCode: "SE" },
  { pattern: /\bhelsinki|finland|finnish\b/i, coordinates: COUNTRY_COORDINATES.FI, countryCode: "FI" },
  { pattern: /\btallinn|estonia\b/i, coordinates: COUNTRY_COORDINATES.EE, countryCode: "EE" },
  { pattern: /\briga|latvia\b/i, coordinates: COUNTRY_COORDINATES.LV, countryCode: "LV" },
  { pattern: /\bvilnius|lithuania\b/i, coordinates: COUNTRY_COORDINATES.LT, countryCode: "LT" },
  { pattern: /\bljubljana|slovenia\b/i, coordinates: COUNTRY_COORDINATES.SI, countryCode: "SI" },
  { pattern: /\bzagreb|croatia\b/i, coordinates: COUNTRY_COORDINATES.HR, countryCode: "HR" },
  { pattern: /\bbucharest|romania|romanian\b/i, coordinates: COUNTRY_COORDINATES.RO, countryCode: "RO" },
  { pattern: /\bsofia|bulgaria|bulgarian\b/i, coordinates: COUNTRY_COORDINATES.BG, countryCode: "BG" },
  { pattern: /\bbelgrade|serbia|serbian\b/i, coordinates: COUNTRY_COORDINATES.RS, countryCode: "RS" },
  { pattern: /\bkyiv|kiev|ukraine|ukrainian\b/i, coordinates: COUNTRY_COORDINATES.UA, countryCode: "UA" },
  { pattern: /\bchisinau|moldova\b/i, coordinates: COUNTRY_COORDINATES.MD, countryCode: "MD" },
  { pattern: /\blondon|england|united kingdom|uk\b/i, coordinates: COUNTRY_COORDINATES.GB, countryCode: "GB" },
  { pattern: /\bdublin|ireland\b/i, coordinates: COUNTRY_COORDINATES.IE, countryCode: "IE" },
  { pattern: /\blisbon|portugal|portuguese\b/i, coordinates: COUNTRY_COORDINATES.PT, countryCode: "PT" },
  { pattern: /\breykjavik|iceland\b/i, coordinates: COUNTRY_COORDINATES.IS, countryCode: "IS", city: "Reykjavik" },
  { pattern: /\bsingapore\b/i, coordinates: COUNTRY_COORDINATES.SG, countryCode: "SG", city: "Singapore" },
  { pattern: /\bthailand|bangkok\b/i, coordinates: COUNTRY_COORDINATES.TH, countryCode: "TH", city: "Bangkok" },
  {
    pattern: /\bmalaysia|kuala lumpur\b/i,
    coordinates: COUNTRY_COORDINATES.MY,
    countryCode: "MY",
    city: "Kuala Lumpur",
  },
  { pattern: /\bjapan|tokyo\b/i, coordinates: COUNTRY_COORDINATES.JP, countryCode: "JP", city: "Tokyo" },
  { pattern: /\bsouth korea|korea|seoul\b/i, coordinates: COUNTRY_COORDINATES.KR, countryCode: "KR", city: "Seoul" },
  { pattern: /\bunited states|usa|u\.s\.\b|america\b/i, coordinates: COUNTRY_COORDINATES.US, countryCode: "US" },
  { pattern: /\bcanada\b/i, coordinates: COUNTRY_COORDINATES.CA, countryCode: "CA" },
  { pattern: /\baustralia\b/i, coordinates: COUNTRY_COORDINATES.AU, countryCode: "AU" },
  { pattern: /\bchina\b/i, coordinates: COUNTRY_COORDINATES.CN, countryCode: "CN" },
  { pattern: /\bhong kong\b/i, coordinates: COUNTRY_COORDINATES.HK, countryCode: "HK", city: "Hong Kong" },
  { pattern: /\buae|united arab emirates|abu dhabi|dubai\b/i, coordinates: COUNTRY_COORDINATES.AE, countryCode: "AE" },
];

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
  const latOffset = (((hash % 1000) / 1000) - 0.5) * 1.0;
  const lngOffset = ((((Math.floor(hash / 1000)) % 1000) / 1000) - 0.5) * 1.2;
  return {
    lat: base.lat + latOffset,
    lng: base.lng + lngOffset,
  };
}

function inferLocation(item: Opportunity): { coordinates: Coordinates; countryCode: string; city: string | null } {
  const normalizedCity = item.city?.trim() || null;
  const normalizedCountryCode = item.country_code?.toUpperCase();
  const looksLikeSourceDefault = normalizedCountryCode === "EU" && normalizedCity?.toLowerCase() === "brussels";
  if (!looksLikeSourceDefault && normalizedCountryCode && COUNTRY_COORDINATES[normalizedCountryCode]) {
    return {
      coordinates: COUNTRY_COORDINATES[normalizedCountryCode],
      countryCode: normalizedCountryCode,
      city: normalizedCity,
    };
  }

  const titleAndUrl = `${item.title} ${item.source_url}`;
  for (const hint of LOCATION_HINTS) {
    if (hint.pattern.test(titleAndUrl)) {
      return { coordinates: hint.coordinates, countryCode: hint.countryCode, city: hint.city ?? null };
    }
  }

  const summarySlice = item.summary.slice(0, 700);
  for (const hint of LOCATION_HINTS) {
    if (hint.pattern.test(summarySlice)) {
      return { coordinates: hint.coordinates, countryCode: hint.countryCode, city: hint.city ?? null };
    }
  }

  return { coordinates: COUNTRY_COORDINATES.EU, countryCode: "EU", city: null };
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
  return items.map((item) => {
    const inferred = inferLocation(item);
    const jittered = jitterCoordinates(inferred.coordinates, item.id);
    const position = coordinatesToCanvas(jittered);
    return {
      id: item.id,
      title: item.title,
      location: locationLabel(inferred.city, inferred.countryCode),
      type: typeLabel(item.opportunity_type),
      sourceUrl: item.source_url,
      coordinates: jittered,
      x: position.x,
      y: position.y,
    };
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
