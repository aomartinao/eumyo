-- EUMYO canonical schema v1

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    homepage_url TEXT NOT NULL,
    language_code TEXT,
    country_code CHAR(2),
    crawl_cadence_hours INTEGER NOT NULL DEFAULT 24,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS duplicate_clusters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    canonical_opportunity_id UUID,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS opportunities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID NOT NULL REFERENCES sources(id),
    duplicate_cluster_id UUID REFERENCES duplicate_clusters(id),
    source_url TEXT NOT NULL,
    source_external_id TEXT,
    title TEXT NOT NULL,
    summary TEXT,
    description TEXT,
    opportunity_type TEXT NOT NULL,
    thematic_focus TEXT[] NOT NULL DEFAULT '{}',
    format TEXT,
    min_age INTEGER,
    max_age INTEGER,
    countries_eligible TEXT[] NOT NULL DEFAULT '{}',
    language_requirements TEXT[] NOT NULL DEFAULT '{}',
    application_open_at TIMESTAMPTZ,
    application_deadline_at TIMESTAMPTZ,
    program_start_at TIMESTAMPTZ,
    program_end_at TIMESTAMPTZ,
    country_code CHAR(2),
    region TEXT,
    city TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    coverage_scope TEXT,
    extracted_confidence NUMERIC(5,4),
    quality_score NUMERIC(5,4),
    verification_status TEXT NOT NULL DEFAULT 'unverified',
    active_status BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE duplicate_clusters
    ADD CONSTRAINT fk_duplicate_clusters_canonical
    FOREIGN KEY (canonical_opportunity_id)
    REFERENCES opportunities(id)
    DEFERRABLE INITIALLY DEFERRED;

CREATE TABLE IF NOT EXISTS opportunity_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID NOT NULL REFERENCES sources(id),
    opportunity_id UUID REFERENCES opportunities(id),
    fetched_at TIMESTAMPTZ NOT NULL,
    http_status INTEGER,
    checksum TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_opportunities_type ON opportunities(opportunity_type);
CREATE INDEX IF NOT EXISTS idx_opportunities_country ON opportunities(country_code);
CREATE INDEX IF NOT EXISTS idx_opportunities_deadline ON opportunities(application_deadline_at);
CREATE INDEX IF NOT EXISTS idx_opportunities_quality ON opportunities(quality_score);
CREATE INDEX IF NOT EXISTS idx_opportunities_source ON opportunities(source_id);
