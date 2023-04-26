from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.custom import Custom
from diagrams.onprem.compute import Server
from diagrams.onprem.database import PostgreSQL
from diagrams.onprem.client import Users
from diagrams.generic.storage import Storage
from diagrams.programming.framework import FastAPI 
from diagrams.onprem.network import Nginx
from diagrams.onprem.network import Traefik

CWD = Path.cwd()

with Diagram("On Premise", show=False, filename="output/onprem"):
    users = Users("Your Teams")

    with Cluster("Your System"):
        with Cluster("Reliably On Premise (containers, K8S, VMs...)"):
            with Cluster("LB"):
                ingress = Traefik("reverse proxy")

            with Cluster("Endpoints"):
                with Cluster("API"):
                    api = FastAPI("api")

                with Cluster("Frontend"):
                    frontend = Nginx("frontend")

                endpoints = [api, frontend]
            
            with Cluster("Database"):
                primary = PostgreSQL("db")
                api >> primary

            ingress >> endpoints

        target = Server("targets")
        env = Storage("environment")

        with Cluster("Reliably CLI"):
            cli = Custom("Plan Command", f"{CWD}/content/extra/reliably_generic.png")
            ctk = Custom("Chaos Toolkit", f"{CWD}/content/extra/chaostoolkit_generic.png")
            cli - Edge(style="dashed") - ctk
            cli - Edge(style="dashed") - env
            ctk - Edge(color="darkgreen") - target

    users >> cli
    cli >> Edge(label="fetches plan and run it") >> ingress
    users >> ingress