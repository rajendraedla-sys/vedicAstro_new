"""
Chart Parser - Parse .cht (Kala) and .jhd (Jhora) birth chart files
Extracts birth data and planetary positions for training data generation
"""

import os
import re
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, date, time
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path
import codecs


@dataclass
class PlanetaryPosition:
    """Position of a planet in the chart"""
    planet: str
    sign: int  # 1-12 (Aries to Pisces)
    sign_name: str
    degree: float
    minute: float
    nakshatra: str
    nakshatra_pada: int
    house: int
    is_retrograde: bool = False
    is_combust: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class BirthData:
    """Complete birth chart data"""
    source_file: str
    file_format: str  # 'cht' or 'jhd'

    # Personal info
    name: str = ""
    gender: str = ""
    category: str = ""  # Actor, Politician, etc.

    # Birth details
    birth_date: str = ""  # ISO format
    birth_time: str = ""  # HH:MM:SS
    birth_place: str = ""
    latitude: float = 0.0
    longitude: float = 0.0
    timezone: float = 0.0

    # Ayanamsa
    ayanamsa: str = "Lahiri"
    ayanamsa_value: float = 0.0

    # Planetary positions
    planets: List[PlanetaryPosition] = field(default_factory=list)

    # House cusps (if available)
    house_cusps: Dict[int, float] = field(default_factory=dict)

    # Ascendant
    ascendant_sign: int = 0
    ascendant_degree: float = 0.0

    # Parsing quality
    parse_confidence: float = 0.0
    parse_errors: List[str] = field(default_factory=list)
    raw_content: str = ""

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d['planets'] = [p.to_dict() if isinstance(p, PlanetaryPosition) else p for p in self.planets]
        return d


