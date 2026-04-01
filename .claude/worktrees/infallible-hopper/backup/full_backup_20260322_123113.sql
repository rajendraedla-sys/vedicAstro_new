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
-- Data for Name: birth_data; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.birth_data (id, user_id, name, dob, tob, pob, latitude, longitude, ayanamsha, source_reliability, chart_digest, created_at, updated_at) FROM stdin;
1	3	\N	1988-03-15	06:45:00	Chennai	\N	\N	Lahiri	birth_certificate	{"lagna": "Aquarius", "yogas": [{"name": "Gaja-Kesari", "houses": [1, 7], "strength": "strong"}, {"name": "Hamsa", "strength": "moderate"}], "houses": {"1": {"sign": "Aquarius", "planets": []}, "2": {"sign": "Pisces", "planets": ["Jupiter"]}, "3": {"sign": "Aries", "planets": ["Saturn"]}, "4": {"sign": "Taurus", "planets": ["Rahu"]}, "5": {"sign": "Gemini", "planets": []}, "6": {"sign": "Cancer", "planets": ["Venus"]}, "7": {"sign": "Leo", "planets": ["Mars"]}, "8": {"sign": "Virgo", "planets": ["Moon", "Ketu"]}, "9": {"sign": "Libra", "planets": ["Sun"]}, "10": {"sign": "Scorpio", "planets": ["Mercury"]}, "11": {"sign": "Sagittarius", "planets": []}, "12": {"sign": "Capricorn", "planets": []}}, "planets": {"Sun": {"pada": 1, "sign": "Libra", "degree": 17.64, "sign_num": 7, "longitude": 197.64, "nakshatra": "Swati"}, "Ketu": {"pada": 4, "sign": "Virgo", "degree": 27.02, "sign_num": 6, "longitude": 177.02, "nakshatra": "Chitra"}, "Mars": {"pada": 3, "sign": "Leo", "degree": 3.13, "sign_num": 5, "longitude": 123.13, "nakshatra": "Magha"}, "Moon": {"pada": 3, "sign": "Virgo", "degree": 10.31, "sign_num": 6, "longitude": 160.31, "nakshatra": "Hasta"}, "Rahu": {"pada": 3, "sign": "Taurus", "degree": 12.97, "sign_num": 2, "longitude": 42.97, "nakshatra": "Rohini"}, "Lagna": {"sign": "Aquarius", "degree": 29.43, "sign_num": 11}, "Venus": {"pada": 2, "sign": "Cancer", "degree": 2.17, "sign_num": 4, "longitude": 92.17, "nakshatra": "Punarvasu"}, "Saturn": {"pada": 3, "sign": "Aries", "degree": 3.15, "sign_num": 1, "longitude": 3.15, "nakshatra": "Ashwini"}, "Jupiter": {"pada": 1, "sign": "Pisces", "degree": 4.3, "sign_num": 12, "longitude": 334.3, "nakshatra": "Uttara Bhadrapada"}, "Mercury": {"pada": 2, "sign": "Scorpio", "degree": 5.52, "sign_num": 8, "longitude": 215.52, "nakshatra": "Anuradha"}}, "shadbala": {"Sun": 100.4, "Ketu": 113.9, "Mars": 77.9, "Moon": 80.0, "Rahu": 128.4, "Venus": 85.1, "Saturn": 98.3, "Jupiter": 136.0, "Mercury": 84.8}, "nakshatra": "Hasta", "active_dasha": {"end": "2026-01", "start": "2023-04", "maha_dasha": "Rahu", "antar_dasha": "Jupiter"}, "ashtakavarga": {"Sun": {"house_1": 2, "house_2": 1, "house_3": 5, "house_4": 4, "house_5": 4, "house_6": 3, "house_7": 2, "house_8": 2, "house_9": 7, "house_10": 1, "house_11": 1, "house_12": 2}, "Mars": {"house_1": 5, "house_2": 3, "house_3": 4, "house_4": 6, "house_5": 2, "house_6": 2, "house_7": 7, "house_8": 2, "house_9": 6, "house_10": 6, "house_11": 5, "house_12": 1}, "Moon": {"house_1": 4, "house_2": 4, "house_3": 1, "house_4": 4, "house_5": 7, "house_6": 4, "house_7": 8, "house_8": 5, "house_9": 1, "house_10": 3, "house_11": 7, "house_12": 6}, "Venus": {"house_1": 3, "house_2": 4, "house_3": 3, "house_4": 8, "house_5": 7, "house_6": 5, "house_7": 4, "house_8": 6, "house_9": 1, "house_10": 4, "house_11": 1, "house_12": 6}, "Saturn": {"house_1": 7, "house_2": 5, "house_3": 2, "house_4": 4, "house_5": 6, "house_6": 4, "house_7": 8, "house_8": 7, "house_9": 8, "house_10": 3, "house_11": 5, "house_12": 3}, "Jupiter": {"house_1": 4, "house_2": 2, "house_3": 7, "house_4": 5, "house_5": 8, "house_6": 6, "house_7": 3, "house_8": 6, "house_9": 6, "house_10": 4, "house_11": 5, "house_12": 2}, "Mercury": {"house_1": 8, "house_2": 2, "house_3": 7, "house_4": 2, "house_5": 5, "house_6": 6, "house_7": 4, "house_8": 2, "house_9": 1, "house_10": 4, "house_11": 5, "house_12": 2}}, "lagna_degree": 29.43, "nakshatra_pada": 3, "reliability_score": 0.75}	2026-03-22 04:36:38.056961	2026-03-22 04:36:38.056961
2	4	Praveen Kumar Ponnam	1978-08-15	12:45:00	Karimnagar, Telangana, India	\N	\N	Lahiri	birth_certificate	{"lagna": "Pisces", "yogas": [{"name": "Gaja-Kesari", "houses": [1, 7], "strength": "strong"}, {"name": "Hamsa", "strength": "moderate"}], "houses": {"1": {"sign": "Pisces", "planets": []}, "2": {"sign": "Aries", "planets": ["Moon"]}, "3": {"sign": "Taurus", "planets": ["Sun"]}, "4": {"sign": "Gemini", "planets": ["Jupiter"]}, "5": {"sign": "Cancer", "planets": ["Ketu"]}, "6": {"sign": "Leo", "planets": []}, "7": {"sign": "Virgo", "planets": ["Saturn", "Rahu"]}, "8": {"sign": "Libra", "planets": ["Mercury"]}, "9": {"sign": "Scorpio", "planets": ["Venus"]}, "10": {"sign": "Sagittarius", "planets": []}, "11": {"sign": "Capricorn", "planets": []}, "12": {"sign": "Aquarius", "planets": ["Mars"]}}, "planets": {"Sun": {"pada": 1, "sign": "Taurus", "degree": 22.33, "sign_num": 2, "longitude": 52.33, "nakshatra": "Rohini"}, "Ketu": {"pada": 1, "sign": "Cancer", "degree": 28.46, "sign_num": 4, "longitude": 118.46, "nakshatra": "Ashlesha"}, "Mars": {"pada": 2, "sign": "Aquarius", "degree": 16.53, "sign_num": 11, "longitude": 316.53, "nakshatra": "Shatabhisha"}, "Moon": {"pada": 2, "sign": "Aries", "degree": 0.28, "sign_num": 1, "longitude": 0.28, "nakshatra": "Ashwini"}, "Rahu": {"pada": 3, "sign": "Virgo", "degree": 1.62, "sign_num": 6, "longitude": 151.62, "nakshatra": "Uttara Phalguni"}, "Lagna": {"sign": "Pisces", "degree": 17.4, "sign_num": 12}, "Venus": {"pada": 4, "sign": "Scorpio", "degree": 23.12, "sign_num": 8, "longitude": 233.12, "nakshatra": "Jyeshtha"}, "Saturn": {"pada": 1, "sign": "Virgo", "degree": 6.74, "sign_num": 6, "longitude": 156.74, "nakshatra": "Uttara Phalguni"}, "Jupiter": {"pada": 1, "sign": "Gemini", "degree": 8.57, "sign_num": 3, "longitude": 68.57, "nakshatra": "Ardra"}, "Mercury": {"pada": 3, "sign": "Libra", "degree": 21.21, "sign_num": 7, "longitude": 201.21, "nakshatra": "Vishakha"}}, "shadbala": {"Sun": 100.4, "Ketu": 113.9, "Mars": 77.9, "Moon": 80.0, "Rahu": 128.4, "Venus": 85.1, "Saturn": 98.3, "Jupiter": 136.0, "Mercury": 84.8}, "nakshatra": "Ashwini", "active_dasha": {"end": "2026-01", "start": "2023-04", "maha_dasha": "Sun", "antar_dasha": "Moon"}, "ashtakavarga": {"Sun": {"house_1": 2, "house_2": 1, "house_3": 5, "house_4": 4, "house_5": 4, "house_6": 3, "house_7": 2, "house_8": 2, "house_9": 7, "house_10": 1, "house_11": 1, "house_12": 2}, "Mars": {"house_1": 5, "house_2": 3, "house_3": 4, "house_4": 6, "house_5": 2, "house_6": 2, "house_7": 7, "house_8": 2, "house_9": 6, "house_10": 6, "house_11": 5, "house_12": 1}, "Moon": {"house_1": 4, "house_2": 4, "house_3": 1, "house_4": 4, "house_5": 7, "house_6": 4, "house_7": 8, "house_8": 5, "house_9": 1, "house_10": 3, "house_11": 7, "house_12": 6}, "Venus": {"house_1": 3, "house_2": 4, "house_3": 3, "house_4": 8, "house_5": 7, "house_6": 5, "house_7": 4, "house_8": 6, "house_9": 1, "house_10": 4, "house_11": 1, "house_12": 6}, "Saturn": {"house_1": 7, "house_2": 5, "house_3": 2, "house_4": 4, "house_5": 6, "house_6": 4, "house_7": 8, "house_8": 7, "house_9": 8, "house_10": 3, "house_11": 5, "house_12": 3}, "Jupiter": {"house_1": 4, "house_2": 2, "house_3": 7, "house_4": 5, "house_5": 8, "house_6": 6, "house_7": 3, "house_8": 6, "house_9": 6, "house_10": 4, "house_11": 5, "house_12": 2}, "Mercury": {"house_1": 8, "house_2": 2, "house_3": 7, "house_4": 2, "house_5": 5, "house_6": 6, "house_7": 4, "house_8": 2, "house_9": 1, "house_10": 4, "house_11": 5, "house_12": 2}}, "lagna_degree": 17.4, "nakshatra_pada": 2, "reliability_score": 0.75}	2026-03-22 05:08:19.815782	2026-03-22 05:08:19.815782
3	5	Praveen Kumar Ponnam	1978-08-15	12:45:00	Karimnagar, Telangana, India	\N	\N	Lahiri	birth_certificate	{"lagna": "Pisces", "yogas": [{"name": "Gaja-Kesari", "houses": [1, 7], "strength": "strong"}, {"name": "Hamsa", "strength": "moderate"}], "houses": {"1": {"sign": "Pisces", "planets": []}, "2": {"sign": "Aries", "planets": ["Moon"]}, "3": {"sign": "Taurus", "planets": ["Sun"]}, "4": {"sign": "Gemini", "planets": ["Jupiter"]}, "5": {"sign": "Cancer", "planets": ["Ketu"]}, "6": {"sign": "Leo", "planets": []}, "7": {"sign": "Virgo", "planets": ["Saturn", "Rahu"]}, "8": {"sign": "Libra", "planets": ["Mercury"]}, "9": {"sign": "Scorpio", "planets": ["Venus"]}, "10": {"sign": "Sagittarius", "planets": []}, "11": {"sign": "Capricorn", "planets": []}, "12": {"sign": "Aquarius", "planets": ["Mars"]}}, "planets": {"Sun": {"pada": 1, "sign": "Taurus", "degree": 22.33, "sign_num": 2, "longitude": 52.33, "nakshatra": "Rohini"}, "Ketu": {"pada": 1, "sign": "Cancer", "degree": 28.46, "sign_num": 4, "longitude": 118.46, "nakshatra": "Ashlesha"}, "Mars": {"pada": 2, "sign": "Aquarius", "degree": 16.53, "sign_num": 11, "longitude": 316.53, "nakshatra": "Shatabhisha"}, "Moon": {"pada": 2, "sign": "Aries", "degree": 0.28, "sign_num": 1, "longitude": 0.28, "nakshatra": "Ashwini"}, "Rahu": {"pada": 3, "sign": "Virgo", "degree": 1.62, "sign_num": 6, "longitude": 151.62, "nakshatra": "Uttara Phalguni"}, "Lagna": {"sign": "Pisces", "degree": 17.4, "sign_num": 12}, "Venus": {"pada": 4, "sign": "Scorpio", "degree": 23.12, "sign_num": 8, "longitude": 233.12, "nakshatra": "Jyeshtha"}, "Saturn": {"pada": 1, "sign": "Virgo", "degree": 6.74, "sign_num": 6, "longitude": 156.74, "nakshatra": "Uttara Phalguni"}, "Jupiter": {"pada": 1, "sign": "Gemini", "degree": 8.57, "sign_num": 3, "longitude": 68.57, "nakshatra": "Ardra"}, "Mercury": {"pada": 3, "sign": "Libra", "degree": 21.21, "sign_num": 7, "longitude": 201.21, "nakshatra": "Vishakha"}}, "shadbala": {"Sun": 100.4, "Ketu": 113.9, "Mars": 77.9, "Moon": 80.0, "Rahu": 128.4, "Venus": 85.1, "Saturn": 98.3, "Jupiter": 136.0, "Mercury": 84.8}, "nakshatra": "Ashwini", "active_dasha": {"end": "2026-01", "start": "2023-04", "maha_dasha": "Sun", "antar_dasha": "Moon"}, "ashtakavarga": {"Sun": {"house_1": 2, "house_2": 1, "house_3": 5, "house_4": 4, "house_5": 4, "house_6": 3, "house_7": 2, "house_8": 2, "house_9": 7, "house_10": 1, "house_11": 1, "house_12": 2}, "Mars": {"house_1": 5, "house_2": 3, "house_3": 4, "house_4": 6, "house_5": 2, "house_6": 2, "house_7": 7, "house_8": 2, "house_9": 6, "house_10": 6, "house_11": 5, "house_12": 1}, "Moon": {"house_1": 4, "house_2": 4, "house_3": 1, "house_4": 4, "house_5": 7, "house_6": 4, "house_7": 8, "house_8": 5, "house_9": 1, "house_10": 3, "house_11": 7, "house_12": 6}, "Venus": {"house_1": 3, "house_2": 4, "house_3": 3, "house_4": 8, "house_5": 7, "house_6": 5, "house_7": 4, "house_8": 6, "house_9": 1, "house_10": 4, "house_11": 1, "house_12": 6}, "Saturn": {"house_1": 7, "house_2": 5, "house_3": 2, "house_4": 4, "house_5": 6, "house_6": 4, "house_7": 8, "house_8": 7, "house_9": 8, "house_10": 3, "house_11": 5, "house_12": 3}, "Jupiter": {"house_1": 4, "house_2": 2, "house_3": 7, "house_4": 5, "house_5": 8, "house_6": 6, "house_7": 3, "house_8": 6, "house_9": 6, "house_10": 4, "house_11": 5, "house_12": 2}, "Mercury": {"house_1": 8, "house_2": 2, "house_3": 7, "house_4": 2, "house_5": 5, "house_6": 6, "house_7": 4, "house_8": 2, "house_9": 1, "house_10": 4, "house_11": 5, "house_12": 2}}, "lagna_degree": 17.4, "nakshatra_pada": 2, "reliability_score": 0.75}	2026-03-22 05:10:32.347543	2026-03-22 05:10:32.347543
4	7	Praveen Kumar Ponnam	1978-08-15	12:45:00	Karimnagar, Telangana	\N	\N	Lahiri	birth_certificate	{"lagna": "Sagittarius", "yogas": [{"name": "Gaja-Kesari", "houses": [1, 7], "strength": "strong"}, {"name": "Hamsa", "strength": "moderate"}], "houses": {"1": {"sign": "Sagittarius", "planets": []}, "2": {"sign": "Capricorn", "planets": []}, "3": {"sign": "Aquarius", "planets": ["Moon", "Rahu"]}, "4": {"sign": "Pisces", "planets": []}, "5": {"sign": "Aries", "planets": ["Venus", "Saturn", "Ketu"]}, "6": {"sign": "Taurus", "planets": ["Sun"]}, "7": {"sign": "Gemini", "planets": ["Jupiter"]}, "8": {"sign": "Cancer", "planets": []}, "9": {"sign": "Leo", "planets": []}, "10": {"sign": "Virgo", "planets": []}, "11": {"sign": "Libra", "planets": ["Mars"]}, "12": {"sign": "Scorpio", "planets": ["Mercury"]}}, "planets": {"Sun": {"pada": 1, "sign": "Taurus", "degree": 10.57, "sign_num": 2, "longitude": 40.57, "nakshatra": "Rohini"}, "Ketu": {"pada": 4, "sign": "Aries", "degree": 10.9, "sign_num": 1, "longitude": 10.9, "nakshatra": "Ashwini"}, "Mars": {"pada": 1, "sign": "Libra", "degree": 7.23, "sign_num": 7, "longitude": 187.23, "nakshatra": "Swati"}, "Moon": {"pada": 1, "sign": "Aquarius", "degree": 25.27, "sign_num": 11, "longitude": 325.27, "nakshatra": "Purva Bhadrapada"}, "Rahu": {"pada": 1, "sign": "Aquarius", "degree": 17.5, "sign_num": 11, "longitude": 317.5, "nakshatra": "Shatabhisha"}, "Lagna": {"sign": "Sagittarius", "degree": 8.23, "sign_num": 9}, "Venus": {"pada": 4, "sign": "Aries", "degree": 28.57, "sign_num": 1, "longitude": 28.57, "nakshatra": "Krittika"}, "Saturn": {"pada": 2, "sign": "Aries", "degree": 7.88, "sign_num": 1, "longitude": 7.88, "nakshatra": "Ashwini"}, "Jupiter": {"pada": 1, "sign": "Gemini", "degree": 20.0, "sign_num": 3, "longitude": 80.0, "nakshatra": "Punarvasu"}, "Mercury": {"pada": 4, "sign": "Scorpio", "degree": 26.56, "sign_num": 8, "longitude": 236.56, "nakshatra": "Jyeshtha"}}, "shadbala": {"Sun": 100.4, "Ketu": 113.9, "Mars": 77.9, "Moon": 80.0, "Rahu": 128.4, "Venus": 85.1, "Saturn": 98.3, "Jupiter": 136.0, "Mercury": 84.8}, "nakshatra": "Purva Bhadrapada", "active_dasha": {"end": "2026-01", "start": "2023-04", "maha_dasha": "Mercury", "antar_dasha": "Ketu"}, "ashtakavarga": {"Sun": {"house_1": 2, "house_2": 1, "house_3": 5, "house_4": 4, "house_5": 4, "house_6": 3, "house_7": 2, "house_8": 2, "house_9": 7, "house_10": 1, "house_11": 1, "house_12": 2}, "Mars": {"house_1": 5, "house_2": 3, "house_3": 4, "house_4": 6, "house_5": 2, "house_6": 2, "house_7": 7, "house_8": 2, "house_9": 6, "house_10": 6, "house_11": 5, "house_12": 1}, "Moon": {"house_1": 4, "house_2": 4, "house_3": 1, "house_4": 4, "house_5": 7, "house_6": 4, "house_7": 8, "house_8": 5, "house_9": 1, "house_10": 3, "house_11": 7, "house_12": 6}, "Venus": {"house_1": 3, "house_2": 4, "house_3": 3, "house_4": 8, "house_5": 7, "house_6": 5, "house_7": 4, "house_8": 6, "house_9": 1, "house_10": 4, "house_11": 1, "house_12": 6}, "Saturn": {"house_1": 7, "house_2": 5, "house_3": 2, "house_4": 4, "house_5": 6, "house_6": 4, "house_7": 8, "house_8": 7, "house_9": 8, "house_10": 3, "house_11": 5, "house_12": 3}, "Jupiter": {"house_1": 4, "house_2": 2, "house_3": 7, "house_4": 5, "house_5": 8, "house_6": 6, "house_7": 3, "house_8": 6, "house_9": 6, "house_10": 4, "house_11": 5, "house_12": 2}, "Mercury": {"house_1": 8, "house_2": 2, "house_3": 7, "house_4": 2, "house_5": 5, "house_6": 6, "house_7": 4, "house_8": 2, "house_9": 1, "house_10": 4, "house_11": 5, "house_12": 2}}, "lagna_degree": 8.23, "nakshatra_pada": 1, "reliability_score": 0.75}	2026-03-22 05:14:25.467949	2026-03-22 05:14:25.467949
5	10	Praveen Kumar Ponnam	1978-08-15	12:45:00	Karimnagar, Telangana, India	\N	\N	Lahiri	birth_certificate	{"lagna": "Scorpio", "yogas": [{"name": "Nipuna", "strength": "moderate"}], "houses": {"1": {"sign": "Scorpio", "planets": []}, "2": {"sign": "Sagittarius", "planets": ["Moon"]}, "3": {"sign": "Capricorn", "planets": []}, "4": {"sign": "Aquarius", "planets": []}, "5": {"sign": "Pisces", "planets": ["Ketu"]}, "6": {"sign": "Aries", "planets": []}, "7": {"sign": "Taurus", "planets": []}, "8": {"sign": "Gemini", "planets": []}, "9": {"sign": "Cancer", "planets": ["Sun", "Jupiter"]}, "10": {"sign": "Leo", "planets": ["Mercury", "Saturn"]}, "11": {"sign": "Virgo", "planets": ["Mars", "Venus", "Rahu"]}, "12": {"sign": "Libra", "planets": []}}, "planets": {"Sun": {"pada": 4, "sign": "Cancer", "degree": 28.5569, "sign_num": 4, "longitude": 118.5569, "nakshatra": "Ashlesha"}, "Ketu": {"pada": 1, "sign": "Pisces", "degree": 5.0126, "sign_num": 12, "longitude": 335.0126, "nakshatra": "Uttara Bhadrapada"}, "Mars": {"pada": 1, "sign": "Virgo", "degree": 13.2692, "sign_num": 6, "longitude": 163.2692, "nakshatra": "Hasta"}, "Moon": {"pada": 1, "sign": "Sagittarius", "degree": 14.5672, "sign_num": 9, "longitude": 254.5672, "nakshatra": "Purva Ashadha"}, "Rahu": {"pada": 3, "sign": "Virgo", "degree": 5.0126, "sign_num": 6, "longitude": 155.0126, "nakshatra": "Uttara Phalguni"}, "Lagna": {"pada": 4, "sign": "Scorpio", "degree": 3.209, "sign_num": 8, "longitude": 213.209, "nakshatra": "Vishakha"}, "Venus": {"pada": 2, "sign": "Virgo", "degree": 14.0242, "sign_num": 6, "longitude": 164.0242, "nakshatra": "Hasta"}, "Saturn": {"pada": 3, "sign": "Leo", "degree": 8.8619, "sign_num": 5, "longitude": 128.8619, "nakshatra": "Magha"}, "Jupiter": {"pada": 4, "sign": "Cancer", "degree": 2.1752, "sign_num": 4, "longitude": 92.1752, "nakshatra": "Punarvasu"}, "Mercury": {"pada": 2, "sign": "Leo", "degree": 4.9361, "sign_num": 5, "longitude": 124.9361, "nakshatra": "Magha"}}, "geocoded": {"tz": 5.5, "lat": 18.4386, "lon": 79.1288}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 100.0, "Rahu": 100.0, "Venus": 60.0, "Saturn": 100.0, "Jupiter": 160.0, "Mercury": 100.0}, "nakshatra": "Purva Ashadha", "active_dasha": {"end": "2037-08", "start": "2019-08", "maha_dasha": "Rahu", "antar_dasha": "Jupiter"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mars": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Moon": {"house_1": 4, "house_2": 6, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mercury": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}}, "lagna_degree": 3.209, "nakshatra_pada": 1, "lagna_nakshatra": "Vishakha", "reliability_score": 0.92}	2026-03-22 05:24:09.16387	2026-03-22 05:24:09.16387
7	14	\N	1978-08-15	12:45:00	karimnagar	\N	\N	Lahiri	birth_certificate	{"lagna": "Scorpio", "yogas": [{"name": "Nipuna", "strength": "moderate"}], "houses": {"1": {"sign": "Scorpio", "planets": []}, "2": {"sign": "Sagittarius", "planets": ["Moon"]}, "3": {"sign": "Capricorn", "planets": []}, "4": {"sign": "Aquarius", "planets": []}, "5": {"sign": "Pisces", "planets": ["Ketu"]}, "6": {"sign": "Aries", "planets": []}, "7": {"sign": "Taurus", "planets": []}, "8": {"sign": "Gemini", "planets": []}, "9": {"sign": "Cancer", "planets": ["Sun", "Jupiter"]}, "10": {"sign": "Leo", "planets": ["Mercury", "Saturn"]}, "11": {"sign": "Virgo", "planets": ["Mars", "Venus", "Rahu"]}, "12": {"sign": "Libra", "planets": []}}, "planets": {"Sun": {"pada": 4, "sign": "Cancer", "degree": 28.5569, "sign_num": 4, "longitude": 118.5569, "nakshatra": "Ashlesha"}, "Ketu": {"pada": 1, "sign": "Pisces", "degree": 5.0126, "sign_num": 12, "longitude": 335.0126, "nakshatra": "Uttara Bhadrapada"}, "Mars": {"pada": 1, "sign": "Virgo", "degree": 13.2692, "sign_num": 6, "longitude": 163.2692, "nakshatra": "Hasta"}, "Moon": {"pada": 1, "sign": "Sagittarius", "degree": 14.5672, "sign_num": 9, "longitude": 254.5672, "nakshatra": "Purva Ashadha"}, "Rahu": {"pada": 3, "sign": "Virgo", "degree": 5.0126, "sign_num": 6, "longitude": 155.0126, "nakshatra": "Uttara Phalguni"}, "Lagna": {"pada": 4, "sign": "Scorpio", "degree": 3.209, "sign_num": 8, "longitude": 213.209, "nakshatra": "Vishakha"}, "Venus": {"pada": 2, "sign": "Virgo", "degree": 14.0242, "sign_num": 6, "longitude": 164.0242, "nakshatra": "Hasta"}, "Saturn": {"pada": 3, "sign": "Leo", "degree": 8.8619, "sign_num": 5, "longitude": 128.8619, "nakshatra": "Magha"}, "Jupiter": {"pada": 4, "sign": "Cancer", "degree": 2.1752, "sign_num": 4, "longitude": 92.1752, "nakshatra": "Punarvasu"}, "Mercury": {"pada": 2, "sign": "Leo", "degree": 4.9361, "sign_num": 5, "longitude": 124.9361, "nakshatra": "Magha"}}, "geocoded": {"tz": 5.5, "lat": 18.4386, "lon": 79.1288}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 100.0, "Rahu": 100.0, "Venus": 60.0, "Saturn": 100.0, "Jupiter": 160.0, "Mercury": 100.0}, "nakshatra": "Purva Ashadha", "active_dasha": {"end": "2037-08", "start": "2019-08", "maha_dasha": "Rahu", "antar_dasha": "Jupiter"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mars": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Moon": {"house_1": 4, "house_2": 6, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mercury": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}}, "lagna_degree": 3.209, "nakshatra_pada": 1, "lagna_nakshatra": "Vishakha", "reliability_score": 0.92}	2026-03-22 05:46:44.039343	2026-03-22 05:46:44.039343
8	16	\N	1978-08-15	12:45:00	karimnagar	\N	\N	Lahiri	birth_certificate	{"lagna": "Scorpio", "yogas": [{"name": "Nipuna", "strength": "moderate"}], "houses": {"1": {"sign": "Scorpio", "planets": []}, "2": {"sign": "Sagittarius", "planets": ["Moon"]}, "3": {"sign": "Capricorn", "planets": []}, "4": {"sign": "Aquarius", "planets": []}, "5": {"sign": "Pisces", "planets": ["Ketu"]}, "6": {"sign": "Aries", "planets": []}, "7": {"sign": "Taurus", "planets": []}, "8": {"sign": "Gemini", "planets": []}, "9": {"sign": "Cancer", "planets": ["Sun", "Jupiter"]}, "10": {"sign": "Leo", "planets": ["Mercury", "Saturn"]}, "11": {"sign": "Virgo", "planets": ["Mars", "Venus", "Rahu"]}, "12": {"sign": "Libra", "planets": []}}, "planets": {"Sun": {"pada": 4, "sign": "Cancer", "degree": 28.5569, "sign_num": 4, "longitude": 118.5569, "nakshatra": "Ashlesha"}, "Ketu": {"pada": 1, "sign": "Pisces", "degree": 5.0126, "sign_num": 12, "longitude": 335.0126, "nakshatra": "Uttara Bhadrapada"}, "Mars": {"pada": 1, "sign": "Virgo", "degree": 13.2692, "sign_num": 6, "longitude": 163.2692, "nakshatra": "Hasta"}, "Moon": {"pada": 1, "sign": "Sagittarius", "degree": 14.5672, "sign_num": 9, "longitude": 254.5672, "nakshatra": "Purva Ashadha"}, "Rahu": {"pada": 3, "sign": "Virgo", "degree": 5.0126, "sign_num": 6, "longitude": 155.0126, "nakshatra": "Uttara Phalguni"}, "Lagna": {"pada": 4, "sign": "Scorpio", "degree": 3.209, "sign_num": 8, "longitude": 213.209, "nakshatra": "Vishakha"}, "Venus": {"pada": 2, "sign": "Virgo", "degree": 14.0242, "sign_num": 6, "longitude": 164.0242, "nakshatra": "Hasta"}, "Saturn": {"pada": 3, "sign": "Leo", "degree": 8.8619, "sign_num": 5, "longitude": 128.8619, "nakshatra": "Magha"}, "Jupiter": {"pada": 4, "sign": "Cancer", "degree": 2.1752, "sign_num": 4, "longitude": 92.1752, "nakshatra": "Punarvasu"}, "Mercury": {"pada": 2, "sign": "Leo", "degree": 4.9361, "sign_num": 5, "longitude": 124.9361, "nakshatra": "Magha"}}, "geocoded": {"tz": 5.5, "lat": 18.4386, "lon": 79.1288}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 100.0, "Rahu": 100.0, "Venus": 60.0, "Saturn": 100.0, "Jupiter": 160.0, "Mercury": 100.0}, "nakshatra": "Purva Ashadha", "active_dasha": {"end": "2037-08", "start": "2019-08", "maha_dasha": "Rahu", "antar_dasha": "Jupiter"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mars": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Moon": {"house_1": 4, "house_2": 6, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mercury": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}}, "lagna_degree": 3.209, "nakshatra_pada": 1, "lagna_nakshatra": "Vishakha", "reliability_score": 0.92}	2026-03-22 05:54:23.377865	2026-03-22 05:54:23.377865
9	17	\N	1978-08-15	12:45:00	karimnagar	\N	\N	Raman	birth_certificate	{"lagna": "Scorpio", "yogas": [{"name": "Budha-Aditya", "strength": "moderate"}], "houses": {"1": {"sign": "Scorpio", "planets": []}, "2": {"sign": "Sagittarius", "planets": ["Moon"]}, "3": {"sign": "Capricorn", "planets": []}, "4": {"sign": "Aquarius", "planets": []}, "5": {"sign": "Pisces", "planets": ["Ketu"]}, "6": {"sign": "Aries", "planets": []}, "7": {"sign": "Taurus", "planets": []}, "8": {"sign": "Gemini", "planets": []}, "9": {"sign": "Cancer", "planets": ["Jupiter"]}, "10": {"sign": "Leo", "planets": ["Sun", "Mercury", "Saturn"]}, "11": {"sign": "Virgo", "planets": ["Mars", "Venus", "Rahu"]}, "12": {"sign": "Libra", "planets": []}}, "planets": {"Sun": {"pada": 1, "sign": "Leo", "degree": 0.0032, "sign_num": 5, "longitude": 120.0032, "nakshatra": "Magha"}, "Ketu": {"pada": 1, "sign": "Pisces", "degree": 6.4589, "sign_num": 12, "longitude": 336.4589, "nakshatra": "Uttara Bhadrapada"}, "Mars": {"pada": 2, "sign": "Virgo", "degree": 14.7155, "sign_num": 6, "longitude": 164.7155, "nakshatra": "Hasta"}, "Moon": {"pada": 1, "sign": "Sagittarius", "degree": 16.0135, "sign_num": 9, "longitude": 256.0135, "nakshatra": "Purva Ashadha"}, "Rahu": {"pada": 3, "sign": "Virgo", "degree": 6.4589, "sign_num": 6, "longitude": 156.4589, "nakshatra": "Uttara Phalguni"}, "Lagna": {"pada": 1, "sign": "Scorpio", "degree": 4.6553, "sign_num": 8, "longitude": 214.6553, "nakshatra": "Anuradha"}, "Venus": {"pada": 2, "sign": "Virgo", "degree": 15.4705, "sign_num": 6, "longitude": 165.4705, "nakshatra": "Hasta"}, "Saturn": {"pada": 4, "sign": "Leo", "degree": 10.3082, "sign_num": 5, "longitude": 130.3082, "nakshatra": "Magha"}, "Jupiter": {"pada": 1, "sign": "Cancer", "degree": 3.6215, "sign_num": 4, "longitude": 93.6215, "nakshatra": "Pushya"}, "Mercury": {"pada": 2, "sign": "Leo", "degree": 6.3824, "sign_num": 5, "longitude": 126.3824, "nakshatra": "Magha"}}, "geocoded": {"tz": 5.5, "lat": 18.4386, "lon": 79.1288}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 100.0, "Rahu": 100.0, "Venus": 60.0, "Saturn": 100.0, "Jupiter": 160.0, "Mercury": 100.0}, "nakshatra": "Purva Ashadha", "active_dasha": {"end": "2034-08", "start": "2016-08", "maha_dasha": "Rahu", "antar_dasha": "Jupiter"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}, "Mars": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Moon": {"house_1": 4, "house_2": 6, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mercury": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}}, "lagna_degree": 4.6553, "nakshatra_pada": 1, "lagna_nakshatra": "Anuradha", "reliability_score": 0.92}	2026-03-22 05:54:23.442321	2026-03-22 05:54:23.442321
6	12	praveen	1978-07-15	12:45:00	karimnagar	\N	\N	Lahiri	birth_certificate	{"lagna": "Libra", "yogas": [{"name": "Nipuna", "strength": "moderate"}], "houses": {"1": {"sign": "Libra", "planets": ["Moon"]}, "2": {"sign": "Scorpio", "planets": []}, "3": {"sign": "Sagittarius", "planets": []}, "4": {"sign": "Capricorn", "planets": []}, "5": {"sign": "Aquarius", "planets": []}, "6": {"sign": "Pisces", "planets": ["Ketu"]}, "7": {"sign": "Aries", "planets": []}, "8": {"sign": "Taurus", "planets": []}, "9": {"sign": "Gemini", "planets": ["Sun", "Jupiter"]}, "10": {"sign": "Cancer", "planets": ["Mercury"]}, "11": {"sign": "Leo", "planets": ["Mars", "Venus", "Saturn"]}, "12": {"sign": "Virgo", "planets": ["Rahu"]}}, "planets": {"Sun": {"pada": 3, "sign": "Gemini", "house": 9, "degree": 28.8992, "dignity": "", "sign_num": 3, "longitude": 88.8992, "nakshatra": "Punarvasu"}, "Ketu": {"pada": 1, "sign": "Pisces", "house": 6, "degree": 6.6554, "dignity": "", "sign_num": 12, "longitude": 336.6554, "nakshatra": "Uttara Bhadrapada"}, "Mars": {"pada": 4, "sign": "Leo", "house": 11, "degree": 24.2704, "dignity": "", "sign_num": 5, "longitude": 144.2704, "nakshatra": "Purva Phalguni"}, "Moon": {"pada": 1, "sign": "Libra", "house": 1, "degree": 21.9954, "dignity": "", "sign_num": 7, "longitude": 201.9954, "nakshatra": "Vishakha"}, "Rahu": {"pada": 3, "sign": "Virgo", "house": 12, "degree": 6.6554, "dignity": "", "sign_num": 6, "longitude": 156.6554, "nakshatra": "Uttara Phalguni"}, "Lagna": {"pada": 4, "sign": "Libra", "house": 1, "degree": 5.4014, "sign_num": 7, "longitude": 185.4014, "nakshatra": "Chitra"}, "Venus": {"pada": 4, "sign": "Leo", "house": 11, "degree": 10.0946, "dignity": "", "sign_num": 5, "longitude": 130.0946, "nakshatra": "Magha"}, "Saturn": {"pada": 2, "sign": "Leo", "house": 11, "degree": 5.1618, "dignity": "", "sign_num": 5, "longitude": 125.1618, "nakshatra": "Magha"}, "Jupiter": {"pada": 2, "sign": "Gemini", "house": 9, "degree": 25.358, "dignity": "", "sign_num": 3, "longitude": 85.358, "nakshatra": "Punarvasu"}, "Mercury": {"pada": 3, "sign": "Cancer", "house": 10, "degree": 24.7926, "dignity": "", "sign_num": 4, "longitude": 114.7926, "nakshatra": "Ashlesha"}}, "geocoded": {"tz": 5.5, "lat": 18.4386, "lon": 79.1288}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 100.0, "Rahu": 100.0, "Venus": 100.0, "Saturn": 100.0, "Jupiter": 100.0, "Mercury": 100.0}, "nakshatra": "Vishakha", "active_dasha": {"end": "2028-02", "start": "2011-02", "antar_end": "2028-02", "maha_dasha": "Mercury", "antar_dasha": "Saturn", "antar_start": "2025-06"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mars": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Moon": {"house_1": 6, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 6, "house_10": 4, "house_11": 4, "house_12": 4}, "Mercury": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 6, "house_11": 4, "house_12": 4}}, "lagna_degree": 5.4014, "nakshatra_pada": 1, "lagna_nakshatra": "Chitra", "reliability_score": 0.92}	2026-03-22 05:32:15.092653	2026-03-22 11:56:49.951992
10	24	Test User	1980-09-15	07:30:00	Hyderabad, India	\N	\N	lahiri	certain	{"lagna": "Virgo", "yogas": [{"name": "Gaja-Kesari", "houses": [8, 5], "strength": "strong"}], "houses": {"1": {"sign": "Virgo", "planets": ["Mercury", "Saturn"]}, "2": {"sign": "Libra", "planets": ["Mars"]}, "3": {"sign": "Scorpio", "planets": ["Moon"]}, "4": {"sign": "Sagittarius", "planets": []}, "5": {"sign": "Capricorn", "planets": ["Ketu"]}, "6": {"sign": "Aquarius", "planets": []}, "7": {"sign": "Pisces", "planets": []}, "8": {"sign": "Aries", "planets": []}, "9": {"sign": "Taurus", "planets": []}, "10": {"sign": "Gemini", "planets": []}, "11": {"sign": "Cancer", "planets": ["Venus", "Rahu"]}, "12": {"sign": "Leo", "planets": ["Sun", "Jupiter"]}}, "planets": {"Sun": {"pada": 1, "sign": "Leo", "house": 12, "degree": 28.7995, "dignity": "own", "sign_num": 5, "longitude": 148.7995, "nakshatra": "Uttara Phalguni"}, "Ketu": {"pada": 1, "sign": "Capricorn", "house": 5, "degree": 24.6443, "dignity": "", "sign_num": 10, "longitude": 294.6443, "nakshatra": "Dhanishtha"}, "Mars": {"pada": 4, "sign": "Libra", "house": 2, "degree": 17.5658, "dignity": "", "sign_num": 7, "longitude": 197.5658, "nakshatra": "Swati"}, "Moon": {"pada": 4, "sign": "Scorpio", "house": 3, "degree": 0.6677, "dignity": "debilitated", "sign_num": 8, "longitude": 210.6677, "nakshatra": "Vishakha"}, "Rahu": {"pada": 3, "sign": "Cancer", "house": 11, "degree": 24.6443, "dignity": "", "sign_num": 4, "longitude": 114.6443, "nakshatra": "Ashlesha"}, "Lagna": {"pada": 3, "sign": "Virgo", "house": 1, "degree": 18.5615, "sign_num": 6, "longitude": 168.5615, "nakshatra": "Hasta"}, "Venus": {"pada": 4, "sign": "Cancer", "house": 11, "degree": 14.2204, "dignity": "", "sign_num": 4, "longitude": 104.2204, "nakshatra": "Pushya"}, "Saturn": {"pada": 3, "sign": "Virgo", "house": 1, "degree": 5.6267, "dignity": "", "sign_num": 6, "longitude": 155.6267, "nakshatra": "Uttara Phalguni"}, "Jupiter": {"pada": 1, "sign": "Leo", "house": 12, "degree": 27.5338, "dignity": "", "sign_num": 5, "longitude": 147.5338, "nakshatra": "Uttara Phalguni"}, "Mercury": {"pada": 2, "sign": "Virgo", "house": 1, "degree": 14.5905, "dignity": "exalted", "sign_num": 6, "longitude": 164.5905, "nakshatra": "Hasta"}}, "geocoded": {"tz": 5.5, "lat": 17.385, "lon": 78.4867}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 60.0, "Rahu": 100.0, "Venus": 100.0, "Saturn": 100.0, "Jupiter": 100.0, "Mercury": 160.0}, "nakshatra": "Vishakha", "active_dasha": {"end": "2026-11", "start": "2019-11", "antar_end": "2026-11", "maha_dasha": "Ketu", "antar_dasha": "Mercury", "antar_start": "2025-11"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 6}, "Mars": {"house_1": 4, "house_2": 6, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Moon": {"house_1": 4, "house_2": 4, "house_3": 6, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 6, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 6}, "Mercury": {"house_1": 6, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}}, "lagna_degree": 18.5615, "nakshatra_pada": 4, "lagna_nakshatra": "Hasta", "reliability_score": 0.92}	2026-03-22 12:13:01.460417	2026-03-22 12:13:01.460417
11	27	E2E Test	1980-09-15	07:30:00	Hyderabad, India	\N	\N	lahiri	birth_certificate	{"lagna": "Virgo", "yogas": [{"name": "Gaja-Kesari", "houses": [8, 5], "strength": "strong"}], "houses": {"1": {"sign": "Virgo", "planets": ["Mercury", "Saturn"]}, "2": {"sign": "Libra", "planets": ["Mars"]}, "3": {"sign": "Scorpio", "planets": ["Moon"]}, "4": {"sign": "Sagittarius", "planets": []}, "5": {"sign": "Capricorn", "planets": ["Ketu"]}, "6": {"sign": "Aquarius", "planets": []}, "7": {"sign": "Pisces", "planets": []}, "8": {"sign": "Aries", "planets": []}, "9": {"sign": "Taurus", "planets": []}, "10": {"sign": "Gemini", "planets": []}, "11": {"sign": "Cancer", "planets": ["Venus", "Rahu"]}, "12": {"sign": "Leo", "planets": ["Sun", "Jupiter"]}}, "planets": {"Sun": {"pada": 1, "sign": "Leo", "house": 12, "degree": 28.7995, "dignity": "own", "sign_num": 5, "longitude": 148.7995, "nakshatra": "Uttara Phalguni"}, "Ketu": {"pada": 1, "sign": "Capricorn", "house": 5, "degree": 24.6443, "dignity": "", "sign_num": 10, "longitude": 294.6443, "nakshatra": "Dhanishtha"}, "Mars": {"pada": 4, "sign": "Libra", "house": 2, "degree": 17.5658, "dignity": "", "sign_num": 7, "longitude": 197.5658, "nakshatra": "Swati"}, "Moon": {"pada": 4, "sign": "Scorpio", "house": 3, "degree": 0.6677, "dignity": "debilitated", "sign_num": 8, "longitude": 210.6677, "nakshatra": "Vishakha"}, "Rahu": {"pada": 3, "sign": "Cancer", "house": 11, "degree": 24.6443, "dignity": "", "sign_num": 4, "longitude": 114.6443, "nakshatra": "Ashlesha"}, "Lagna": {"pada": 3, "sign": "Virgo", "house": 1, "degree": 18.5615, "sign_num": 6, "longitude": 168.5615, "nakshatra": "Hasta"}, "Venus": {"pada": 4, "sign": "Cancer", "house": 11, "degree": 14.2204, "dignity": "", "sign_num": 4, "longitude": 104.2204, "nakshatra": "Pushya"}, "Saturn": {"pada": 3, "sign": "Virgo", "house": 1, "degree": 5.6267, "dignity": "", "sign_num": 6, "longitude": 155.6267, "nakshatra": "Uttara Phalguni"}, "Jupiter": {"pada": 1, "sign": "Leo", "house": 12, "degree": 27.5338, "dignity": "", "sign_num": 5, "longitude": 147.5338, "nakshatra": "Uttara Phalguni"}, "Mercury": {"pada": 2, "sign": "Virgo", "house": 1, "degree": 14.5905, "dignity": "exalted", "sign_num": 6, "longitude": 164.5905, "nakshatra": "Hasta"}}, "geocoded": {"tz": 5.5, "lat": 17.385, "lon": 78.4867}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 60.0, "Rahu": 100.0, "Venus": 100.0, "Saturn": 100.0, "Jupiter": 100.0, "Mercury": 160.0}, "nakshatra": "Vishakha", "active_dasha": {"end": "2026-11", "start": "2019-11", "antar_end": "2026-11", "maha_dasha": "Ketu", "antar_dasha": "Mercury", "antar_start": "2025-11"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 6}, "Mars": {"house_1": 4, "house_2": 6, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Moon": {"house_1": 4, "house_2": 4, "house_3": 6, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 6, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 6}, "Mercury": {"house_1": 6, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}}, "lagna_degree": 18.5615, "nakshatra_pada": 4, "lagna_nakshatra": "Hasta", "reliability_score": 0.92}	2026-03-22 12:28:52.104793	2026-03-22 12:28:52.104793
12	28	Verify	1980-09-15	07:30:00	Hyderabad, India	\N	\N	Lahiri	birth_certificate	{"lagna": "Virgo", "yogas": [{"name": "Gaja-Kesari", "houses": [8, 5], "strength": "strong"}], "houses": {"1": {"sign": "Virgo", "planets": ["Mercury", "Saturn"]}, "2": {"sign": "Libra", "planets": ["Mars"]}, "3": {"sign": "Scorpio", "planets": ["Moon"]}, "4": {"sign": "Sagittarius", "planets": []}, "5": {"sign": "Capricorn", "planets": ["Ketu"]}, "6": {"sign": "Aquarius", "planets": []}, "7": {"sign": "Pisces", "planets": []}, "8": {"sign": "Aries", "planets": []}, "9": {"sign": "Taurus", "planets": []}, "10": {"sign": "Gemini", "planets": []}, "11": {"sign": "Cancer", "planets": ["Venus", "Rahu"]}, "12": {"sign": "Leo", "planets": ["Sun", "Jupiter"]}}, "planets": {"Sun": {"pada": 1, "sign": "Leo", "house": 12, "degree": 28.7995, "dignity": "own", "sign_num": 5, "longitude": 148.7995, "nakshatra": "Uttara Phalguni"}, "Ketu": {"pada": 1, "sign": "Capricorn", "house": 5, "degree": 24.6443, "dignity": "", "sign_num": 10, "longitude": 294.6443, "nakshatra": "Dhanishtha"}, "Mars": {"pada": 4, "sign": "Libra", "house": 2, "degree": 17.5658, "dignity": "", "sign_num": 7, "longitude": 197.5658, "nakshatra": "Swati"}, "Moon": {"pada": 4, "sign": "Scorpio", "house": 3, "degree": 0.6677, "dignity": "debilitated", "sign_num": 8, "longitude": 210.6677, "nakshatra": "Vishakha"}, "Rahu": {"pada": 3, "sign": "Cancer", "house": 11, "degree": 24.6443, "dignity": "", "sign_num": 4, "longitude": 114.6443, "nakshatra": "Ashlesha"}, "Lagna": {"pada": 3, "sign": "Virgo", "house": 1, "degree": 18.5615, "sign_num": 6, "longitude": 168.5615, "nakshatra": "Hasta"}, "Venus": {"pada": 4, "sign": "Cancer", "house": 11, "degree": 14.2204, "dignity": "", "sign_num": 4, "longitude": 104.2204, "nakshatra": "Pushya"}, "Saturn": {"pada": 3, "sign": "Virgo", "house": 1, "degree": 5.6267, "dignity": "", "sign_num": 6, "longitude": 155.6267, "nakshatra": "Uttara Phalguni"}, "Jupiter": {"pada": 1, "sign": "Leo", "house": 12, "degree": 27.5338, "dignity": "", "sign_num": 5, "longitude": 147.5338, "nakshatra": "Uttara Phalguni"}, "Mercury": {"pada": 2, "sign": "Virgo", "house": 1, "degree": 14.5905, "dignity": "exalted", "sign_num": 6, "longitude": 164.5905, "nakshatra": "Hasta"}}, "geocoded": {"tz": 5.5, "lat": 17.385, "lon": 78.4867}, "shadbala": {"Sun": 100.0, "Ketu": 100.0, "Mars": 100.0, "Moon": 60.0, "Rahu": 100.0, "Venus": 100.0, "Saturn": 100.0, "Jupiter": 100.0, "Mercury": 160.0}, "nakshatra": "Vishakha", "active_dasha": {"end": "2026-11", "start": "2019-11", "antar_end": "2026-11", "maha_dasha": "Ketu", "antar_dasha": "Mercury", "antar_start": "2025-11"}, "ashtakavarga": {"Sun": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 6}, "Mars": {"house_1": 4, "house_2": 6, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Moon": {"house_1": 4, "house_2": 4, "house_3": 6, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Venus": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 6, "house_12": 4}, "Saturn": {"house_1": 6, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}, "Jupiter": {"house_1": 4, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 6}, "Mercury": {"house_1": 6, "house_2": 4, "house_3": 4, "house_4": 4, "house_5": 4, "house_6": 4, "house_7": 4, "house_8": 4, "house_9": 4, "house_10": 4, "house_11": 4, "house_12": 4}}, "lagna_degree": 18.5615, "nakshatra_pada": 4, "lagna_nakshatra": "Hasta", "reliability_score": 0.92}	2026-03-22 12:29:06.292858	2026-03-22 12:29:06.292858
\.


--
-- Data for Name: family_charts; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.family_charts (id, user_id, relation, dob, tob, pob, matrukaraka_match, pitrukaraka_match, trust_boost, created_at) FROM stdin;
\.


--
-- Data for Name: generated_patterns; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.generated_patterns (id, user_id, patterns, chart_hash, created_at) FROM stdin;
8	24	[{"id": 1, "axis": "Saturn H1 Virgo", "detail": "Saturn in the 1st demands discipline as the price of selfhood. Saturn in Virgo determines whether that discipline becomes armour or authentic authority.", "domain": "identity", "statement": "I have earned everything by working harder and longer than most people expect."}, {"id": 2, "axis": "Rahu H11 Cancer", "detail": "Rahu in the 11th amplifies desire for network-driven gains and extraordinary goals. Cancer shapes the source and nature of those windfalls.", "domain": "finances", "statement": "Large, unexpected gains have arrived at certain periods — but predictability in income has proven elusive."}, {"id": 3, "axis": "Moon H3 Scorpio [debilitated]", "detail": "Moon in the 3rd channels emotion into communication and short journeys. Scorpio and debilitated placement determine whether expression flows or becomes scattered.", "domain": "creative", "statement": "I process the world by writing, talking, or moving through it constantly."}, {"id": 4, "axis": "Sun H12 Leo [own]", "detail": "Sun in the 12th retreats from the spotlight. own-sign placement in Leo can mean hidden power, foreign connections, or a need to release ego.", "domain": "spirituality", "statement": "My deepest work happens behind the scenes — visibility has always felt complicated."}, {"id": 5, "axis": "Ketu H5 Capricorn", "detail": "Ketu in the 5th brings past-life mastery to creative and intellectual domains. Capricorn shapes the specific form of that subtle expertise.", "domain": "creative", "statement": "Creativity and intellect carry a quality of renunciation — as if I have visited this place before."}, {"id": 6, "axis": "Jupiter H12 Leo", "detail": "Jupiter in the 12th — sometimes called 'moksha karaka' — expands through withdrawal, spiritual practice, and foreign settings. in Leo shapes whether that pull liberates or disperses energy.", "domain": "spirituality", "statement": "Spiritual life, retreat, and expansive inner experience have always felt more real to me than most outer pursuits."}, {"id": 7, "axis": "Mars H2 Libra", "detail": "Mars in the 2nd brings competitive energy to accumulation and family. in Libra shapes whether that drive produces confident earning or impulsive spending.", "domain": "finances", "statement": "I pursue financial goals with unusual drive — scarcity has rarely been comfortable for me."}, {"id": 8, "axis": "Mercury H1 Virgo [exalted]", "detail": "Mercury in the 1st makes intellect and verbal agility central to identity. exalted in Virgo determines whether that sharpness serves or scatters the personality.", "domain": "identity", "statement": "The way I think and communicate is a core part of how others know me."}, {"id": 9, "axis": "Ketu Mahadasha | H5 Capricorn", "detail": "Ketu mahadasha activates renunciation, spiritual depth, and past-life themes. Its house shows where the letting-go is concentrated.", "domain": "spirituality", "statement": "Something is releasing its grip right now — what I once pursued feels less essential than I thought."}]	f35fc41059a8fd65	2026-03-22 12:27:12.966574+00
9	27	[{"id": 1, "axis": "Saturn H1 Virgo", "detail": "Saturn in the 1st demands discipline as the price of selfhood. Saturn in Virgo determines whether that discipline becomes armour or authentic authority.", "domain": "identity", "statement": "I have earned everything by working harder and longer than most people expect."}, {"id": 2, "axis": "Rahu H11 Cancer", "detail": "Rahu in the 11th amplifies desire for network-driven gains and extraordinary goals. Cancer shapes the source and nature of those windfalls.", "domain": "finances", "statement": "Large, unexpected gains have arrived at certain periods — but predictability in income has proven elusive."}, {"id": 3, "axis": "Moon H3 Scorpio [debilitated]", "detail": "Moon in the 3rd channels emotion into communication and short journeys. Scorpio and debilitated placement determine whether expression flows or becomes scattered.", "domain": "creative", "statement": "I process the world by writing, talking, or moving through it constantly."}, {"id": 4, "axis": "Sun H12 Leo [own]", "detail": "Sun in the 12th retreats from the spotlight. own-sign placement in Leo can mean hidden power, foreign connections, or a need to release ego.", "domain": "spirituality", "statement": "My deepest work happens behind the scenes — visibility has always felt complicated."}, {"id": 5, "axis": "Ketu H5 Capricorn", "detail": "Ketu in the 5th brings past-life mastery to creative and intellectual domains. Capricorn shapes the specific form of that subtle expertise.", "domain": "creative", "statement": "Creativity and intellect carry a quality of renunciation — as if I have visited this place before."}, {"id": 6, "axis": "Jupiter H12 Leo", "detail": "Jupiter in the 12th — sometimes called 'moksha karaka' — expands through withdrawal, spiritual practice, and foreign settings. in Leo shapes whether that pull liberates or disperses energy.", "domain": "spirituality", "statement": "Spiritual life, retreat, and expansive inner experience have always felt more real to me than most outer pursuits."}, {"id": 7, "axis": "Mars H2 Libra", "detail": "Mars in the 2nd brings competitive energy to accumulation and family. in Libra shapes whether that drive produces confident earning or impulsive spending.", "domain": "finances", "statement": "I pursue financial goals with unusual drive — scarcity has rarely been comfortable for me."}, {"id": 8, "axis": "Mercury H1 Virgo [exalted]", "detail": "Mercury in the 1st makes intellect and verbal agility central to identity. exalted in Virgo determines whether that sharpness serves or scatters the personality.", "domain": "identity", "statement": "The way I think and communicate is a core part of how others know me."}, {"id": 9, "axis": "Ketu Mahadasha | H5 Capricorn", "detail": "Ketu mahadasha activates renunciation, spiritual depth, and past-life themes. Its house shows where the letting-go is concentrated.", "domain": "spirituality", "statement": "Something is releasing its grip right now — what I once pursued feels less essential than I thought."}]	f35fc41059a8fd65	2026-03-22 12:28:53.187917+00
\.


--
-- Data for Name: observable_profiles; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.observable_profiles (id, user_id, version, career_function, industry, family_descriptors, health_markers, confirmed_events, created_at) FROM stdin;
1	5	1	\N	\N	{}	[]	[]	2026-03-22 05:10:59.073095
\.


--
-- Data for Name: pattern_responses; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.pattern_responses (id, user_id, card_id, direction, planetary_axis, indicator_added, trust_delta, created_at) FROM stdin;
1	7	1	right	Rahu/Ketu 2nd/8th	Rahu/Ketu 2nd/8th confirmed	12.00	2026-03-22 05:14:25.769536
2	7	2	right	Saturn/Rahu 10th	Saturn/Rahu 10th confirmed	12.00	2026-03-22 05:14:25.924609
3	7	3	right	Venus/Mars tension	Venus/Mars tension confirmed	12.00	2026-03-22 05:14:26.090112
4	7	4	right	Sun/Saturn opposition	Sun/Saturn opposition confirmed	12.00	2026-03-22 05:14:26.300592
5	7	5	right	Mars/6th house lord	Mars/6th house lord confirmed	12.00	2026-03-22 05:14:26.447491
6	7	6	right	Rahu 9th/12th	Rahu 9th/12th confirmed	12.00	2026-03-22 05:14:26.600418
7	7	7	right	8th house activation	8th house activation confirmed	12.00	2026-03-22 05:14:26.757059
8	7	8	right	Venus/5th house	Venus/5th house confirmed	12.00	2026-03-22 05:14:26.908209
9	7	9	right	4th/10th axis	4th/10th axis confirmed	12.00	2026-03-22 05:14:27.057742
10	12	1	right	Rahu/Ketu 2nd/8th	Rahu/Ketu 2nd/8th confirmed	12.00	2026-03-22 05:33:29.75072
11	12	2	up	Saturn/Rahu 10th	Saturn/Rahu 10th partial	8.00	2026-03-22 05:33:41.069084
12	12	3	right	Venus/Mars tension	Venus/Mars tension confirmed	12.00	2026-03-22 05:33:51.13867
13	12	4	right	Sun/Saturn opposition	Sun/Saturn opposition confirmed	12.00	2026-03-22 05:33:59.310316
14	12	5	left	Mars/6th house lord	Mars/6th house lord not matching	5.00	2026-03-22 05:34:04.83267
15	12	6	right	Rahu 9th/12th	Rahu 9th/12th confirmed	12.00	2026-03-22 05:34:11.59953
16	12	7	up	8th house activation	8th house activation partial	8.00	2026-03-22 05:34:21.869436
17	12	8	right	Venus/5th house	Venus/5th house confirmed	12.00	2026-03-22 05:34:26.789528
18	12	9	left	4th/10th axis	4th/10th axis not matching	5.00	2026-03-22 05:34:34.953602
19	12	10	right	Ketu/12th house	Ketu/12th house confirmed	12.00	2026-03-22 05:34:39.327923
20	12	11	up	7th house lord weakness	7th house lord weakness partial	8.00	2026-03-22 05:34:51.344055
21	12	12	up	Saturn/Moon rhythm	Saturn/Moon rhythm partial	8.00	2026-03-22 05:35:02.217073
22	12	1	up	Rahu/Ketu 2nd/8th	Rahu/Ketu 2nd/8th partial	8.00	2026-03-22 11:58:33.726624
23	12	7	up	8th house activation	8th house activation partial	8.00	2026-03-22 11:58:41.867924
24	12	13	up	2nd/11th lord affliction	2nd/11th lord affliction partial	8.00	2026-03-22 11:58:54.952452
25	12	1	right	Rahu/Ketu 2nd/8th	Rahu/Ketu 2nd/8th confirmed	12.00	2026-03-22 12:23:19.676717
26	12	2	right	Saturn/Rahu 10th	Saturn/Rahu 10th confirmed	12.00	2026-03-22 12:23:30.193
27	12	3	up	Venus/Mars tension	Venus/Mars tension partial	8.00	2026-03-22 12:23:46.1582
28	12	4	up	Sun/Saturn opposition	Sun/Saturn opposition partial	8.00	2026-03-22 12:23:55.416196
29	12	5	right	Mars/6th house lord	Mars/6th house lord confirmed	12.00	2026-03-22 12:24:02.926292
30	12	6	right	Rahu 9th/12th	Rahu 9th/12th confirmed	12.00	2026-03-22 12:24:12.853083
31	12	7	right	8th house activation	8th house activation confirmed	12.00	2026-03-22 12:24:21.530578
32	12	8	right	Venus/5th house	Venus/5th house confirmed	12.00	2026-03-22 12:24:28.959759
\.


--
-- Data for Name: predictions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.predictions (id, user_id, statement, yogas, citations, timing_window, confidence_score, status, outcome, notes, created_at) FROM stdin;
1	7	A significant transformation approaches in your professional sphere during this dasha period.	["Gaja-Kesari", "Hamsa"]	[{"text": "Brihat Parashara Hora Shastra", "verse": "Ch. 45", "principle": "Dasha activation"}]	{"end": "2027-06", "start": "2026-03"}	55.00	pending	\N	\N	2026-03-22 05:15:12.434169
2	12	A significant transformation approaches in your professional sphere during this dasha period.	["Nipuna"]	[{"text": "Brihat Parashara Hora Shastra", "verse": "Ch. 45", "principle": "Dasha activation"}]	{"end": "2027-06", "start": "2026-03"}	55.00	pending	\N	\N	2026-03-22 05:35:18.658968
3	12	A significant transformation approaches in your professional sphere during this dasha period.	["Nipuna"]	[{"text": "Brihat Parashara Hora Shastra", "verse": "Ch. 45", "principle": "Dasha activation"}]	{"end": "2027-06", "start": "2026-03"}	55.00	pending	\N	\N	2026-03-22 05:35:47.590813
4	12	A significant transformation approaches in your professional sphere during this dasha period.	["Budha-Aditya"]	[{"text": "Brihat Parashara Hora Shastra", "verse": "Ch. 45", "principle": "Dasha activation"}]	{"end": "2027-06", "start": "2026-03"}	55.00	pending	\N	\N	2026-03-22 11:55:42.433929
\.


--
-- Data for Name: timeline_events; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.timeline_events (id, user_id, event_type, event_year, body_part, context, dasha_period, validation_result, trust_delta, created_at) FROM stdin;
1	7	career	\N	\N	\N	Mercury Mahadasha (2023-04 – 2026-01)	{"match": false, "confidence": 0.6, "explanation": "Your career in 2020 partially aligns with your Mercury Mahadasha period."}	8.00	2026-03-22 05:14:27.229929
2	12	marriage	2001	\N	\N	Rahu Mahadasha (2019-08 – 2037-08)	{"match": false, "confidence": 0.6, "explanation": "Your marriage in 2001 partially aligns with your Rahu Mahadasha period."}	8.00	2026-03-22 05:32:54.315368
3	12	child_birth	2001	\N	\N	Rahu Mahadasha (2019-08 – 2037-08)	{"match": false, "confidence": 0.6, "explanation": "Your child_birth in 2001 partially aligns with your Rahu Mahadasha period."}	8.00	2026-03-22 05:33:02.418899
4	12	child_birth	2003	\N	\N	Rahu Mahadasha (2019-08 – 2037-08)	{"match": false, "confidence": 0.6, "explanation": "Your child_birth in 2003 partially aligns with your Rahu Mahadasha period."}	8.00	2026-03-22 05:33:11.663964
5	12	property	2012	\N	\N	Rahu Mahadasha (2019-08 – 2037-08)	{"match": false, "confidence": 0.6, "explanation": "Your property in 2012 partially aligns with your Rahu Mahadasha period."}	8.00	2026-03-22 05:33:19.446364
6	14	career	\N	\N	\N	Rahu Mahadasha (2019-08 – 2037-08)	{"match": true, "confidence": 0.6, "explanation": "Your career in 2020 partially aligns with your Rahu Mahadasha period."}	8.00	2026-03-22 05:46:44.160485
7	14	career	\N	\N	\N	Rahu Mahadasha (2019-08 – 2037-08)	{"match": true, "confidence": 0.6, "explanation": "Your career in 2020 partially aligns with your Rahu Mahadasha period."}	8.00	2026-03-22 05:46:49.363217
8	12	marriage	2002	\N	\N	Mercury Mahadasha (2011-02 – 2028-02)	{"match": false, "confidence": 0.6, "explanation": "Your marriage in 2002 partially aligns with your Mercury Mahadasha period."}	8.00	2026-03-22 11:57:27.708132
9	12	child_birth	2001	\N	\N	Mercury Mahadasha (2011-02 – 2028-02)	{"match": false, "confidence": 0.6, "explanation": "Your child_birth in 2001 partially aligns with your Mercury Mahadasha period."}	8.00	2026-03-22 11:57:40.553036
10	12	child_birth	2003	\N	\N	Mercury Mahadasha (2011-02 – 2028-02)	{"match": false, "confidence": 0.6, "explanation": "Your child_birth in 2003 partially aligns with your Mercury Mahadasha period."}	8.00	2026-03-22 11:57:50.696312
11	12	property	2012	\N	\N	Mercury Mahadasha (2011-02 – 2028-02)	{"match": true, "confidence": 0.6, "explanation": "Your property in 2012 partially aligns with your Mercury Mahadasha period."}	8.00	2026-03-22 11:58:03.060639
\.


--
-- Data for Name: trust_scores; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.trust_scores (id, user_id, score, confirmations, category, updated_at) FROM stdin;
1	3	10.00	0	birth_data	2026-03-22 04:36:38.061598
2	4	10.00	0	birth_data	2026-03-22 05:08:19.820516
3	5	10.00	0	birth_data	2026-03-22 05:10:32.353011
4	5	8.00	0	profile	2026-03-22 05:10:59.079028
5	7	10.00	0	birth_data	2026-03-22 05:14:25.471625
6	7	12.00	0	pattern_1	2026-03-22 05:14:25.77502
7	7	12.00	0	pattern_2	2026-03-22 05:14:25.92792
8	7	12.00	0	pattern_3	2026-03-22 05:14:26.093693
9	7	12.00	0	pattern_4	2026-03-22 05:14:26.304502
10	7	12.00	0	pattern_5	2026-03-22 05:14:26.450779
11	7	12.00	0	pattern_6	2026-03-22 05:14:26.603906
12	7	12.00	0	pattern_7	2026-03-22 05:14:26.760157
13	7	12.00	0	pattern_8	2026-03-22 05:14:26.911932
14	7	12.00	0	pattern_9	2026-03-22 05:14:27.061619
15	7	8.00	0	event_career	2026-03-22 05:14:27.233845
16	10	10.00	0	birth_data	2026-03-22 05:24:09.168216
29	12	5.00	0	pattern_9	2026-03-22 05:34:34.957039
30	12	12.00	0	pattern_10	2026-03-22 05:34:39.331218
31	12	8.00	0	pattern_11	2026-03-22 05:34:51.347266
32	12	8.00	0	pattern_12	2026-03-22 05:35:02.24657
33	14	10.00	0	birth_data	2026-03-22 05:46:44.044791
34	14	16.00	0	event_career	2026-03-22 05:46:49.367367
35	16	10.00	0	birth_data	2026-03-22 05:54:23.382563
36	17	10.00	0	birth_data	2026-03-22 05:54:23.446066
17	12	40.00	0	birth_data	2026-03-22 11:56:49.956483
18	12	16.00	0	event_marriage	2026-03-22 11:57:27.711959
19	12	24.00	0	event_child_birth	2026-03-22 11:57:50.700028
20	12	16.00	0	event_property	2026-03-22 11:58:03.064289
37	12	8.00	0	pattern_13	2026-03-22 11:58:54.982014
38	24	10.00	0	birth_data	2026-03-22 12:13:01.465392
21	12	32.00	0	pattern_1	2026-03-22 12:23:19.681874
22	12	20.00	0	pattern_2	2026-03-22 12:23:30.196827
23	12	20.00	0	pattern_3	2026-03-22 12:23:46.162217
24	12	20.00	0	pattern_4	2026-03-22 12:23:55.420875
25	12	17.00	0	pattern_5	2026-03-22 12:24:02.930554
26	12	24.00	0	pattern_6	2026-03-22 12:24:12.886092
27	12	28.00	0	pattern_7	2026-03-22 12:24:21.534466
28	12	24.00	0	pattern_8	2026-03-22 12:24:28.963366
39	27	10.00	0	birth_data	2026-03-22 12:28:52.119438
40	28	10.00	0	birth_data	2026-03-22 12:29:06.296835
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.users (id, session_id, created_at, updated_at) FROM stdin;
1	session_1774153993859_1062ix8yb	2026-03-22 04:33:13.997702	2026-03-22 04:33:13.997702
2	test_session_123	2026-03-22 04:33:45.867621	2026-03-22 04:33:45.867621
3	demo_test_001	2026-03-22 04:35:18.150971	2026-03-22 04:35:18.150971
4	praveen_test_001	2026-03-22 05:08:19.784466	2026-03-22 05:08:19.784466
5	praveen_test_002	2026-03-22 05:10:32.313707	2026-03-22 05:10:32.313707
6	session_1774156292691_wwxge8rsq	2026-03-22 05:11:32.757659	2026-03-22 05:11:32.757659
7	praveen_e2e_1774156465	2026-03-22 05:14:25.443362	2026-03-22 05:14:25.443362
8		2026-03-22 05:14:47.200704	2026-03-22 05:14:47.200704
9	praveen_swe_001	2026-03-22 05:23:36.819675	2026-03-22 05:23:36.819675
10	praveen_swe_002	2026-03-22 05:24:09.156352	2026-03-22 05:24:09.156352
11	session_1774157107879_ezb80mbie	2026-03-22 05:25:07.953808	2026-03-22 05:25:07.953808
12	session_1774157482799_2wp6k064l	2026-03-22 05:31:23.467559	2026-03-22 05:31:23.467559
13	session_1774158387849_1tbey1314	2026-03-22 05:46:27.969957	2026-03-22 05:46:27.969957
14	test_fix_123	2026-03-22 05:46:44.031983	2026-03-22 05:46:44.031983
15	session_1774158416998_en1lkvy2l	2026-03-22 05:46:57.055407	2026-03-22 05:46:57.055407
16	test_lahiri	2026-03-22 05:54:23.338748	2026-03-22 05:54:23.338748
17	test_raman	2026-03-22 05:54:23.438397	2026-03-22 05:54:23.438397
18	session_1774158877055_7phhphfv8	2026-03-22 05:54:37.133779	2026-03-22 05:54:37.133779
19	session_1774160244832_naobhsue9	2026-03-22 06:17:24.937081	2026-03-22 06:17:24.937081
20	session_1774161108892_ax9kvgatz	2026-03-22 06:31:48.992906	2026-03-22 06:31:48.992906
21	session_1774162982977_nds2ymt0p	2026-03-22 07:03:03.049086	2026-03-22 07:03:03.049086
22	test_session_verify	2026-03-22 07:03:13.270688	2026-03-22 07:03:13.270688
23	session_1774181059878_fpajwg7ra	2026-03-22 12:04:19.971577	2026-03-22 12:04:19.971577
24	test-pattern-001	2026-03-22 12:13:01.436635	2026-03-22 12:13:01.436635
25	test-pattern-fresh	2026-03-22 12:27:42.14021	2026-03-22 12:27:42.14021
26	e2e-test-1774182510	2026-03-22 12:28:31.619538	2026-03-22 12:28:31.619538
27	e2e-test-1774182532	2026-03-22 12:28:52.073891	2026-03-22 12:28:52.073891
28	verify-1774182546	2026-03-22 12:29:06.287929	2026-03-22 12:29:06.287929
29	session_1774182602150_8wzwitu6d	2026-03-22 12:30:02.237183	2026-03-22 12:30:02.237183
\.


--
-- Name: birth_data_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.birth_data_id_seq', 12, true);


--
-- Name: family_charts_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.family_charts_id_seq', 1, false);


--
-- Name: generated_patterns_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.generated_patterns_id_seq', 9, true);


--
-- Name: observable_profiles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.observable_profiles_id_seq', 1, true);


--
-- Name: pattern_responses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.pattern_responses_id_seq', 32, true);


--
-- Name: predictions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.predictions_id_seq', 4, true);


--
-- Name: timeline_events_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.timeline_events_id_seq', 11, true);


--
-- Name: trust_scores_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.trust_scores_id_seq', 40, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.users_id_seq', 29, true);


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

