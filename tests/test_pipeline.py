import unittest
import retail_pipeline
class PipelineTests(unittest.TestCase):
    def test_synthetic_invariants(self):
        retail_pipeline.selftest()
if __name__=="__main__": unittest.main()