class CHTParser:
    """
    Parser for Kala software .cht files (UTF-16 LE encoded)
    Carefully reads and extracts all astrological data
    """

    SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
             'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

    PLANETS = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus',
               'Saturn', 'Rahu', 'Ketu', 'Ascendant']

    NAKSHATRAS = [
        'Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra',
        'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni',
        'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha', 'Jyeshtha',
        'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha',
        'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati'
    ]

    def __init__(self):
        self.current_file = ""

    def parse_file(self, file_path: str, category: str = "") -> Optional[BirthData]:
        """Parse a single .cht file carefully line by line"""
        self.current_file = file_path

        birth_data = BirthData(
            source_file=file_path,
            file_format='cht',
            category=category
        )

        try:
            # Try different encodings
            content = None
            for encoding in ['utf-16', 'utf-16-le', 'utf-8', 'latin-1']:
                try:
                    with codecs.open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except (UnicodeDecodeError, UnicodeError):
                    continue

            if content is None:
                birth_data.parse_errors.append("Could not decode file with any encoding")
                return birth_data

            birth_data.raw_content = content[:2000]  # Store first 2000 chars for debugging

            # Parse line by line
            lines = content.split('\n')
            birth_data = self._parse_lines(lines, birth_data)

            # Calculate parse confidence
            birth_data.parse_confidence = self._calculate_confidence(birth_data)

        except Exception as e:
            birth_data.parse_errors.append(f"Parse error: {str(e)}")

        return birth_data

    def _parse_lines(self, lines: List[str], birth_data: BirthData) -> BirthData:
        """Parse each line carefully to extract data"""
        current_section = None

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            try:
                # Section headers
                if line.startswith('[') and line.endswith(']'):
                    current_section = line[1:-1].lower()
                    continue

                # Key-value pairs
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip().lower()
                    value = value.strip()

                    self._process_key_value(key, value, current_section, birth_data)

                # Planet positions (may be in different formats)
                elif current_section == 'planets' or 'planet' in line.lower():
                    self._parse_planet_line(line, birth_data)

            except Exception as e:
                birth_data.parse_errors.append(f"Line {i}: {str(e)}")

        return birth_data

    def _process_key_value(self, key: str, value: str, section: str, birth_data: BirthData):
        """Process a key-value pair from the file"""

        # Name fields
        if key in ['name', 'chartname', 'person']:
            birth_data.name = value

        # Gender
        elif key in ['gender', 'sex']:
            birth_data.gender = value.lower()

        # Date fields
        elif key in ['date', 'birthdate', 'dob']:
            birth_data.birth_date = self._normalize_date(value)

        # Time fields
        elif key in ['time', 'birthtime', 'tob']:
            birth_data.birth_time = self._normalize_time(value)

        # Place fields
        elif key in ['place', 'birthplace', 'city', 'location']:
            birth_data.birth_place = value

        # Latitude
        elif key in ['latitude', 'lat']:
            birth_data.latitude = self._parse_coordinate(value)

        # Longitude
        elif key in ['longitude', 'long', 'lon']:
            birth_data.longitude = self._parse_coordinate(value)

        # Timezone
        elif key in ['timezone', 'tz', 'zone', 'gmt']:
            birth_data.timezone = self._parse_timezone(value)

        # Ayanamsa
        elif key in ['ayanamsa', 'ayanamsha']:
            birth_data.ayanamsa = value

        # Ayanamsa value
        elif key in ['ayanamsavalue', 'ayanamshadegree']:
            try:
                birth_data.ayanamsa_value = float(value)
            except ValueError:
                pass

        # Ascendant
        elif key in ['ascendant', 'lagna', 'asc']:
            self._parse_ascendant(value, birth_data)

        # Planet positions (key might be planet name)
        elif key.capitalize() in self.PLANETS:
            self._parse_planet_value(key.capitalize(), value, birth_data)

    def _parse_planet_line(self, line: str, birth_data: BirthData):
        """Parse a line that might contain planet position data"""
        # Common formats:
        # "Sun 15°23' Leo"
        # "Sun: Leo 15:23"
        # "Sun = 4s 15d 23m"

        for planet in self.PLANETS:
            if planet.lower() in line.lower():
                self._parse_planet_value(planet, line, birth_data)
                break

    def _parse_planet_value(self, planet: str, value: str, birth_data: BirthData):
        """Extract planet position from value string"""
        position = PlanetaryPosition(
            planet=planet,
            sign=0,
            sign_name="",
            degree=0.0,
            minute=0.0,
            nakshatra="",
            nakshatra_pada=1,
            house=0,
            is_retrograde='R' in value.upper() or 'retro' in value.lower()
        )

        # Find sign
        for i, sign in enumerate(self.SIGNS):
            if sign.lower() in value.lower():
                position.sign = i + 1
                position.sign_name = sign
                break

        # Find degree (patterns like 15°, 15d, 15:, etc.)
        degree_patterns = [
            r'(\d+)[°d]',  # 15° or 15d
            r'(\d+):(\d+)',  # 15:23
            r'(\d+)\s*[Dd]',  # 15 D or 15D
        ]

        for pattern in degree_patterns:
            match = re.search(pattern, value)
            if match:
                position.degree = float(match.group(1))
                if len(match.groups()) > 1 and match.group(2):
                    position.minute = float(match.group(2))
                break

        # Calculate nakshatra from position
        if position.sign > 0 and position.degree >= 0:
            total_degrees = (position.sign - 1) * 30 + position.degree + position.minute / 60
            nakshatra_idx = int(total_degrees / 13.333333)
            if 0 <= nakshatra_idx < 27:
                position.nakshatra = self.NAKSHATRAS[nakshatra_idx]
                position.nakshatra_pada = int((total_degrees % 13.333333) / 3.333333) + 1

        # Calculate house (simplified - based on ascendant)
        if birth_data.ascendant_sign > 0:
            position.house = ((position.sign - birth_data.ascendant_sign) % 12) + 1

        # Only add if we got meaningful data
        if position.sign > 0 or position.degree > 0:
            # Check if this planet already exists
            existing = [p for p in birth_data.planets if p.planet == planet]
            if not existing:
                birth_data.planets.append(position)

    def _parse_ascendant(self, value: str, birth_data: BirthData):
        """Parse ascendant position"""
        for i, sign in enumerate(self.SIGNS):
            if sign.lower() in value.lower():
                birth_data.ascendant_sign = i + 1
                break

        # Extract degree
        degree_match = re.search(r'(\d+)[°d:]', value)
        if degree_match:
            birth_data.ascendant_degree = float(degree_match.group(1))

    def _normalize_date(self, value: str) -> str:
        """Normalize date to ISO format"""
        # Try common formats
        formats = [
            '%Y-%m-%d', '%d-%m-%Y', '%m-%d-%Y',
            '%Y/%m/%d', '%d/%m/%Y', '%m/%d/%Y',
            '%d.%m.%Y', '%Y.%m.%d',
            '%B %d, %Y', '%d %B %Y',
        ]

        for fmt in formats:
            try:
                dt = datetime.strptime(value.strip(), fmt)
                return dt.strftime('%Y-%m-%d')
            except ValueError:
                continue

        return value  # Return as-is if can't parse

    def _normalize_time(self, value: str) -> str:
        """Normalize time to HH:MM:SS format"""
        # Remove AM/PM handling
        value = value.upper()
        is_pm = 'PM' in value
        value = value.replace('AM', '').replace('PM', '').strip()

        # Try common formats
        formats = ['%H:%M:%S', '%H:%M', '%I:%M:%S', '%I:%M']

        for fmt in formats:
            try:
                dt = datetime.strptime(value.strip(), fmt)
                hour = dt.hour
                if is_pm and hour < 12:
                    hour += 12
                return f"{hour:02d}:{dt.minute:02d}:{dt.second:02d}"
            except ValueError:
                continue

        return value

    def _parse_coordinate(self, value: str) -> float:
        """Parse latitude/longitude coordinate"""
        # Handle formats like "28N15" or "77E35" or "28.25"
        value = value.strip().upper()

        # Check for degree/minute format
        match = re.match(r'(\d+)[NS](\d+)?', value)
        if match:
            deg = float(match.group(1))
            mins = float(match.group(2)) if match.group(2) else 0
            result = deg + mins / 60
            if 'S' in value:
                result = -result
            return result

        match = re.match(r'(\d+)[EW](\d+)?', value)
        if match:
            deg = float(match.group(1))
            mins = float(match.group(2)) if match.group(2) else 0
            result = deg + mins / 60
            if 'W' in value:
                result = -result
            return result

        # Simple decimal
        try:
            return float(value.replace('N', '').replace('S', '').replace('E', '').replace('W', ''))
        except ValueError:
            return 0.0

    def _parse_timezone(self, value: str) -> float:
        """Parse timezone offset"""
        value = value.strip().upper()

        # Handle formats like "+5:30", "5.5", "IST", etc.
        tz_names = {
            'IST': 5.5, 'EST': -5, 'PST': -8, 'GMT': 0, 'UTC': 0,
            'CET': 1, 'CST': -6, 'MST': -7
        }

        for name, offset in tz_names.items():
            if name in value:
                return offset

        # Try to parse as number
        try:
            if ':' in value:
                parts = value.replace('+', '').replace('-', '').split(':')
                hours = float(parts[0])
                mins = float(parts[1]) if len(parts) > 1 else 0
                offset = hours + mins / 60
                if '-' in value:
                    offset = -offset
                return offset
            else:
                return float(value.replace('+', ''))
        except ValueError:
            return 0.0

    def _calculate_confidence(self, birth_data: BirthData) -> float:
        """Calculate confidence score based on parsed data quality"""
        score = 0.0
        max_score = 10.0

        # Name
        if birth_data.name:
            score += 1.0

        # Date
        if birth_data.birth_date and re.match(r'\d{4}-\d{2}-\d{2}', birth_data.birth_date):
            score += 2.0

        # Time
        if birth_data.birth_time and ':' in birth_data.birth_time:
            score += 1.5

        # Place
        if birth_data.birth_place:
            score += 0.5

        # Coordinates
        if birth_data.latitude != 0 and birth_data.longitude != 0:
            score += 1.0

        # Planets (at least 7 planets parsed)
        planet_count = len(birth_data.planets)
        if planet_count >= 7:
            score += 2.0
        elif planet_count >= 5:
            score += 1.5
        elif planet_count >= 3:
            score += 1.0

        # Ascendant
        if birth_data.ascendant_sign > 0:
            score += 1.0

        # No errors
        if not birth_data.parse_errors:
            score += 1.0

        return min(score / max_score, 1.0)


