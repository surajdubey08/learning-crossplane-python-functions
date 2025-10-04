"""
Simple ConfigMap Generator Function

This function demonstrates the fundamentals of Crossplane functions:
- Reading data from the Composite Resource (XR) spec
- Creating a single Kubernetes resource
- Updating XR status
- Logging and error handling

Expected XR Schema:
---
spec:
  configName: string       # Name of the ConfigMap to create
  data: map<string,string> # Key-value pairs for ConfigMap data

Example XR:
---
apiVersion: example.com/v1alpha1
kind: XConfig
metadata:
  name: my-config
spec:
  configName: app-config
  data:
    DATABASE_URL: postgres://db:5432/app
    API_KEY: secret123
"""

import grpc
from crossplane.function import logging, resource
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from crossplane.function.proto.v1 import run_function_pb2_grpc as grpcv1


class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    """
    FunctionRunner creates a ConfigMap based on the XR spec.
    
    This is the simplest possible Crossplane function that demonstrates
    the core concepts without additional complexity.
    """

    def __init__(self):
        """Initialize the function with a logger"""
        self.log = logging.get_logger()

    def RunFunction(
        self, req: fnv1.RunFunctionRequest, _: grpc.ServicerContext
    ) -> fnv1.RunFunctionResponse:
        """
        Main function that processes the RunFunctionRequest.
        
        This method is called by Crossplane every time the XR is reconciled.
        
        Args:
            req: RunFunctionRequest containing observed and desired state
            _: gRPC ServicerContext (unused in this simple example)
            
        Returns:
            RunFunctionResponse with desired resources and status updates
        """
        self.log.info("Starting ConfigMap generator function")

        # Initialize the response object
        rsp = fnv1.RunFunctionResponse()

        # Get the observed composite resource (XR)
        # This contains the user's input from the XR they created
        oxr = req.observed.composite.resource
        
        # Get XR metadata for logging
        xr_name = oxr.get("metadata", {}).get("name", "unknown")
        self.log.info(f"Processing XR: {xr_name}")

        # Extract the spec section from the XR
        # The spec contains all user-provided configuration
        spec = oxr.get("spec", {})
        
        # Get specific fields with default values
        config_name = spec.get("configName", "default-config")
        data = spec.get("data", {})

        self.log.info(f"Creating ConfigMap: {config_name} with {len(data)} keys")

        # Validate inputs
        if not config_name:
            self.log.error("configName is required but was empty")
            rsp.results.append(
                fnv1.Result(
                    severity=fnv1.SEVERITY_FATAL,
                    message="spec.configName is required and cannot be empty"
                )
            )
            return rsp

        if not data:
            self.log.warning("No data provided, creating empty ConfigMap")

        # Build the ConfigMap resource as a dictionary
        # This follows the standard Kubernetes ConfigMap schema
        configmap = {
            "apiVersion": "v1",
            "kind": "ConfigMap",
            "metadata": {
                "name": config_name,
                "labels": {
                    "app": "crossplane-function",
                    "managed-by": "crossplane",
                    "function": "configmap-generator"
                },
                "annotations": {
                    "crossplane.io/external-name": config_name,
                    "generated-by": "function-configmap"
                }
            },
            "data": data
        }

        # Add the ConfigMap to the desired state
        # The key "configmap" uniquely identifies this resource
        # Crossplane will create/update the actual ConfigMap based on this
        resource.update(rsp.desired.resources["configmap"], configmap)

        self.log.info(f"ConfigMap {config_name} added to desired state")

        # Update the XR status to provide feedback to users
        # This appears in `kubectl get xconfig my-config -o yaml`
        status = {
            "configMapName": config_name,
            "keysCount": len(data),
            "ready": True,
            "message": "ConfigMap configured successfully"
        }
        rsp.desired.composite.resource.update({"status": status})

        # Add a result condition
        # This appears as a Condition on the XR and can be used by other tools
        rsp.results.append(
            fnv1.Result(
                severity=fnv1.SEVERITY_NORMAL,
                message=f"ConfigMap '{config_name}' configured with {len(data)} keys"
            )
        )

        self.log.info("Function completed successfully")
        return rsp

