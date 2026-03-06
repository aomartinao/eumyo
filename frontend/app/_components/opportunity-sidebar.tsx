import type { Marker, Opportunity } from "../_lib/opportunities";
import { HelpTip } from "./help-tip";

type OpportunitySidebarProps = {
  selectedMarker: Marker | null;
  selectedItem: Opportunity | null;
  visibleMarkers: Marker[];
  isLoading: boolean;
  error: string | null;
  onSelectMarker: (id: string) => void;
};

export function OpportunitySidebar({
  selectedMarker,
  selectedItem,
  visibleMarkers,
  isLoading,
  error,
  onSelectMarker,
}: OpportunitySidebarProps) {
  return (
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
          {selectedItem ? (
            <a className="source-link" href={selectedItem.source_url} target="_blank" rel="noreferrer">
              Open source page
            </a>
          ) : null}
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
            <div className="list-row-wrap">
              <button type="button" className="list-row" onClick={() => onSelectMarker(marker.id)}>
                <strong>{marker.title}</strong>
                <span>{marker.location}</span>
              </button>
              <a className="list-source-link" href={marker.sourceUrl} target="_blank" rel="noreferrer">
                Source
              </a>
            </div>
          </li>
        ))}
      </ul>
    </aside>
  );
}