class JHDParser:
    """
    Parser for Jagannatha Hora .jhd files (ASCII text with specific format)
    """

    def __init__(self):
        self.cht_parser = CHTParser()  # Reuse helper methods

    def parse_file(self, file_path: str, category: str = "") -> Optional[BirthData]:
        """Parse a single .jhd file"""
        birth_data = BirthData(
            source_file=file_path,
            file_format='jhd',
            category=category
        )

        try:
            # JHD files are typically ASCII
            for encoding in ['utf-8', 'ascii', 'latin-1']:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            else:
                birth_data.parse_errors.append("Could not decode file")
                return birth_data

            birth_data.raw_content = content[:2000]

            # JHD format can be:
            # 1. Native Jhora format: numeric values on separate lines
            # 2. Semicolon-separated: Name;Date;Time;Place;...
            lines = content.strip().split('\n')

            # Check if it's native Jhora format (first line is numeric)
            first_line = lines[0].strip() if lines else ""
            try:
                float(first_line)
                is_native_format = True
            except ValueError:
                is_native_format = False

            if is_native_format and len(lines) >= 7:
                # Parse as native Jhora format
                self._parse_jhora_native_format(lines, birth_data)
            else:
                # Parse as delimited format
                for i, line in enumerate(lines):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue

                    try:
                        if ';' in line:
                            self._parse_semicolon_format(line, birth_data)
                        elif ',' in line:
                            self._parse_comma_format(line, birth_data)
                        else:
                            self._parse_key_value_format(line, birth_data)
                    except Exception as e:
                        birth_data.parse_errors.append(f"Line {i}: {str(e)}")

            birth_data.parse_confidence = self.cht_parser._calculate_confidence(birth_data)

        except Exception as e:
            birth_data.parse_errors.append(f"Parse error: {str(e)}")

        return birth_data

    def _parse_jhora_native_format(self, lines: List[str], birth_data: BirthData):
        """
        Parse JHD native line-based format
        Format discovered from actual files:
        Line 1: Month (1-12)
        Line 2: Day
        Line 3: Year
        Line 4: Time in decimal hours (11.3 = 11:18 AM)
        Line 5-6: Timezone offsets
        Line 7: Latitude
        Line 8-10: Additional settings
        Line 11-12: Flags
        Line 13: City
        Line 14: Country
        """
        try:
            if len(lines) >= 3:
                month = int(float(lines[0].strip()))
                day = int(float(lines[1].strip()))
                year = int(float(lines[2].strip()))
                birth_data.birth_date = f"{year:04d}-{month:02d}-{day:02d}"

            if len(lines) >= 4:
                time_decimal = float(lines[3].strip())
                hours = int(time_decimal)
                minutes = int((time_decimal - hours) * 60)
                birth_data.birth_time = f"{hours:02d}:{minutes:02d}:00"

            if len(lines) >= 7:
                birth_data.latitude = float(lines[6].strip())

            if len(lines) >= 6:
                # Line 5 appears to be longitude offset
                birth_data.longitude = float(lines[5].strip())

            if len(lines) >= 13:
                birth_data.birth_place = lines[12].strip()

            if len(lines) >= 14:
                country = lines[13].strip()
                if country and country != "Unknown":
                    birth_data.birth_place = f"{birth_data.birth_place}, {country}"

            # Get name from filename
            if not birth_data.name:
                birth_data.name = os.path.splitext(os.path.basename(birth_data.source_file))[0]

        except Exception as e:
            birth_data.parse_errors.append(f"JHD native format parse error: {e}")

    def _parse_semicolon_format(self, line: str, birth_data: BirthData):
        """Parse JHD semicolon-separated format"""
        parts = line.split(';')

        if len(parts) >= 1:
            birth_data.name = parts[0].strip()

        if len(parts) >= 2:
            birth_data.birth_date = self.cht_parser._normalize_date(parts[1])

        if len(parts) >= 3:
            birth_data.birth_time = self.cht_parser._normalize_time(parts[2])

        if len(parts) >= 4:
            birth_data.birth_place = parts[3].strip()

        if len(parts) >= 5:
            birth_data.latitude = self.cht_parser._parse_coordinate(parts[4])

        if len(parts) >= 6:
            birth_data.longitude = self.cht_parser._parse_coordinate(parts[5])

        if len(parts) >= 7:
            birth_data.timezone = self.cht_parser._parse_timezone(parts[6])

    def _parse_comma_format(self, line: str, birth_data: BirthData):
        """Parse comma-separated format"""
        # Similar to semicolon but with commas
        parts = line.split(',')
        self._parse_semicolon_format(';'.join(parts), birth_data)

    def _parse_key_value_format(self, line: str, birth_data: BirthData):
        """Parse key=value or key:value format"""
        if '=' in line:
            key, value = line.split('=', 1)
        elif ':' in line and not re.match(r'\d+:\d+', line):  # Not a time
            key, value = line.split(':', 1)
        else:
            return

        key = key.strip().lower()
        value = value.strip()

        self.cht_parser._process_key_value(key, value, None, birth_data)


