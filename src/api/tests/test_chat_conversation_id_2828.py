"""Each chat answer shows its conversation id so a presenter can find the Foundry conversation."""

from __future__ import annotations

import unittest
from pathlib import Path

CHAT = (Path(__file__).parents[1] / "src/zava_forward/api/web/chat.js").read_text()


class ConversationId(unittest.TestCase):
    def test_usage_line_leads_with_a_validated_conversation_id(self) -> None:
        self.assertIn("receipt.thread_id", CHAT)
        self.assertIn("Conversation id: ${id}. ", CHAT)
        self.assertIn("${conversationNote(receipt)}Model calls:", CHAT)
        self.assertIn("/^CT-[0-9a-f]+$/", CHAT)

    def test_reference_rules_answers_are_labelled_as_not_generative(self) -> None:
        self.assertIn('source === "reference-rules"', CHAT)


if __name__ == "__main__":
    unittest.main()
