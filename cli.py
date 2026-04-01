"""
JyotishAI Command Line Interface

Interactive CLI for Vedic astrology analysis:
- Chart generation
- Prediction queries
- Research lookups
- Interactive conversations
"""

import argparse
import sys
import json
from typing import Optional
from datetime import datetime

from config import get_config, JyotishAIConfig, setup_logging
from jyotishai import JyotishAI, BirthData, AnalysisResult


def print_header():
    """Print application header."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                      JyotishAI                            ║
║           Vedic Astrology Prediction System               ║
╚═══════════════════════════════════════════════════════════╝
    """)


def print_chart(chart_data: dict):
    """Print chart data in readable format."""
    print("\n" + "=" * 60)
    print(f"BIRTH CHART - Lagna: {chart_data.get('lagna', 'Unknown')}")
    print("=" * 60)

    print("\nPlanetary Positions:")
    print("-" * 40)
    planets = chart_data.get("planets", {})
    for planet, data in planets.items():
        sign = data.get("sign", "")
        house = data.get("house", "")
        degree = data.get("degree", 0)
        retro = " (R)" if data.get("retrograde") else ""
        print(f"  {planet:10s}: {sign:12s} House {house:2}{retro}")

    print()


def print_yogas(yogas: list):
    """Print detected yogas."""
    if not yogas:
        print("\nNo major yogas detected.")
        return

    print("\n" + "=" * 60)
    print("YOGAS DETECTED")
    print("=" * 60)

    for yoga in yogas[:10]:
        name = yoga.get("name", "Unknown")
        strength = yoga.get("strength", "moderate")
        category = yoga.get("category", "")
        print(f"\n  • {name} ({strength})")
        if category:
            print(f"    Category: {category}")
        if yoga.get("interpretation"):
            print(f"    Effect: {yoga['interpretation'][:100]}...")


def print_predictions(predictions: dict):
    """Print prediction results."""
    print("\n" + "=" * 60)
    print("PREDICTIONS")
    print("=" * 60)

    for topic, pred in predictions.items():
        print(f"\n▸ {topic.upper()}")
        print("-" * 40)

        if isinstance(pred, dict):
            if pred.get("summary"):
                print(f"  Summary: {pred['summary']}")
            if pred.get("confidence"):
                print(f"  Confidence: {pred['confidence']:.0%}")
            if pred.get("recommendations"):
                print("  Recommendations:")
                for rec in pred["recommendations"][:3]:
                    print(f"    - {rec}")
        else:
            print(f"  {pred}")


def print_dasha(dasha: dict):
    """Print Dasha information."""
    if not dasha:
        return

    print("\n" + "=" * 60)
    print("DASHA PERIOD")
    print("=" * 60)

    print(f"\n  Current Mahadasha: {dasha.get('current_mahadasha', 'Unknown')}")
    print(f"  Current Antardasha: {dasha.get('current_antardasha', 'Unknown')}")

    if dasha.get("periods"):
        print("\n  Upcoming Periods:")
        for period in dasha["periods"][:5]:
            print(f"    - {period}")


def print_analysis(result: AnalysisResult):
    """Print complete analysis result."""
    print_chart(result.chart)
    print_yogas(result.yogas)
    print_dasha(result.dasha)
    print_predictions(result.predictions)

    if result.research_context.get("similar_charts"):
        print("\n" + "=" * 60)
        print("SIMILAR FAMOUS CHARTS")
        print("=" * 60)
        for chart in result.research_context["similar_charts"][:3]:
            name = chart.get("name", "Unknown")
            similarity = chart.get("similarity", 0)
            print(f"  • {name} (similarity: {similarity:.0%})")


def get_birth_data_interactive() -> BirthData:
    """Get birth data interactively from user."""
    print("\nEnter birth details:")
    print("-" * 30)

    name = input("Name (optional): ").strip() or None

    while True:
        try:
            date_str = input("Birth date (YYYY-MM-DD): ").strip()
            date = datetime.strptime(date_str, "%Y-%m-%d")
            break
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD")

    while True:
        try:
            time_str = input("Birth time (HH:MM): ").strip()
            time = datetime.strptime(time_str, "%H:%M")
            break
        except ValueError:
            print("Invalid time format. Please use HH:MM (24-hour)")

    while True:
        try:
            lat = float(input("Latitude (e.g., 28.6139 for Delhi): ").strip() or "0")
            break
        except ValueError:
            print("Invalid latitude. Please enter a number.")

    while True:
        try:
            lon = float(input("Longitude (e.g., 77.2090 for Delhi): ").strip() or "0")
            break
        except ValueError:
            print("Invalid longitude. Please enter a number.")

    while True:
        try:
            tz = float(input("Timezone offset (e.g., 5.5 for IST): ").strip() or "0")
            break
        except ValueError:
            print("Invalid timezone. Please enter a number.")

    return BirthData(
        year=date.year,
        month=date.month,
        day=date.day,
        hour=time.hour,
        minute=time.minute,
        latitude=lat,
        longitude=lon,
        timezone=tz,
        name=name
    )