class ChartDataExtractor:
    """
    High-level extractor for batch processing chart files
    """

    def __init__(self):
        self.cht_parser = CHTParser()
        self.jhd_parser = JHDParser()

    def extract_all(self, directory: str, output_file: str = None) -> List[BirthData]:
        """Extract all chart files from a directory"""
        all_charts = []

        for root, dirs, files in os.walk(directory):
            # Determine category from directory name
            category = os.path.basename(root)

            for file in files:
                file_path = os.path.join(root, file)
                ext = file.lower().split('.')[-1] if '.' in file else ''

                birth_data = None

                if ext == 'cht':
                    birth_data = self.cht_parser.parse_file(file_path, category)
                elif ext == 'jhd':
                    birth_data = self.jhd_parser.parse_file(file_path, category)

                if birth_data:
                    all_charts.append(birth_data)
                    print(f"Parsed: {file} | Confidence: {birth_data.parse_confidence:.2f} | "
                          f"Planets: {len(birth_data.planets)} | Errors: {len(birth_data.parse_errors)}")

        # Save to JSON if output file specified
        if output_file:
            export_data = {
                'charts': [c.to_dict() for c in all_charts],
                'statistics': {
                    'total_charts': len(all_charts),
                    'high_confidence': sum(1 for c in all_charts if c.parse_confidence >= 0.7),
                    'medium_confidence': sum(1 for c in all_charts if 0.4 <= c.parse_confidence < 0.7),
                    'low_confidence': sum(1 for c in all_charts if c.parse_confidence < 0.4),
                    'by_category': {}
                },
                'extracted_at': datetime.now().isoformat()
            }

            # Count by category
            for chart in all_charts:
                cat = chart.category or 'unknown'
                export_data['statistics']['by_category'][cat] = \
                    export_data['statistics']['by_category'].get(cat, 0) + 1

            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2)

            print(f"\nExported {len(all_charts)} charts to {output_file}")

        return all_charts


if __name__ == "__main__":
    # Test parsing
    import sys

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        if file_path.endswith('.cht'):
            parser = CHTParser()
        else:
            parser = JHDParser()

        result = parser.parse_file(file_path)
        print(json.dumps(result.to_dict(), indent=2))
    else:
        # Default test on astropdfdb
        extractor = ChartDataExtractor()
        charts = extractor.extract_all(
            "D:/vedicastro/astropdfdb/Birth-detail-collections",
            "D:/vedicastro/backend/deep_matrix/extracted_charts.json"
        )
