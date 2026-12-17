import json
import unittest

from ai.computer_vision.affect_output import build_facial_affect_output


class FacialAffectOutputTests(unittest.TestCase):
    def test_percentage_scores_are_normalized_to_probabilities(self):
        output = build_facial_affect_output(
            emotion_result={"emotions": {"happy": 80, "sad": 20, "angry": 50}}
        )

        scores = output["emotion"]["scores"]
        self.assertAlmostEqual(scores["happy"], 0.8)
        self.assertAlmostEqual(scores["sad"], 0.2)
        self.assertAlmostEqual(scores["angry"], 0.5)

    def test_missing_emotion_scores_are_none(self):
        output = build_facial_affect_output(
            emotion_result={"emotions": {"happy": 75}}
        )

        scores = output["emotion"]["scores"]
        self.assertEqual(scores["happy"], 0.75)
        for name in ("angry", "disgust", "fear", "sad", "surprise", "neutral"):
            with self.subTest(emotion=name):
                self.assertIsNone(scores[name])

    def test_invalid_emotion_scores_are_safe_and_json_serializable(self):
        output = build_facial_affect_output(
            emotion_result={
                "emotions": {
                    "angry": -10,
                    "disgust": 150,
                    "fear": "not-a-number",
                    "happy": float("nan"),
                }
            }
        )

        scores = output["emotion"]["scores"]
        self.assertEqual(scores["angry"], 0.0)
        self.assertEqual(scores["disgust"], 1.0)
        self.assertIsNone(scores["fear"])
        self.assertIsNone(scores["happy"])
        self.assertEqual(json.loads(json.dumps(output, allow_nan=False))["emotion"]["scores"], scores)

    def test_already_normalized_probabilities_are_not_rescaled(self):
        output = build_facial_affect_output(
            emotion_result={"emotions": {"happy": 0.8, "sad": 0.2, "neutral": 1.0}}
        )

        scores = output["emotion"]["scores"]
        self.assertAlmostEqual(scores["happy"], 0.8)
        self.assertAlmostEqual(scores["sad"], 0.2)
        self.assertEqual(scores["neutral"], 1.0)

    def test_output_contains_expected_schema_and_emotion_keys(self):
        output = build_facial_affect_output()

        for key in (
            "schema_version", "timestamp_utc", "face_detected", "emotion",
            "geometry", "feature_vector",
        ):
            with self.subTest(field=key):
                self.assertIn(key, output)
        self.assertEqual(
            set(output["emotion"]["scores"]),
            {"angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"},
        )


if __name__ == "__main__":
    unittest.main()
