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
from diagrams.onprem.ci import GithubActions
from diagrams.generic.storage import Storage

CWD = Path.cwd()

with Diagram("GitHub", show=False, filename="output/gh"):
    users = Users("Your Teams")

    with Cluster("Reliably SaaS"):
        with Cluster("LB"):
            ingress = LoadBalancing("load-balancer")
            firewall = Armor("firewall")

        kms = KMS("KMS")
        cdn = CDN("CDN")

        with Cluster("Endpoints"):
            with Cluster("API"):
                api = Run("api")

            with Cluster("Frontend"):
                frontend = Run("frontend")

            endpoints = [api, frontend]
            api - Edge(style="dashed", label="encrypts org integrations") - kms
        
        cdn << frontend
            
        with Cluster("Database HA"):
            primary = PostgreSQL("leader")
            primary - PostgreSQL("replica")
            api >> primary

        ingress - Edge(style="dashed") - firewall
        ingress >> endpoints

    with Cluster("GitHub"):
        workflow  = GithubActions("Reliably Workflow")
        env = Storage("environment")
        with Cluster("CLI"):
            cli = Custom("Plan Command", f"{CWD}/content/extra/reliably_generic.png")
            ctk = Custom("Chaos Toolkit", f"{CWD}/content/extra/chaostoolkit_generic.png")
            cli - Edge(style="dashed") - ctk
        cli - Edge(style="dashed") - env
        workflow - Edge(style="dashed", label="attaches") - env
        workflow - cli

    with Cluster("Your System"):
        target = Server("targets")
        ctk - Edge(color="darkgreen") - target

    users >> ingress
    api >> Edge(label="triggers") >> workflow
    cli >> Edge(label="fetches plan and run it") >> ingress