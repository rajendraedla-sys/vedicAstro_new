"""
JyotishAI - Main Entry Point

Unified entry point for the Vedic Astrology Prediction System.
"""

import sys


def main():
    """Main entry point - delegates to CLI."""
    from cli import main as cli_main
    cli_main()


def run_api():
    """Run the API server."""
    try:
        import uvicorn
        from api.app import create_app

        app = create_app()
        uvicorn.run(app, host="0.0.0.0", port=8000)
    except ImportError as e:
        print(f"Missing dependency: {e}")
        print("Install with: pip install uvicorn fastapi")
        sys.exit(1)


def quick_demo():
    """Run a quick demo of the system."""
    from jyotishai import JyotishAI, BirthData

    print("JyotishAI Quick Demo")
    print("=" * 50)

    # Initialize application
    app = JyotishAI()

    # Example birth data (Mahatma Gandhi)
    birth_data = BirthData(
        year=1869,
        month=10,
        day=2,
        hour=7,
        minute=12,
        latitude=21.7679,
        longitude=72.1519,
        timezone=5.5,
        name="Mahatma Gandhi"
    )

    print(f"\nAnalyzing chart for: {birth_data.name}")
    print(f"Birth: {birth_data.year}-{birth_data.month:02d}-{birth_data.day:02d}")

    # Run analysis
    result = app.analyze(birth_data, topics=["general", "career"])

    # Print summary
    print(f"\nLagna: {result.chart.get('lagna', 'Unknown')}")
    print(f"Yogas detected: {len(result.yogas)}")

    if result.yogas:
        print("\nTop Yogas:")
        for yoga in result.yogas[:3]:
            print(f"  - {yoga.get('name', 'Unknown')}")

    print("\n" + "=" * 50)
    print("Demo complete. Run 'python cli.py interactive' for full experience.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "api":
            run_api()
        elif sys.argv[1] == "demo":
            quick_demo()
        else:
            main()
    else:
        main()
