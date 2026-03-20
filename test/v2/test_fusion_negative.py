from __future__ import absolute_import

import unittest

import boonamber
from boonamber import ApiException
from test.v2.create_test_client import create_test_client


class TestFusionNegative(unittest.TestCase):
    """Negative test cases for sensor fusion in the V2 API"""

    def setUp(self):
        self.api = create_test_client()
        self.label = "python:v2:tests-fusion-negative"

        # create and configure a model for tests that need a valid model
        postModels = boonamber.PostModelRequest(label=self.label)
        models = self.api.post_model(postModels)
        assert models.label == self.label
        self.model_id = models.id

        # configure model with 2 features
        features = [
            boonamber.FeatureConfig(name="feature-0", fusion_rule="submit"),
            boonamber.FeatureConfig(name="feature-1", fusion_rule="nosubmit"),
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

    # ------------------------------------------------------------------
    # 1. Unknown feature name in put_data
    # ------------------------------------------------------------------
    def test_put_data_unknown_feature_name(self):
        """Send a FusionFeature with a name that doesn't match any configured feature."""
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="nonexistent-feature", value=1.0)]
        )
        with self.assertRaises(ApiException):
            self.api.put_data(model_id=self.model_id, body=body)

    # ------------------------------------------------------------------
    # 2. Duplicate feature names in put_data
    # ------------------------------------------------------------------
    def test_put_data_duplicate_feature_names(self):
        """Send two FusionFeature entries with the same name."""
        body = boonamber.PutDataRequest(
            vector=[
                boonamber.FusionFeature(name="feature-0", value=1.0),
                boonamber.FusionFeature(name="feature-0", value=2.0),
            ]
        )
        with self.assertRaises(ApiException):
            self.api.put_data(model_id=self.model_id, body=body)

    # ------------------------------------------------------------------
    # 3. put_data to a non-existent model
    # ------------------------------------------------------------------
    def test_put_data_nonexistent_model(self):
        """Send put_data to a non-existent model ID."""
        body = boonamber.PutDataRequest(
            vector=[boonamber.FusionFeature(name="feature-0", value=1.0)]
        )
        with self.assertRaises(ApiException):
            self.api.put_data(model_id="non-existant-id", body=body)

    # ------------------------------------------------------------------
    # 4. Invalid fusion_rule values raise ValueError client-side
    # ------------------------------------------------------------------
    def test_invalid_fusion_rule_value(self):
        """Verify that invalid fusion_rule values raise ValueError."""
        # FeatureConfig with invalid fusion_rule
        with self.assertRaises(ValueError):
            boonamber.FeatureConfig(name="feature-0", fusion_rule="invalid")

        # PutDataRequest with invalid fusion_rule
        with self.assertRaises(ValueError):
            boonamber.PutDataRequest(
                vector=[boonamber.FusionFeature(name="feature-0", value=1.0)],
                fusion_rule="invalid",
            )


if __name__ == '__main__':
    unittest.main()
