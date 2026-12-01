"""Build the four release bodies with the deployed build's AI env (non-secret endpoint and model labels)."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../src/core/src"))
os.environ.update(AI_ENDPOINT="https://aif-cutover-test-rzsrg.openai.azure.com/", AI_DEPLOYMENT="standard",
                  AI_DEPLOYMENT_STRONG="standard", AI_MODEL_VERSION="gpt-4.1-nano-2025-04-14",
                  AI_MODEL_VERSION_STRONG="gpt-4.1-nano-2025-04-14")
from zava_forward.core import demo_release
from zava_forward.core.ai import Ai

def bodies(name, approval_id, days=7):
    ai, now = Ai(), time.time()
    return {t: demo_release._body(t, ai, name, approval_id, now, days) for t in demo_release.TASKS}
