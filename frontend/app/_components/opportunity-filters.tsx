import { HelpTip } from "./help-tip";

type OpportunityFiltersProps = {
  query: string;
  onQueryChange: (value: string) => void;
  typeFilter: string;
  onTypeFilterChange: (value: string) => void;
  countryFilter: string;
  onCountryFilterChange: (value: string) => void;
  minAge: string;
  onMinAgeChange: (value: string) => void;
  maxAge: string;
  onMaxAgeChange: (value: string) => void;
  availableTypes: string[];
  availableCountries: string[];
  typeLabel: (value: string) => string;
  countryLabel: (value: string) => string;
};

export function OpportunityFilters({
  query,
  onQueryChange,
  typeFilter,
  onTypeFilterChange,
  countryFilter,
  onCountryFilterChange,
  minAge,
  onMinAgeChange,
  maxAge,
  onMaxAgeChange,
  availableTypes,
  availableCountries,
  typeLabel,
  countryLabel,
}: OpportunityFiltersProps) {
  return (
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
          onChange={(event) => onQueryChange(event.target.value)}
        />
      </label>
      <label className="filter-field">
        <span className="filter-label">
          Type
          <HelpTip text="Filters opportunities by category, like hackathon or mentoring." />
        </span>
        <select className="input" value={typeFilter} onChange={(event) => onTypeFilterChange(event.target.value)}>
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
        <select className="input" value={countryFilter} onChange={(event) => onCountryFilterChange(event.target.value)}>
          <option value="all">All Countries</option>
          {availableCountries.map((country) => (
            <option key={country} value={country}>
              {countryLabel(country)}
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
          onChange={(event) => onMinAgeChange(event.target.value)}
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
          onChange={(event) => onMaxAgeChange(event.target.value)}
        />
      </label>
    </section>
  );
}
