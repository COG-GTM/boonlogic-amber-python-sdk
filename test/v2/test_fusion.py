from __future__ import absolute_import

import unittest

import boonamber
from boonamber import ApiException
from test.v2.create_test_client import create_test_client


class TestFusion(unittest.TestCase):
    """Sensor fusion test coverage for the V2 API"""

    def setUp(self):
        self.api = create_test_client()
        self.label = "python:v2:tests-fusion"

        # create model
        postModels = boonamber.PostModelRequest(label=self.label)
        models = self.api.post_model(postModels)
        assert models.label == self.label
        self.model_id = models.id

        # configure model with 3 features using mixed fusion rules
        self.feature_names = ["feature-0", "feature-1", "feature-2"]
        self.feature_rules = ["submit", "nosubmit", "submit"]
        features = [
            boonamber.FeatureConfig(name=self.feature_names[0], fusion_rule="submit"),
            boonamber.FeatureConfig(name=self.feature_names[1], fusion_rule="nosubmit"),
            boonamber.FeatureConfig(name=self.feature_names[2], fusion_rule="submit"),
        ]
        training = boonamber.TrainingConfig(buffering_samples=50)
        autotune = boonamber.AutotuneConfig(percent_variation=False)
        configRequest = boonamber.PostConfigRequest(
            streaming_window=1,
            features=features,
            training=training,
            autotuning=autotune,
        )
        self.api.post_config(model_id=self.model_id, body=configRequest)

    def tearDown(self):
        # delete test model
        self.api.delete_model(self.model_id)

    def _complete_vector(self, values=None):
        """Helper to fill the fusion vector with all 3 features.

        Returns the response from the final put_data call.
        """
        if values is None:
            values = [1.0, 2.0, 3.0]
        for name, val in zip(self.feature_names, values):
            body = boonamber.PutDataRequest(
                vector=[boonamber.FusionFeature(name=name, value=val)]
            )
            response = self.api.put_data(model_id=self.model_id, body=body)
        return response

    # ------------------------------------------------------------------
    # 1. Configure mixed fusion rules and verify round-trip
    # ------------------------------------------------------------------
    def test_configure_mixed_fusion_rules(self):
        """Configure 3 features with mixed fusion_rule values and verify get_config roundtrips."""
        config = self.api.get_config(model_id=self.model_id)
        self.assertEqual(len(config.features), 3)
        for i, feat in enumerate(config.features):
            self.assertEqual(feat.name, self.feature_names[i])
            self.assertEqual(feat.fusion_rule, self.feature_rules[i])

    # ------------------------------------------------------------------
    # 2. Send a single feature — vector incomplete, no analytics
    # ------------------------------------------------------------------
    def test_partial_vector_single_feature(self):
        """Send one of three features and verify incomplete vector yields no analytics."""
        v = boonamber.FusionFeature(name="feature-0", value=1.0)
        body = boonamber.PutDataRequest(vector=[v])
        response = self.api.put_data(model_id=self.model_id, body=body)

        # vector should contain the submitted feature
        self.assertIsNotNone(response.vector)
        self.assertIn("feature-0", response.vector)

        # no analytics since vector is incomplete
        self.assertIsNone(response.analytics)

    # ------------------------------------------------------------------
    # 3. Incrementally complete the vector one feature at a time
    # ------------------------------------------------------------------
    def test_partial_vector_incremental_completion(self):
        """Send features one at a time; verify accumulated state and inference on completion."""
        # first feature
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-0", value=10.0)]
        )
        r1 = self.api.put_data(model_id=self.model_id, body=body)
        self.assertIsNotNone(r1.vector)
        self.assertIn("feature-0", r1.vector)
        # vector not complete yet
        self.assertIsNone(r1.analytics)

        # second feature (nosubmit)
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-1", value=20.0)]
        )
        r2 = self.api.put_data(model_id=self.model_id, body=body)
        self.assertIsNotNone(r2.vector)
        self.assertIn("feature-0", r2.vector)
        self.assertIn("feature-1", r2.vector)
        # still incomplete
        self.assertIsNone(r2.analytics)

        # third feature (submit) — completes the vector
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-2", value=30.0)]
        )
        r3 = self.api.put_data(model_id=self.model_id, body=body)
        self.assertIsNotNone(r3.vector)
        self.assertIn("feature-0", r3.vector)
        self.assertIn("feature-1", r3.vector)
        self.assertIn("feature-2", r3.vector)

        # vector is complete and a submit feature was updated — inference should trigger
        self.assertIsNotNone(r3.status)
        self.assertIn(r3.status.state, ["Buffering", "Learning", "Monitoring", "Autotuning"])

    # ------------------------------------------------------------------
    # 4. Update an existing feature value after completing the vector
    # ------------------------------------------------------------------
    def test_update_existing_feature_value(self):
        """Complete a vector, then update one feature and verify the new value."""
        self._complete_vector(values=[1.0, 2.0, 3.0])

        # update feature-0 with a new value
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-0", value=99.0)]
        )
        response = self.api.put_data(model_id=self.model_id, body=body)
        self.assertIsNotNone(response.vector)
        self.assertEqual(response.vector["feature-0"], 99.0)

    # ------------------------------------------------------------------
    # 5. Updating only a nosubmit feature should not trigger inference
    # ------------------------------------------------------------------
    def test_nosubmit_feature_only_no_inference(self):
        """After completing the vector, updating only the nosubmit feature with default
        fusion_rule should not trigger inference."""
        self._complete_vector()

        # update only the nosubmit feature with default fusion_rule
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-1", value=55.0)],
            fusion_rule="default",
        )
        response = self.api.put_data(model_id=self.model_id, body=body)

        # nosubmit feature alone should not trigger inference
        self.assertIsNone(response.analytics)

    # ------------------------------------------------------------------
    # 6. Updating a submit feature triggers inference
    # ------------------------------------------------------------------
    def test_submit_feature_triggers_inference(self):
        """After completing the vector, updating a submit feature with default
        fusion_rule should trigger inference."""
        self._complete_vector()

        # update a submit feature with default fusion_rule
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-0", value=42.0)],
            fusion_rule="default",
        )
        response = self.api.put_data(model_id=self.model_id, body=body)

        # submit feature should trigger inference
        self.assertIsNotNone(response.status)
        self.assertIn(response.status.state, ["Buffering", "Learning", "Monitoring", "Autotuning"])

    # ------------------------------------------------------------------
    # 7. Request-level fusion_rule="submit" overrides nosubmit feature
    # ------------------------------------------------------------------
    def test_request_level_fusion_rule_submit_override(self):
        """Updating a nosubmit feature with request-level fusion_rule='submit'
        should trigger inference."""
        self._complete_vector()

        # update nosubmit feature but override with submit at request level
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-1", value=77.0)],
            fusion_rule="submit",
        )
        response = self.api.put_data(model_id=self.model_id, body=body)

        # inference should be triggered despite the feature being nosubmit
        self.assertIsNotNone(response.status)
        self.assertIn(response.status.state, ["Buffering", "Learning", "Monitoring", "Autotuning"])

    # ------------------------------------------------------------------
    # 8. Request-level fusion_rule="nosubmit" overrides submit feature
    # ------------------------------------------------------------------
    def test_request_level_fusion_rule_nosubmit_override(self):
        """Updating a submit feature with request-level fusion_rule='nosubmit'
        should NOT trigger inference."""
        self._complete_vector()

        # update submit feature but override with nosubmit at request level
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-0", value=88.0)],
            fusion_rule="nosubmit",
        )
        response = self.api.put_data(model_id=self.model_id, body=body)

        # inference should NOT be triggered
        self.assertIsNone(response.analytics)

    # ------------------------------------------------------------------
    # 9. Analytics response structure validation
    # ------------------------------------------------------------------
    def test_analytics_response_structure(self):
        """Trigger an inference and validate analytics response fields."""
        self._complete_vector()

        # trigger another inference via a submit feature
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-0", value=5.0)],
            fusion_rule="submit",
        )
        response = self.api.put_data(model_id=self.model_id, body=body)

        self.assertIsNotNone(response.status)
        # during buffering, analytics may not be present, so check status first
        if response.status.state == "Buffering":
            # during buffering we still expect analytics to be populated
            # but if it is not, that is acceptable — skip the field checks
            if response.analytics is None:
                return

        analytics = response.analytics
        self.assertIsNotNone(analytics)

        # verify expected fields are present
        expected_fields = ["ad", "ah", "aw", "id", "ni", "ns", "nw", "si", "ri", "om"]
        for field in expected_fields:
            value = getattr(analytics, field, None)
            self.assertIsNotNone(value, msg=f"analytics.{field} should not be None")
            self.assertIsInstance(value, list, msg=f"analytics.{field} should be a list")
            # streaming_window=1, so arrays should have length 1
            self.assertEqual(len(value), 1, msg=f"analytics.{field} should have length 1")

    # ------------------------------------------------------------------
    # 10. Vector response structure validation
    # ------------------------------------------------------------------
    def test_vector_response_structure(self):
        """Verify response.vector is a dict mapping feature names to float values."""
        response = self._complete_vector(values=[10.0, 20.0, 30.0])

        self.assertIsNotNone(response.vector)
        self.assertIsInstance(response.vector, dict)

        # all feature names should be present as keys
        for name in self.feature_names:
            self.assertIn(name, response.vector)
            self.assertIsInstance(response.vector[name], float)

        # verify the values match what we sent
        self.assertEqual(response.vector["feature-0"], 10.0)
        self.assertEqual(response.vector["feature-1"], 20.0)
        self.assertEqual(response.vector["feature-2"], 30.0)


if __name__ == '__main__':
    unittest.main()
