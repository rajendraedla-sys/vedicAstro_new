"""Quick test of the unified chat system."""
import sys
sys.path.insert(0, "D:/vedicastro")
sys.path.insert(0, "D:/vedicastro/backend")

try:
    from backend.unified_chat import get_orchestrator, UnifiedChatOrchestrator
    print("✓ unified_chat imports OK")

    # Create orchestrator
    orch = get_orchestrator()
    print(f"✓ Orchestrator created")
    print(f"  - ML predictor: {'available' if orch._ml_predictor else 'not available'}")
    print(f"  - Timing engine: {'available' if orch._timing_engine else 'not available'}")
    print(f"  - Nadi engine: {'available' if orch._nadi_engine else 'not available'}")
    print(f"  - Rule engine: {'available' if orch._rule_engine else 'not available'}")

    # Test session creation
    memory = orch.session_manager.create_session()
    print(f"✓ Session created: {memory.session_id[:8]}...")

    # Test intent classification
    intent = orch.classify_intent("What is my career prediction?", memory)
    print(f"✓ Intent classified: {intent.value}")

    topic = orch.extract_topic("Tell me about my marriage prospects")
    print(f"✓ Topic extracted: {topic}")

    print("\n✅ All unified chat tests passed!")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
