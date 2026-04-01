--
-- PostgreSQL database dump
--

-- Dumped from database version 16.10
-- Dumped by pg_dump version 17.5

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: birth_data; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.birth_data (
    id integer NOT NULL,
    user_id integer,
    name character varying(255),
    dob date NOT NULL,
    tob time without time zone NOT NULL,
    pob character varying(500) NOT NULL,
    latitude numeric(10,6),
    longitude numeric(10,6),
    ayanamsha character varying(50) DEFAULT 'Lahiri'::character varying,
    source_reliability character varying(50) DEFAULT 'birth_certificate'::character varying,
    chart_digest jsonb,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


--
-- Name: birth_data_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.birth_data_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: birth_data_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.birth_data_id_seq OWNED BY public.birth_data.id;


--
-- Name: family_charts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.family_charts (
    id integer NOT NULL,
    user_id integer,
    relation character varying(100) NOT NULL,
    dob date,
    tob time without time zone,
    pob character varying(500),
    matrukaraka_match boolean,
    pitrukaraka_match boolean,
    trust_boost numeric(5,2) DEFAULT 0,
    created_at timestamp without time zone DEFAULT now()
);


--
-- Name: family_charts_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.family_charts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: family_charts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.family_charts_id_seq OWNED BY public.family_charts.id;


--
-- Name: generated_patterns; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.generated_patterns (
    id integer NOT NULL,
    user_id integer,
    patterns jsonb NOT NULL,
    chart_hash text,
    created_at timestamp with time zone DEFAULT now()
);


--
-- Name: generated_patterns_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.generated_patterns_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: generated_patterns_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.generated_patterns_id_seq OWNED BY public.generated_patterns.id;


--
-- Name: observable_profiles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.observable_profiles (
    id integer NOT NULL,
    user_id integer,
    version integer DEFAULT 1,
    career_function character varying(255),
    industry character varying(255),
    family_descriptors jsonb DEFAULT '{}'::jsonb,
    health_markers jsonb DEFAULT '[]'::jsonb,
    confirmed_events jsonb DEFAULT '[]'::jsonb,
    created_at timestamp without time zone DEFAULT now()
);


--
-- Name: observable_profiles_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.observable_profiles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: observable_profiles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.observable_profiles_id_seq OWNED BY public.observable_profiles.id;


--
-- Name: pattern_responses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.pattern_responses (
    id integer NOT NULL,
    user_id integer,
    card_id integer NOT NULL,
    direction character varying(10) NOT NULL,
    planetary_axis character varying(100),
    indicator_added character varying(255),
    trust_delta numeric(5,2) DEFAULT 0,
    created_at timestamp without time zone DEFAULT now()
);


--
-- Name: pattern_responses_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.pattern_responses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: pattern_responses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.pattern_responses_id_seq OWNED BY public.pattern_responses.id;


--
-- Name: predictions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.predictions (
    id integer NOT NULL,
    user_id integer,
    statement text NOT NULL,
    yogas jsonb DEFAULT '[]'::jsonb,
    citations jsonb DEFAULT '[]'::jsonb,
    timing_window jsonb,
    confidence_score numeric(5,2) DEFAULT 0,
    status character varying(20) DEFAULT 'pending'::character varying,
    outcome character varying(20),
    notes text,
    created_at timestamp without time zone DEFAULT now()
);


--
-- Name: predictions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.predictions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: predictions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.predictions_id_seq OWNED BY public.predictions.id;


--
-- Name: timeline_events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.timeline_events (
    id integer NOT NULL,
    user_id integer,
    event_type character varying(100) NOT NULL,
    event_year integer,
    body_part character varying(100),
    context text,
    dasha_period character varying(255),
    validation_result jsonb,
    trust_delta numeric(5,2) DEFAULT 0,
    created_at timestamp without time zone DEFAULT now()
);


--
-- Name: timeline_events_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.timeline_events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: timeline_events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.timeline_events_id_seq OWNED BY public.timeline_events.id;


--
-- Name: trust_scores; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.trust_scores (
    id integer NOT NULL,
    user_id integer,
    score numeric(5,2) DEFAULT 0,
    confirmations integer DEFAULT 0,
    category character varying(100),
    updated_at timestamp without time zone DEFAULT now()
);


--
-- Name: trust_scores_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.trust_scores_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: trust_scores_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.trust_scores_id_seq OWNED BY public.trust_scores.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
    id integer NOT NULL,
    session_id character varying(64) NOT NULL,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: birth_data id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.birth_data ALTER COLUMN id SET DEFAULT nextval('public.birth_data_id_seq'::regclass);


--
-- Name: family_charts id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.family_charts ALTER COLUMN id SET DEFAULT nextval('public.family_charts_id_seq'::regclass);


--
-- Name: generated_patterns id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.generated_patterns ALTER COLUMN id SET DEFAULT nextval('public.generated_patterns_id_seq'::regclass);


--
-- Name: observable_profiles id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.observable_profiles ALTER COLUMN id SET DEFAULT nextval('public.observable_profiles_id_seq'::regclass);


--
-- Name: pattern_responses id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pattern_responses ALTER COLUMN id SET DEFAULT nextval('public.pattern_responses_id_seq'::regclass);


--
-- Name: predictions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.predictions ALTER COLUMN id SET DEFAULT nextval('public.predictions_id_seq'::regclass);


--
-- Name: timeline_events id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.timeline_events ALTER COLUMN id SET DEFAULT nextval('public.timeline_events_id_seq'::regclass);


--
-- Name: trust_scores id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trust_scores ALTER COLUMN id SET DEFAULT nextval('public.trust_scores_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Name: birth_data birth_data_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.birth_data
    ADD CONSTRAINT birth_data_pkey PRIMARY KEY (id);


--
-- Name: family_charts family_charts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.family_charts
    ADD CONSTRAINT family_charts_pkey PRIMARY KEY (id);


--
-- Name: generated_patterns generated_patterns_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.generated_patterns
    ADD CONSTRAINT generated_patterns_pkey PRIMARY KEY (id);


--
-- Name: generated_patterns generated_patterns_user_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.generated_patterns
    ADD CONSTRAINT generated_patterns_user_id_key UNIQUE (user_id);


--
-- Name: observable_profiles observable_profiles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.observable_profiles
    ADD CONSTRAINT observable_profiles_pkey PRIMARY KEY (id);


--
-- Name: pattern_responses pattern_responses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pattern_responses
    ADD CONSTRAINT pattern_responses_pkey PRIMARY KEY (id);


--
-- Name: predictions predictions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.predictions
    ADD CONSTRAINT predictions_pkey PRIMARY KEY (id);


--
-- Name: timeline_events timeline_events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.timeline_events
    ADD CONSTRAINT timeline_events_pkey PRIMARY KEY (id);


--
-- Name: trust_scores trust_scores_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trust_scores
    ADD CONSTRAINT trust_scores_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: users users_session_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_session_id_key UNIQUE (session_id);


--
-- Name: birth_data birth_data_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.birth_data
    ADD CONSTRAINT birth_data_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: family_charts family_charts_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.family_charts
    ADD CONSTRAINT family_charts_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: generated_patterns generated_patterns_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.generated_patterns
    ADD CONSTRAINT generated_patterns_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: observable_profiles observable_profiles_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.observable_profiles
    ADD CONSTRAINT observable_profiles_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: pattern_responses pattern_responses_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pattern_responses
    ADD CONSTRAINT pattern_responses_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: predictions predictions_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.predictions
    ADD CONSTRAINT predictions_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: timeline_events timeline_events_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.timeline_events
    ADD CONSTRAINT timeline_events_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: trust_scores trust_scores_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.trust_scores
    ADD CONSTRAINT trust_scores_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

