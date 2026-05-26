import importlib.util
import unittest
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
APP_PATH = ROOT / "UI" / "app.py"

spec = importlib.util.spec_from_file_location("ui_app", APP_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ProjectionCompatibilityTests(unittest.TestCase):
    def test_create_projection_works_with_current_sklearn(self):
        ref_emb = np.random.default_rng(0).normal(size=(30, 512)).astype(float)
        prod_emb = np.random.default_rng(1).normal(size=(30, 512)).astype(float)

        ref_3d, prod_3d, projection_type = module.create_projection(ref_emb, prod_emb)

        self.assertEqual(ref_3d.shape, (30, 3))
        self.assertEqual(prod_3d.shape, (30, 3))
        self.assertIn(projection_type, {"TSNE", "PCA fallback"})


if __name__ == "__main__":
    unittest.main()
