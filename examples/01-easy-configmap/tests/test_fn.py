"""
Unit tests for the ConfigMap generator function

These tests demonstrate how to test Crossplane functions without
requiring a Kubernetes cluster.
"""

import unittest
from function.fn import FunctionRunner
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from google.protobuf import struct_pb2


class TestConfigMapFunction(unittest.TestCase):
    """Test suite for ConfigMap generator function"""

    def setUp(self):
        """Set up test fixtures"""
        self.runner = FunctionRunner()

    def test_creates_configmap_with_valid_spec(self):
        """Test that function creates a ConfigMap with valid inputs"""
        # Create a test request
        req = fnv1.RunFunctionRequest()
        
        # Build the XR with spec
        xr_dict = {
            "apiVersion": "example.com/v1alpha1",
            "kind": "XConfig",
            "metadata": {
                "name": "test-config"
            },
            "spec": {
                "configName": "my-app-config",
                "data": {
                    "key1": "value1",
                    "key2": "value2"
                }
            }
        }
        
        # Convert dict to protobuf Struct
        req.observed.composite.resource.update(xr_dict)
        
        # Run the function
        rsp = self.runner.RunFunction(req, None)
        
        # Assert ConfigMap was created
        self.assertIn("configmap", rsp.desired.resources)
        
        # Get the ConfigMap resource
        cm_resource = rsp.desired.resources["configmap"].resource
        
        # Verify ConfigMap structure
        self.assertEqual(cm_resource["apiVersion"], "v1")
        self.assertEqual(cm_resource["kind"], "ConfigMap")
        self.assertEqual(cm_resource["metadata"]["name"], "my-app-config")
        
        # Verify data
        self.assertEqual(cm_resource["data"]["key1"], "value1")
        self.assertEqual(cm_resource["data"]["key2"], "value2")
        
        # Verify status was updated
        status = rsp.desired.composite.resource["status"]
        self.assertEqual(status["configMapName"], "my-app-config")
        self.assertEqual(status["keysCount"], 2)
        self.assertTrue(status["ready"])

    def test_creates_configmap_with_empty_data(self):
        """Test that function handles empty data gracefully"""
        req = fnv1.RunFunctionRequest()
        
        xr_dict = {
            "metadata": {"name": "test"},
            "spec": {
                "configName": "empty-config",
                "data": {}
            }
        }
        
        req.observed.composite.resource.update(xr_dict)
        rsp = self.runner.RunFunction(req, None)
        
        # Should still create ConfigMap
        self.assertIn("configmap", rsp.desired.resources)
        cm = rsp.desired.resources["configmap"].resource
        self.assertEqual(cm["data"], {})

    def test_returns_error_for_missing_config_name(self):
        """Test that function validates required fields"""
        req = fnv1.RunFunctionRequest()
        
        xr_dict = {
            "metadata": {"name": "test"},
            "spec": {
                "configName": "",  # Empty name
                "data": {"key": "value"}
            }
        }
        
        req.observed.composite.resource.update(xr_dict)
        rsp = self.runner.RunFunction(req, None)
        
        # Should return fatal error
        self.assertEqual(len(rsp.results), 1)
        self.assertEqual(rsp.results[0].severity, fnv1.SEVERITY_FATAL)
        
        # Should not create ConfigMap
        self.assertNotIn("configmap", rsp.desired.resources)

    def test_uses_default_config_name(self):
        """Test that function uses default when configName is not provided"""
        req = fnv1.RunFunctionRequest()
        
        xr_dict = {
            "metadata": {"name": "test"},
            "spec": {
                # No configName provided
                "data": {"key": "value"}
            }
        }
        
        req.observed.composite.resource.update(xr_dict)
        rsp = self.runner.RunFunction(req, None)
        
        # Should use default name
        cm = rsp.desired.resources["configmap"].resource
        self.assertEqual(cm["metadata"]["name"], "default-config")

    def test_adds_success_result(self):
        """Test that function adds a success result message"""
        req = fnv1.RunFunctionRequest()
        
        xr_dict = {
            "metadata": {"name": "test"},
            "spec": {
                "configName": "test-config",
                "data": {"a": "1", "b": "2", "c": "3"}
            }
        }
        
        req.observed.composite.resource.update(xr_dict)
        rsp = self.runner.RunFunction(req, None)
        
        # Should have one result
        self.assertEqual(len(rsp.results), 1)
        result = rsp.results[0]
        
        # Verify result properties
        self.assertEqual(result.severity, fnv1.SEVERITY_NORMAL)
        self.assertIn("test-config", result.message)
        self.assertIn("3 keys", result.message)

    def test_adds_labels_and_annotations(self):
        """Test that ConfigMap has proper labels and annotations"""
        req = fnv1.RunFunctionRequest()
        
        xr_dict = {
            "metadata": {"name": "test"},
            "spec": {
                "configName": "labeled-config",
                "data": {"key": "value"}
            }
        }
        
        req.observed.composite.resource.update(xr_dict)
        rsp = self.runner.RunFunction(req, None)
        
        cm = rsp.desired.resources["configmap"].resource
        metadata = cm["metadata"]
        
        # Check labels
        self.assertIn("labels", metadata)
        self.assertEqual(metadata["labels"]["managed-by"], "crossplane")
        
        # Check annotations
        self.assertIn("annotations", metadata)
        self.assertEqual(
            metadata["annotations"]["crossplane.io/external-name"],
            "labeled-config"
        )


if __name__ == "__main__":
    unittest.main()