def run_interactive_mode(app: JyotishAI):
    """Run interactive conversation mode."""
    print("\nInteractive Mode")
    print("=" * 60)
    print("Enter your questions about Vedic astrology.")
    print("Commands:")
    print("  /chart  - Enter new birth data")
    print("  /clear  - Clear current chart")
    print("  /export - Export current session")
    print("  /quit   - Exit interactive mode")
    print()

    birth_data = None
    chart_data = None
    session_id = None

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        # Handle commands
        if user_input.startswith("/"):
            cmd = user_input.lower()

            if cmd == "/quit" or cmd == "/exit":
                print("Goodbye!")
                break

            elif cmd == "/chart":
                birth_data = get_birth_data_interactive()
                chart_data = app.get_chart_data(birth_data)
                session_id = app.start_session(birth_data)
                print_chart(chart_data)
                continue

            elif cmd == "/clear":
                birth_data = None
                chart_data = None
                session_id = None
                print("Chart cleared.")
                continue

            elif cmd == "/export":
                if chart_data:
                    filename = f"jyotish_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    with open(filename, 'w') as f:
                        json.dump(chart_data, f, indent=2)
                    print(f"Exported to {filename}")
                else:
                    print("No chart to export. Use /chart first.")
                continue

            elif cmd == "/help":
                print("Commands:")
                print("  /chart  - Enter new birth data")
                print("  /clear  - Clear current chart")
                print("  /export - Export current session")
                print("  /quit   - Exit")
                continue

            else:
                print(f"Unknown command: {cmd}")
                continue

        # Process as chat message
        if session_id:
            response = app.chat(user_input, session_id=session_id)
        else:
            response = app.chat(user_input, chart_data=chart_data)

        print(f"\nJyotishAI: {response}")


def run_analysis_mode(app: JyotishAI, args: argparse.Namespace):
    """Run analysis mode with provided arguments."""
    # Get birth data from arguments
    birth_data = BirthData(
        year=args.year,
        month=args.month,
        day=args.day,
        hour=args.hour,
        minute=args.minute,
        latitude=args.latitude,
        longitude=args.longitude,
        timezone=args.timezone,
        name=args.name
    )

    # Determine topics
    topics = args.topics.split(",") if args.topics else ["general"]

    print(f"\nAnalyzing chart for: {args.name or 'Unknown'}")
    print(f"Birth: {args.year}-{args.month:02d}-{args.day:02d} {args.hour:02d}:{args.minute:02d}")
    print(f"Location: {args.latitude}, {args.longitude} (TZ: {args.timezone})")

    # Run analysis
    result = app.analyze(birth_data, topics=topics)

    # Output result
    if args.format == "json":
        output = app.format_analysis(result, "json")
        print(output)
    elif args.output:
        formatted = app.format_analysis(result, args.format)
        with open(args.output, 'w') as f:
            f.write(formatted)
        print(f"Analysis saved to: {args.output}")
    else:
        print_analysis(result)


def run_question_mode(app: JyotishAI, args: argparse.Namespace):
    """Run question mode."""
    birth_data = None
    if args.year:
        birth_data = BirthData(
            year=args.year,
            month=args.month or 1,
            day=args.day or 1,
            hour=args.hour or 12,
            minute=args.minute or 0,
            latitude=args.latitude,
            longitude=args.longitude,
            timezone=args.timezone
        )

    response = app.ask(args.question, birth_data)
    print(f"\nJyotishAI: {response}")


