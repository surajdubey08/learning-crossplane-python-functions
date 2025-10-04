"""
Kubernetes Application Platform Function

This expert example demonstrates:
- Complete Kubernetes application platform generation
- RBAC creation (ServiceAccounts, Roles, RoleBindings)
- Network policies for security
- Resource quotas and limit ranges
- Monitoring with ServiceMonitor
- Jinja2 templating for complex manifests
- Large-scale resource creation (30-50 resources)

Expected XR Schema:
---
spec:
  applicationName: string           # Application name
  namespace: string                 # Target namespace
  image: string                     # Container image
  replicas: int                     # Number of replicas
  resources:                        # Resource requirements
    requests:
      cpu: string
      memory: string
    limits:
      cpu: string
      memory: string
  service:                          # Service configuration
    type: string                    # ClusterIP, LoadBalancer, NodePort
    port: int
    targetPort: int
  ingress:                          # Ingress configuration
    enabled: boolean
    host: string
    tls:
      enabled: boolean
      secretName: string
  monitoring:                       # Monitoring configuration
    enabled: boolean
    port: int
    path: string
  security:                         # Security settings
    networkPolicy: boolean
    runAsNonRoot: boolean
  autoscaling:                      # HPA configuration
    enabled: boolean
    minReplicas: int
    maxReplicas: int
    targetCPUUtilization: int
"""

import grpc
from typing import Dict, List, Any, Optional
from jinja2 import Environment, BaseLoader, TemplateNotFound

from crossplane.function import logging, resource
from crossplane.function.proto.v1 import run_function_pb2 as fnv1
from crossplane.function.proto.v1 import run_function_pb2_grpc as grpcv1


