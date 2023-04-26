from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.gcp.network import Armor
from diagrams.gcp.network import LoadBalancing
from diagrams.gcp.compute import Run
from diagrams.gcp.network import CDN
from diagrams.gcp.security import KMS
from diagrams.gcp.security import Iam
from diagrams.custom import Custom
from diagrams.onprem.compute import Server
from diagrams.onprem.database import PostgreSQL
from diagrams.onprem.client import Users

CWD = Path.cwd()

with Diagram("Cloud", show=False, filename="output/cloud"):
    users = Users("Your Teams")

    with Cluster("Reliably SaaS"):
        with Cluster("LB"):
            ingress = LoadBalancing("load-balancer")
            firewall = Armor("firewall")

        kms = KMS("KMS")
        cdn = CDN("CDN")
        sm = Custom("Secret Manager", f"{CWD}/content/extra/gcp_secretmanager.png")

        with Cluster("Endpoints"):
            with Cluster("API"):
                api = Run("api")

            with Cluster("Frontend"):
                frontend = Run("frontend")

            endpoints = [api, frontend]
            api >> Edge(label="writes org environments") >> sm
        
        with Cluster("Database HA"):
            primary = PostgreSQL("leader")
            primary - PostgreSQL("replica")
            api >> primary
            api - Edge(style="dashed", label="encrypts org environments/integrations") - kms


        with Cluster("Scheduled Jobs"):
            with Cluster("Job"):
                job = Custom("Plan Command", f"{CWD}/content/extra/reliably_generic.png")
                ctk = Custom("Chaos Toolkit", f"{CWD}/content/extra/chaostoolkit_generic.png")
                job - Edge(style="dashed") - ctk
                iam = Iam("Allowed Roles")

            sm << Edge(label="mounts experiment environment/integrations") << job
            api >> Edge(forward=True, reverse=True) >> job
            jobs = [job]

        cdn << frontend
            
        ingress - Edge(style="dashed") - firewall
        ingress >> endpoints

    with Cluster("Your System"):
        target = Server("targets")
        ctk - Edge(color="darkgreen") - target

    users >> ingress