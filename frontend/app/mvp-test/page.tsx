"use client";

import { useState } from "react";

type Opportunity = {
  id: string;
  title: string;
  summary: string;
  opportunity_type: string;
  country_code: string;
  city: string | null;
  latitude: number | null;
  longitude: number | null;
  min_age: number | null;
  max_age: number | null;
  deadline_at: string | null;
};

type SearchResponse = {
  items: Opportunity[];
  total: number;
  facets: Record<string, Record<string, number>>;
};

type ReviewItem = {
  id: string;
  source_url: string;
  reason: string;
  payload_summary: string;
  status: string;
  reviewer_note: string | null;
  reviewed_at: string | null;
  created_at: string;
};

function HelpTip({ text }: { text: string }) {
  return (
    <span className="help-tip" tabIndex={0} aria-label={text}>
      ?
      <span className="help-tip-popover">{text}</span>
    </span>
  );
}

export default function MvpTestPage() {
  const [health, setHealth] = useState<string>("not checked");
  const [opportunityType, setOpportunityType] = useState<string>("");
  const [opportunityCountry, setOpportunityCountry] = useState<string>("");
  const [opportunityMinAge, setOpportunityMinAge] = useState<string>("");
  const [opportunityMaxAge, setOpportunityMaxAge] = useState<string>("");
  const [opportunities, setOpportunities] = useState<Opportunity[]>([]);
  const [opportunitiesError, setOpportunitiesError] = useState<string>("");
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [searchType, setSearchType] = useState<string>("");
  const [searchCountry, setSearchCountry] = useState<string>("");
  const [searchResult, setSearchResult] = useState<SearchResponse | null>(null);
  const [searchError, setSearchError] = useState<string>("");
  const [adminToken, setAdminToken] = useState<string>("");
  const [reviewStatus, setReviewStatus] = useState<string>("pending");
  const [reviewNote, setReviewNote] = useState<string>("Reviewed in MVP test GUI");
  const [reviewItems, setReviewItems] = useState<ReviewItem[]>([]);
  const [reviewMessage, setReviewMessage] = useState<string>("");

  const checkHealth = async () => {
    try {
      const response = await fetch("/api/health", { cache: "no-store" });
      const payload = (await response.json()) as { status?: string; error?: string };
      if (!response.ok) {
        setHealth(`error (${response.status}): ${payload.error ?? "failed"}`);
        return;
      }
      setHealth(payload.status ?? "ok");
    } catch (error) {
      setHealth(error instanceof Error ? error.message : "failed");
    }
  };

  const loadOpportunities = async () => {
    const params = new URLSearchParams();
    params.set("limit", "200");
    if (opportunityType) {
      params.set("type", opportunityType);
    }
    if (opportunityCountry) {
      params.set("country", opportunityCountry);
    }
    if (opportunityMinAge) {
      params.set("min_age", opportunityMinAge);
    }
    if (opportunityMaxAge) {
      params.set("max_age", opportunityMaxAge);
    }
    try {
      setOpportunitiesError("");
      const response = await fetch(`/api/opportunities?${params.toString()}`, { cache: "no-store" });
      const payload = (await response.json()) as { items?: Opportunity[]; error?: string };
      if (!response.ok) {
        setOpportunities([]);
        setOpportunitiesError(payload.error ?? `failed (${response.status})`);
        return;
      }
      setOpportunities(payload.items ?? []);
    } catch (error) {
      setOpportunities([]);
      setOpportunitiesError(error instanceof Error ? error.message : "failed");
    }
  };

  const runSearch = async () => {
    const params = new URLSearchParams();
    if (searchQuery) {
      params.set("q", searchQuery);
    }
    if (searchType) {
      params.set("type", searchType);
    }
    if (searchCountry) {
      params.set("country", searchCountry);
    }

    try {
      setSearchError("");
      const response = await fetch(`/api/search?${params.toString()}`, { cache: "no-store" });
      const payload = (await response.json()) as SearchResponse & { error?: string };
      if (!response.ok) {
        setSearchResult(null);
        setSearchError(payload.error ?? `failed (${response.status})`);
        return;
      }
      setSearchResult(payload);
    } catch (error) {
      setSearchResult(null);
      setSearchError(error instanceof Error ? error.message : "failed");
    }
  };

  const loadReviewItems = async () => {
    if (!adminToken) {
      setReviewMessage("Set admin/reviewer token first.");
      return;
    }

    try {
      const params = new URLSearchParams();
      if (reviewStatus !== "all") {
        params.set("status", reviewStatus);
      }
      const response = await fetch(`/api/admin/review-items?${params.toString()}`, {
        headers: {
          Authorization: `Bearer ${adminToken}`,
        },
      });
      const payload = (await response.json()) as ReviewItem[] & { error?: string };
      if (!response.ok) {
        setReviewItems([]);
        setReviewMessage(payload.error ?? `failed (${response.status})`);
        return;
      }
      setReviewItems(payload as unknown as ReviewItem[]);
      setReviewMessage(`Loaded ${Array.isArray(payload) ? payload.length : 0} review items.`);
    } catch (error) {
      setReviewItems([]);
      setReviewMessage(error instanceof Error ? error.message : "failed");
    }
  };

  const reviewAction = async (itemId: string, action: "approve" | "reject") => {
    if (!adminToken) {
      setReviewMessage("Set admin token first.");
      return;
    }

    try {
      const response = await fetch(`/api/admin/review-items/${itemId}/${action}`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${adminToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ note: reviewNote }),
      });
      const payload = (await response.json()) as { error?: string };
      if (!response.ok) {
        setReviewMessage(payload.error ?? `${action} failed (${response.status})`);
        return;
      }
      setReviewMessage(`${itemId} ${action}d.`);
      void loadReviewItems();
    } catch (error) {
      setReviewMessage(error instanceof Error ? error.message : `${action} failed`);
    }
  };

  return (
    <main className="mvp-shell">
      <header className="mvp-header">
        <p className="eyebrow">EUMYO MVP</p>
        <h1>Test Console</h1>
        <p className="lead">Use this page to test API health, read/search opportunities, and run admin review actions.</p>
        <a className="mvp-link" href="/">
          Open Opportunity Map
        </a>
      </header>

      <section className="mvp-grid">
        <article className="mvp-card">
          <h2 className="section-title">
            1. Health
            <HelpTip text="Checks if the backend API process is responding." />
          </h2>
          <button className="mvp-button" type="button" onClick={checkHealth}>
            Check `/health`
          </button>
          <p className="mvp-meta">Status: {health}</p>
        </article>

        <article className="mvp-card">
          <h2 className="section-title">
            2. Opportunities
            <HelpTip text="Loads opportunity rows from the API with optional type, country, and age filters." />
          </h2>
          <div className="mvp-inputs">
            <input
              className="input"
              placeholder="type (e.g. hackathon)"
              value={opportunityType}
              onChange={(event) => setOpportunityType(event.target.value)}
            />
            <input
              className="input"
              placeholder="country (e.g. CZ)"
              value={opportunityCountry}
              onChange={(event) => setOpportunityCountry(event.target.value)}
            />
            <input
              className="input input-small"
              type="number"
              placeholder="min age"
              value={opportunityMinAge}
              onChange={(event) => setOpportunityMinAge(event.target.value)}
            />
            <input
              className="input input-small"
              type="number"
              placeholder="max age"
              value={opportunityMaxAge}
              onChange={(event) => setOpportunityMaxAge(event.target.value)}
            />
          </div>
          <button className="mvp-button" type="button" onClick={loadOpportunities}>
            Load opportunities
          </button>
          {opportunitiesError ? <p className="status status-error">{opportunitiesError}</p> : null}
          <p className="mvp-meta">Rows: {opportunities.length}</p>
          <div className="mvp-list">
            {opportunities.map((item) => (
              <div key={item.id} className="mvp-row">
                <strong>{item.title}</strong>
                <span>
                  {item.opportunity_type} | {item.country_code} | {item.city ?? "n/a"} |{" "}
                  {item.latitude != null && item.longitude != null
                    ? `${item.latitude.toFixed(2)}, ${item.longitude.toFixed(2)}`
                    : "no coordinates"}
                </span>
              </div>
            ))}
          </div>
        </article>

        <article className="mvp-card">
          <h2 className="section-title">
            3. Search + Facets
            <HelpTip text="Runs search endpoint and shows facet buckets returned by API." />
          </h2>
          <div className="mvp-inputs">
            <input
              className="input"
              placeholder="query"
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
            />
            <input
              className="input"
              placeholder="type filter"
              value={searchType}
              onChange={(event) => setSearchType(event.target.value)}
            />
            <input
              className="input"
              placeholder="country filter"
              value={searchCountry}
              onChange={(event) => setSearchCountry(event.target.value)}
            />
          </div>
          <button className="mvp-button" type="button" onClick={runSearch}>
            Run search
          </button>
          {searchError ? <p className="status status-error">{searchError}</p> : null}
          {searchResult ? (
            <>
              <p className="mvp-meta">Total: {searchResult.total}</p>
              <pre className="mvp-code">{JSON.stringify(searchResult.facets, null, 2)}</pre>
            </>
          ) : null}
        </article>

        <article className="mvp-card">
          <h2 className="section-title">
            4. Admin Review
            <HelpTip text="Lists review queue items and sends approve/reject actions using bearer token auth." />
          </h2>
          <div className="mvp-inputs">
            <input
              className="input"
              type="password"
              placeholder="bearer token"
              value={adminToken}
              onChange={(event) => setAdminToken(event.target.value)}
            />
            <select className="input" value={reviewStatus} onChange={(event) => setReviewStatus(event.target.value)}>
              <option value="pending">pending</option>
              <option value="approved">approved</option>
              <option value="rejected">rejected</option>
              <option value="all">all</option>
            </select>
            <input
              className="input"
              placeholder="review note"
              value={reviewNote}
              onChange={(event) => setReviewNote(event.target.value)}
            />
          </div>
          <button className="mvp-button" type="button" onClick={loadReviewItems}>
            Load review queue
          </button>
          <p className="mvp-meta">{reviewMessage}</p>
          <div className="mvp-list">
            {reviewItems.map((item) => (
              <div key={item.id} className="mvp-row">
                <strong>
                  {item.id} ({item.status})
                </strong>
                <span>{item.reason}</span>
                <span>{item.source_url}</span>
                <div className="mvp-actions">
                  <button className="mvp-button mvp-small" type="button" onClick={() => reviewAction(item.id, "approve")}>
                    Approve
                  </button>
                  <button className="mvp-button mvp-small" type="button" onClick={() => reviewAction(item.id, "reject")}>
                    Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        </article>
      </section>
    </main>
  );
}