def run_search_mode(app: JyotishAI, args: argparse.Namespace):
    """Run search mode."""
    results = app.search_classical_texts(
        args.query,
        category=args.category,
        limit=args.limit
    )

    print(f"\nSearch Results for: '{args.query}'")
    print("=" * 60)

    if not results:
        print("No results found.")
        return

    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result.get('name', result.get('title', 'Unknown'))}")
        if result.get('category'):
            print(f"   Category: {result['category']}")
        if result.get('translation') or result.get('interpretation'):
            text = result.get('translation') or result.get('interpretation')
            print(f"   {text[:200]}...")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="JyotishAI - Vedic Astrology Prediction System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python cli.py interactive

  # Quick analysis
  python cli.py analyze --year 1990 --month 6 --day 15 --hour 10 --minute 30 \\
                        --latitude 28.6139 --longitude 77.209 --timezone 5.5

  # Ask a question
  python cli.py ask "What is Gaja-Kesari Yoga?"

  # Search classical texts
  python cli.py search "Raja Yoga" --category yoga
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Interactive mode
    interactive_parser = subparsers.add_parser(
        "interactive",
        help="Start interactive conversation mode"
    )

    # Analysis mode
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a birth chart"
    )
    analyze_parser.add_argument("--year", type=int, required=True, help="Birth year")
    analyze_parser.add_argument("--month", type=int, required=True, help="Birth month (1-12)")
    analyze_parser.add_argument("--day", type=int, required=True, help="Birth day (1-31)")
    analyze_parser.add_argument("--hour", type=int, required=True, help="Birth hour (0-23)")
    analyze_parser.add_argument("--minute", type=int, required=True, help="Birth minute (0-59)")
    analyze_parser.add_argument("--latitude", type=float, default=0.0, help="Birth latitude")
    analyze_parser.add_argument("--longitude", type=float, default=0.0, help="Birth longitude")
    analyze_parser.add_argument("--timezone", type=float, default=0.0, help="Timezone offset")
    analyze_parser.add_argument("--name", type=str, help="Name (optional)")
    analyze_parser.add_argument("--topics", type=str, default="general",
                                help="Comma-separated topics (career,relationship,wealth,health)")
    analyze_parser.add_argument("--format", choices=["text", "json", "markdown", "html"],
                                default="text", help="Output format")
    analyze_parser.add_argument("--output", "-o", type=str, help="Output file path")

    # Ask mode
    ask_parser = subparsers.add_parser(
        "ask",
        help="Ask a question"
    )
    ask_parser.add_argument("question", type=str, help="Question to ask")
    ask_parser.add_argument("--year", type=int, help="Birth year (optional)")
    ask_parser.add_argument("--month", type=int, help="Birth month")
    ask_parser.add_argument("--day", type=int, help="Birth day")
    ask_parser.add_argument("--hour", type=int, help="Birth hour")
    ask_parser.add_argument("--minute", type=int, help="Birth minute")
    ask_parser.add_argument("--latitude", type=float, default=0.0, help="Birth latitude")
    ask_parser.add_argument("--longitude", type=float, default=0.0, help="Birth longitude")
    ask_parser.add_argument("--timezone", type=float, default=0.0, help="Timezone offset")

    # Search mode
    search_parser = subparsers.add_parser(
        "search",
        help="Search classical texts"
    )
    search_parser.add_argument("query", type=str, help="Search query")
    search_parser.add_argument("--category", type=str, help="Category filter")
    search_parser.add_argument("--limit", type=int, default=5, help="Maximum results")

    # Server mode
    server_parser = subparsers.add_parser(
        "serve",
        help="Start API server"
    )
    server_parser.add_argument("--host", default="0.0.0.0", help="Host to bind")
    server_parser.add_argument("--port", type=int, default=8000, help="Port to bind")
    server_parser.add_argument("--reload", action="store_true", help="Enable auto-reload")

    args = parser.parse_args()

    # Initialize application
    config = get_config()
    setup_logging(config.logging)
    app = JyotishAI(config)

    # Route to appropriate handler
    if args.command == "interactive":
        print_header()
        run_interactive_mode(app)

    elif args.command == "analyze":
        run_analysis_mode(app, args)

    elif args.command == "ask":
        run_question_mode(app, args)

    elif args.command == "search":
        run_search_mode(app, args)

    elif args.command == "serve":
        print_header()
        print(f"Starting API server on {args.host}:{args.port}")
        try:
            import uvicorn
            from api.app import create_app as create_api_app
            api_app = create_api_app()
            uvicorn.run(api_app, host=args.host, port=args.port, reload=args.reload)
        except ImportError:
            print("Error: uvicorn not installed. Run: pip install uvicorn")
            sys.exit(1)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
