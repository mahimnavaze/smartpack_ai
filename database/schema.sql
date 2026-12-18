-- SmartPack AI PostgreSQL schema for Supabase.
-- Run this script first in the Supabase SQL Editor, followed by database/seed.sql.

-- Enable UUID generation extension if not already enabled
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. Packaging materials catalog
CREATE TABLE IF NOT EXISTS public.materials (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    heat_resistance SMALLINT NOT NULL CHECK (heat_resistance BETWEEN 1 AND 5),
    grease_resistance SMALLINT NOT NULL CHECK (grease_resistance BETWEEN 1 AND 5),
    moisture_barrier SMALLINT NOT NULL CHECK (moisture_barrier BETWEEN 1 AND 5),
    leak_proof SMALLINT NOT NULL CHECK (leak_proof BETWEEN 1 AND 5),
    microwave_safe BOOLEAN NOT NULL DEFAULT FALSE,
    freezer_safe BOOLEAN NOT NULL DEFAULT FALSE,
    biodegradable BOOLEAN NOT NULL DEFAULT FALSE,
    recyclable BOOLEAN NOT NULL DEFAULT FALSE,
    cost_level SMALLINT NOT NULL CHECK (cost_level BETWEEN 1 AND 5),
    sustainability_score SMALLINT NOT NULL CHECK (sustainability_score BETWEEN 1 AND 5),
    fssai_food_grade BOOLEAN NOT NULL DEFAULT TRUE,
    best_for TEXT NOT NULL,
    limitations TEXT NOT NULL
);

-- 2. Food analysis requests
CREATE TABLE IF NOT EXISTS public.analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    input_mode TEXT NOT NULL CHECK (input_mode IN ('camera_upload', 'description_only', 'both', 'manual')),
    user_description TEXT,
    food_json JSONB NOT NULL,
    context_json JSONB NOT NULL,
    image_url TEXT
);

-- 3. Scored material recommendations linked to each analysis
CREATE TABLE IF NOT EXISTS public.recommendations (
    id SERIAL PRIMARY KEY,
    analysis_id UUID NOT NULL REFERENCES public.analyses(id) ON DELETE CASCADE,
    material_id INTEGER NOT NULL REFERENCES public.materials(id) ON DELETE RESTRICT,
    rank SMALLINT NOT NULL CHECK (rank BETWEEN 1 AND 10),
    score NUMERIC(5, 2) NOT NULL CHECK (score BETWEEN 0 AND 100),
    reasons JSONB NOT NULL DEFAULT '[]'::jsonb,
    warnings JSONB NOT NULL DEFAULT '[]'::jsonb
);

-- 4. User feedback for continuous evaluation
CREATE TABLE IF NOT EXISTS public.feedback (
    id SERIAL PRIMARY KEY,
    analysis_id UUID NOT NULL REFERENCES public.analyses(id) ON DELETE CASCADE,
    rating SMALLINT NOT NULL CHECK (rating IN (-1, 1)),
    comment TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Helpful indexes for history queries and foreign key lookups
CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON public.analyses (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_recommendations_analysis_id ON public.recommendations (analysis_id);
CREATE INDEX IF NOT EXISTS idx_feedback_analysis_id ON public.feedback (analysis_id);

-- ============================================================================
-- Row Level Security (RLS) Notes & MVP Policies
-- ============================================================================
-- Supabase enables RLS by default on newly created tables or recommends it for
-- tables exposed via PostgREST. For this public-facing MVP (without user login),
-- we enable RLS and allow the `anon` and `authenticated` roles to read materials
-- and insert/read analyses, recommendations, and feedback.
-- For production multi-tenant deployments, scope policies to `auth.uid()`.

ALTER TABLE public.materials ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.feedback ENABLE ROW LEVEL SECURITY;

-- Materials: public read-only for the app
DROP POLICY IF EXISTS "Allow public read materials" ON public.materials;
CREATE POLICY "Allow public read materials"
    ON public.materials FOR SELECT
    TO anon, authenticated
    USING (true);

-- Analyses: public read and insert for MVP demo & history view
DROP POLICY IF EXISTS "Allow public read analyses" ON public.analyses;
CREATE POLICY "Allow public read analyses"
    ON public.analyses FOR SELECT
    TO anon, authenticated
    USING (true);

DROP POLICY IF EXISTS "Allow public insert analyses" ON public.analyses;
CREATE POLICY "Allow public insert analyses"
    ON public.analyses FOR INSERT
    TO anon, authenticated
    WITH CHECK (true);

-- Recommendations: public read and insert
DROP POLICY IF EXISTS "Allow public read recommendations" ON public.recommendations;
CREATE POLICY "Allow public read recommendations"
    ON public.recommendations FOR SELECT
    TO anon, authenticated
    USING (true);

DROP POLICY IF EXISTS "Allow public insert recommendations" ON public.recommendations;
CREATE POLICY "Allow public insert recommendations"
    ON public.recommendations FOR INSERT
    TO anon, authenticated
    WITH CHECK (true);

-- Feedback: public read and insert
DROP POLICY IF EXISTS "Allow public read feedback" ON public.feedback;
CREATE POLICY "Allow public read feedback"
    ON public.feedback FOR SELECT
    TO anon, authenticated
    USING (true);

DROP POLICY IF EXISTS "Allow public insert feedback" ON public.feedback;
CREATE POLICY "Allow public insert feedback"
    ON public.feedback FOR INSERT
    TO anon, authenticated
    WITH CHECK (true);

    -- ============================================================
-- Multi-Sector & Channel Upgrade (Restaurant, Farmer, Packaged)
-- ============================================================
ALTER TABLE materials
  ADD COLUMN IF NOT EXISTS sector text DEFAULT 'restaurant',

  -- Channel / Dine-In vs Delivery fields
  ADD COLUMN IF NOT EXISTS reusable boolean DEFAULT false,
  ADD COLUMN IF NOT EXISTS lightweight int DEFAULT 3,
  ADD COLUMN IF NOT EXISTS fragile boolean DEFAULT false,

  -- Farmer / Fresh Produce properties (1 to 5 scale)
  ADD COLUMN IF NOT EXISTS ventilation int DEFAULT 1,
  ADD COLUMN IF NOT EXISTS cushioning int DEFAULT 1,
  ADD COLUMN IF NOT EXISTS stack_strength int DEFAULT 1,
  ADD COLUMN IF NOT EXISTS pest_resistance int DEFAULT 1,
  ADD COLUMN IF NOT EXISTS bulk_capacity_kg numeric DEFAULT 1,

  -- Packaged Food Industry properties (1 to 5 scale)
  ADD COLUMN IF NOT EXISTS oxygen_barrier int DEFAULT 1,
  ADD COLUMN IF NOT EXISTS light_barrier int DEFAULT 1,
  ADD COLUMN IF NOT EXISTS seal_strength int DEFAULT 1,
  ADD COLUMN IF NOT EXISTS shelf_life_months int DEFAULT 1;