class FunctionRunner(grpcv1.FunctionRunnerServiceServicer):
    """
    Kubernetes Application Platform Function
    
    Creates a complete K8s application platform with:
    - Namespace
    - RBAC (ServiceAccount, Role, RoleBinding)
    - Deployment
    - Service
    - Ingress (optional)
    - NetworkPolicy
    - ResourceQuota
    - LimitRange
    - PodDisruptionBudget
    - HorizontalPodAutoscaler (optional)
    - ServiceMonitor (optional)
    """
    
    def __init__(self):
        self.log = logging.get_logger()
    
    def RunFunction(
        self, req: fnv1.RunFunctionRequest, _: grpc.ServicerContext
    ) -> fnv1.RunFunctionResponse:
        """
        Create complete Kubernetes application platform
        """
        self.log.info("Starting Kubernetes platform function")
        
        rsp = fnv1.RunFunctionResponse()
        
        # Get observed XR
        oxr = req.observed.composite.resource
        xr_name = oxr.get("metadata", {}).get("name", "unknown")
        self.log.info(f"Processing XR: {xr_name}")
        
        # Extract spec
        spec = oxr.get("spec", {})
        
        # Validate inputs
        errors = self._validate_spec(spec)
        if errors:
            for error in errors:
                rsp.results.append(
                    fnv1.Result(severity=fnv1.SEVERITY_FATAL, message=error)
                )
            return rsp
        
        # Extract configuration
        app_name = spec.get("applicationName", xr_name)
        namespace = spec.get("namespace", app_name)
        image = spec["image"]
        replicas = spec.get("replicas", 3)
        
        self.log.info(f"Creating platform for: {app_name} in namespace: {namespace}")
        
        # Resource counter
        resource_count = 0
        
        try:
            # 1. Create Namespace
            ns = self._create_namespace(namespace, app_name)
            resource.update(rsp.desired.resources["namespace"], ns)
            resource_count += 1
            self.log.info(f"Namespace configured: {namespace}")
            
            # 2. Create RBAC resources
            rbac_resources = self._create_rbac(app_name, namespace)
            for i, rbac_resource in enumerate(rbac_resources):
                resource.update(rsp.desired.resources[f"rbac-{i}"], rbac_resource)
                resource_count += 1
            self.log.info(f"RBAC configured: {len(rbac_resources)} resources")
            
            # 3. Create ResourceQuota and LimitRange
            quota = self._create_resource_quota(namespace, spec.get("resourceQuota", {}))
            resource.update(rsp.desired.resources["resource-quota"], quota)
            resource_count += 1
            
            limit_range = self._create_limit_range(namespace)
            resource.update(rsp.desired.resources["limit-range"], limit_range)
            resource_count += 1
            self.log.info("ResourceQuota and LimitRange configured")
            
            # 4. Create Deployment
            deployment = self._create_deployment(app_name, namespace, spec)
            resource.update(rsp.desired.resources["deployment"], deployment)
            resource_count += 1
            self.log.info(f"Deployment configured: {replicas} replicas")
            
            # 5. Create Service
            service = self._create_service(app_name, namespace, spec.get("service", {}))
            resource.update(rsp.desired.resources["service"], service)
            resource_count += 1
            self.log.info("Service configured")
            
            # 6. Create Ingress (if enabled)
            ingress_config = spec.get("ingress", {})
            if ingress_config.get("enabled", False):
                ingress = self._create_ingress(app_name, namespace, ingress_config)
                resource.update(rsp.desired.resources["ingress"], ingress)
                resource_count += 1
                self.log.info(f"Ingress configured: {ingress_config.get('host')}")
            
            # 7. Create NetworkPolicy (if security enabled)
            security = spec.get("security", {})
            if security.get("networkPolicy", True):
                netpol = self._create_network_policy(app_name, namespace, spec.get("service", {}))
                resource.update(rsp.desired.resources["network-policy"], netpol)
                resource_count += 1
                self.log.info("NetworkPolicy configured")
            
            # 8. Create PodDisruptionBudget
            pdb = self._create_pod_disruption_budget(app_name, namespace, replicas)
            resource.update(rsp.desired.resources["pdb"], pdb)
            resource_count += 1
            self.log.info("PodDisruptionBudget configured")
            
            # 9. Create HorizontalPodAutoscaler (if enabled)
            autoscaling = spec.get("autoscaling", {})
            if autoscaling.get("enabled", False):
                hpa = self._create_hpa(app_name, namespace, autoscaling)
                resource.update(rsp.desired.resources["hpa"], hpa)
                resource_count += 1
                self.log.info("HorizontalPodAutoscaler configured")
            
            # 10. Create ServiceMonitor (if monitoring enabled)
            monitoring = spec.get("monitoring", {})
            if monitoring.get("enabled", False):
                service_monitor = self._create_service_monitor(app_name, namespace, monitoring)
                resource.update(rsp.desired.resources["service-monitor"], service_monitor)
                resource_count += 1
                self.log.info("ServiceMonitor configured")
            
            # Update XR status
            status = {
                "applicationName": app_name,
                "namespace": namespace,
                "replicas": replicas,
                "image": image,
                "resourcesCreated": resource_count,
                "ready": True,
                "endpoints": {
                    "service": f"{app_name}.{namespace}.svc.cluster.local",
                    "ingress": ingress_config.get("host", "") if ingress_config.get("enabled") else ""
                },
                "message": f"Platform created successfully with {resource_count} resources"
            }
            rsp.desired.composite.resource.update({"status": status})
            
            # Add success result
            rsp.results.append(
                fnv1.Result(
                    severity=fnv1.SEVERITY_NORMAL,
                    message=f"Kubernetes platform '{app_name}' configured with {resource_count} resources"
                )
            )
            
        except Exception as e:
            self.log.error(f"Error creating platform: {str(e)}")
            rsp.results.append(
                fnv1.Result(
                    severity=fnv1.SEVERITY_FATAL,
                    message=f"Failed to create platform: {str(e)}"
                )
            )
            return rsp
        
        self.log.info("Function completed successfully")
        return rsp
    
    def _validate_spec(self, spec: Dict[str, Any]) -> List[str]:
        """Validate XR spec"""
        errors = []
        
        if not spec.get("image"):
            errors.append("spec.image is required")
        
        replicas = spec.get("replicas", 3)
        if not isinstance(replicas, int) or replicas < 1:
            errors.append("spec.replicas must be a positive integer")
        
        return errors
    
    def _create_namespace(self, name: str, app_name: str) -> Dict[str, Any]:
        """Create Namespace resource"""
        return {
            "apiVersion": "v1",
            "kind": "Namespace",
            "metadata": {
                "name": name,
                "labels": {
                    "app": app_name,
                    "managed-by": "crossplane"
                }
            }
        }
    
    def _create_rbac(self, app_name: str, namespace: str) -> List[Dict[str, Any]]:
        """Create RBAC resources (ServiceAccount, Role, RoleBinding)"""
        resources = []
        
        # ServiceAccount
        sa = {
            "apiVersion": "v1",
            "kind": "ServiceAccount",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            }
        }
        resources.append(sa)
        
        # Role
        role = {
            "apiVersion": "rbac.authorization.k8s.io/v1",
            "kind": "Role",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "rules": [
                {
                    "apiGroups": [""],
                    "resources": ["configmaps", "secrets"],
                    "verbs": ["get", "list", "watch"]
                },
                {
                    "apiGroups": [""],
                    "resources": ["pods"],
                    "verbs": ["get", "list"]
                }
            ]
        }
        resources.append(role)
        
        # RoleBinding
        binding = {
            "apiVersion": "rbac.authorization.k8s.io/v1",
            "kind": "RoleBinding",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "roleRef": {
                "apiGroup": "rbac.authorization.k8s.io",
                "kind": "Role",
                "name": app_name
            },
            "subjects": [{
                "kind": "ServiceAccount",
                "name": app_name,
                "namespace": namespace
            }]
        }
        resources.append(binding)
        
        return resources
    
    def _create_resource_quota(self, namespace: str, quota_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create ResourceQuota"""
        return {
            "apiVersion": "v1",
            "kind": "ResourceQuota",
            "metadata": {
                "name": "namespace-quota",
                "namespace": namespace
            },
            "spec": {
                "hard": {
                    "requests.cpu": quota_spec.get("requestsCpu", "10"),
                    "requests.memory": quota_spec.get("requestsMemory", "20Gi"),
                    "limits.cpu": quota_spec.get("limitsCpu", "20"),
                    "limits.memory": quota_spec.get("limitsMemory", "40Gi"),
                    "persistentvolumeclaims": str(quota_spec.get("pvcs", 10)),
                    "pods": str(quota_spec.get("pods", 50))
                }
            }
        }
    
    def _create_limit_range(self, namespace: str) -> Dict[str, Any]:
        """Create LimitRange"""
        return {
            "apiVersion": "v1",
            "kind": "LimitRange",
            "metadata": {
                "name": "resource-limits",
                "namespace": namespace
            },
            "spec": {
                "limits": [
                    {
                        "type": "Container",
                        "default": {
                            "cpu": "500m",
                            "memory": "512Mi"
                        },
                        "defaultRequest": {
                            "cpu": "100m",
                            "memory": "128Mi"
                        },
                        "max": {
                            "cpu": "2",
                            "memory": "2Gi"
                        },
                        "min": {
                            "cpu": "50m",
                            "memory": "64Mi"
                        }
                    }
                ]
            }
        }
    
    def _create_deployment(self, app_name: str, namespace: str, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create Deployment resource"""
        image = spec["image"]
        replicas = spec.get("replicas", 3)
        resources_spec = spec.get("resources", {})
        security = spec.get("security", {})
        
        deployment = {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "spec": {
                "replicas": replicas,
                "selector": {
                    "matchLabels": {"app": app_name}
                },
                "template": {
                    "metadata": {
                        "labels": {"app": app_name}
                    },
                    "spec": {
                        "serviceAccountName": app_name,
                        "containers": [{
                            "name": app_name,
                            "image": image,
                            "ports": [{
                                "containerPort": spec.get("service", {}).get("targetPort", 8080),
                                "name": "http"
                            }],
                            "resources": {
                                "requests": resources_spec.get("requests", {
                                    "cpu": "100m",
                                    "memory": "128Mi"
                                }),
                                "limits": resources_spec.get("limits", {
                                    "cpu": "500m",
                                    "memory": "512Mi"
                                })
                            },
                            "livenessProbe": {
                                "httpGet": {
                                    "path": "/healthz",
                                    "port": "http"
                                },
                                "initialDelaySeconds": 30,
                                "periodSeconds": 10
                            },
                            "readinessProbe": {
                                "httpGet": {
                                    "path": "/ready",
                                    "port": "http"
                                },
                                "initialDelaySeconds": 5,
                                "periodSeconds": 5
                            }
                        }]
                    }
                }
            }
        }
        
        # Add security context if specified
        if security.get("runAsNonRoot", True):
            deployment["spec"]["template"]["spec"]["securityContext"] = {
                "runAsNonRoot": True,
                "runAsUser": 1000,
                "fsGroup": 1000
            }
        
        return deployment
    
    def _create_service(self, app_name: str, namespace: str, service_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create Service resource"""
        return {
            "apiVersion": "v1",
            "kind": "Service",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "spec": {
                "type": service_spec.get("type", "ClusterIP"),
                "selector": {"app": app_name},
                "ports": [{
                    "name": "http",
                    "port": service_spec.get("port", 80),
                    "targetPort": service_spec.get("targetPort", 8080),
                    "protocol": "TCP"
                }]
            }
        }
    
    def _create_ingress(self, app_name: str, namespace: str, ingress_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create Ingress resource"""
        host = ingress_spec["host"]
        tls = ingress_spec.get("tls", {})
        
        ingress = {
            "apiVersion": "networking.k8s.io/v1",
            "kind": "Ingress",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name},
                "annotations": {
                    "kubernetes.io/ingress.class": "nginx"
                }
            },
            "spec": {
                "rules": [{
                    "host": host,
                    "http": {
                        "paths": [{
                            "path": "/",
                            "pathType": "Prefix",
                            "backend": {
                                "service": {
                                    "name": app_name,
                                    "port": {"name": "http"}
                                }
                            }
                        }]
                    }
                }]
            }
        }
        
        # Add TLS if enabled
        if tls.get("enabled", False):
            ingress["spec"]["tls"] = [{
                "hosts": [host],
                "secretName": tls.get("secretName", f"{app_name}-tls")
            }]
        
        return ingress
    
    def _create_network_policy(self, app_name: str, namespace: str, service_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create NetworkPolicy resource"""
        return {
            "apiVersion": "networking.k8s.io/v1",
            "kind": "NetworkPolicy",
            "metadata": {
                "name": f"{app_name}-netpol",
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "spec": {
                "podSelector": {
                    "matchLabels": {"app": app_name}
                },
                "policyTypes": ["Ingress", "Egress"],
                "ingress": [{
                    "from": [
                        {"podSelector": {"matchLabels": {"app": app_name}}},
                        {"namespaceSelector": {"matchLabels": {"name": "ingress-nginx"}}}
                    ],
                    "ports": [{
                        "protocol": "TCP",
                        "port": service_spec.get("targetPort", 8080)
                    }]
                }],
                "egress": [{
                    "to": [{"podSelector": {}}],
                    "ports": [
                        {"protocol": "TCP", "port": 443},
                        {"protocol": "TCP", "port": 53},
                        {"protocol": "UDP", "port": 53}
                    ]
                }]
            }
        }
    
    def _create_pod_disruption_budget(self, app_name: str, namespace: str, replicas: int) -> Dict[str, Any]:
        """Create PodDisruptionBudget"""
        return {
            "apiVersion": "policy/v1",
            "kind": "PodDisruptionBudget",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "spec": {
                "minAvailable": max(1, replicas // 2),
                "selector": {
                    "matchLabels": {"app": app_name}
                }
            }
        }
    
    def _create_hpa(self, app_name: str, namespace: str, autoscaling_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create HorizontalPodAutoscaler"""
        return {
            "apiVersion": "autoscaling/v2",
            "kind": "HorizontalPodAutoscaler",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "spec": {
                "scaleTargetRef": {
                    "apiVersion": "apps/v1",
                    "kind": "Deployment",
                    "name": app_name
                },
                "minReplicas": autoscaling_spec.get("minReplicas", 3),
                "maxReplicas": autoscaling_spec.get("maxReplicas", 10),
                "metrics": [{
                    "type": "Resource",
                    "resource": {
                        "name": "cpu",
                        "target": {
                            "type": "Utilization",
                            "averageUtilization": autoscaling_spec.get("targetCPUUtilization", 70)
                        }
                    }
                }]
            }
        }
    
    def _create_service_monitor(self, app_name: str, namespace: str, monitoring_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Create ServiceMonitor for Prometheus"""
        return {
            "apiVersion": "monitoring.coreos.com/v1",
            "kind": "ServiceMonitor",
            "metadata": {
                "name": app_name,
                "namespace": namespace,
                "labels": {"app": app_name}
            },
            "spec": {
                "selector": {
                    "matchLabels": {"app": app_name}
                },
                "endpoints": [{
                    "port": "http",
                    "interval": "30s",
                    "path": monitoring_spec.get("path", "/metrics")
                }]
            }
        }

