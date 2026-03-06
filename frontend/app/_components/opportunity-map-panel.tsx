import type { RefObject } from "react";

import type { Marker } from "../_lib/opportunities";
import { HelpTip } from "./help-tip";

type OpportunityMapPanelProps = {
  googleMapsEnabled: boolean;
  googleMapsError: string | null;
  mapContainerRef: RefObject<HTMLDivElement | null>;
  visibleMarkers: Marker[];
  selectedMarkerId: string | null;
  onSelectMarker: (id: string) => void;
  total: number;
};

export function OpportunityMapPanel({
  googleMapsEnabled,
  googleMapsError,
  mapContainerRef,
  visibleMarkers,
  selectedMarkerId,
  onSelectMarker,
  total,
}: OpportunityMapPanelProps) {
  return (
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
              className={`map-marker ${selectedMarkerId === marker.id ? "map-marker-active" : ""}`}
              style={{ left: `${marker.x}%`, top: `${marker.y}%` }}
              onClick={() => onSelectMarker(marker.id)}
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
  );
}
