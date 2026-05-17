graph LR
    %% External Data Sources Subgraph
    subgraph ExtSources ["External Data Sources"]
        M_API["Mastodon Network<br>(aus.social & multi-servers)"]
        B_API["BlueSky API<br>(Media Accounts)"]
        G_HTTP["GDELT GKG 2.0 Feed<br>(Global News Coordinates)"]
        W_BOM["Bureau of Meteorology (BoM)<br>(DWO CSV / JSON Interface)"]
    end

    %% Kubernetes Cluster Subgraph
    subgraph K8sCluster ["Kubernetes Cluster (comp90024)"]
        
        subgraph SecConfig ["Configurations & Access Controls"]
            K8sSecret["Kubernetes Secret<br>(API Tokens & ES Credentials)"]
        end

        subgraph NS_Harvester ["Namespace: harvesters"]
            Harvester_M["Mastodon Harvester<br>(Pod - Event Triggered)"]
            Harvester_B["BlueSky Harvester<br>(Pod - Timer Triggered)"]
            Harvester_G["GDELT Harvester & Enricher<br>(CronJob)"]
            Harvester_W["BoM Weather Backfiller<br>(Job)"]
        end

        subgraph NS_Fission ["Namespace: fission-serverless"]
            F_Router["Fission Router<br>(Ingress / Service Mapping)"]
            F_Env["Python 3.9 Environment Pool<br>(poolmgr Pre-warmed Pods)"]
            Fn_Middleware["Middleware Function<br>(Schema Homogenization Pod)"]
            Fn_Ingest["Ingest Function<br>(Deterministic Upsert Pod)"]
        end

        subgraph NS_Storage ["Namespace: database"]
            ES_Sts["Elasticsearch Cluster<br>(StatefulSet - its)"]
            ES_PVC["Storage Volumes<br>(PersistentVolumeClaim - pvc)"]
            Kibana_Dep["Kibana Dashboard<br>(Deployment - deploy)"]
        end
    end

    %% Frontend Subgraph
    subgraph Frontend ["Frontend & Rich Analytics"]
        Jupyter["Jupyter Notebook<br>(Data Visualisation & Aggs)"]
    end

    %% Data Flow & Communications
    M_API -->|Stream Inflow| Harvester_M
    B_API -->|REST API Poll| Harvester_B
    G_HTTP -->|Download Feed & Scrape Context| Harvester_G
    W_BOM -->|Time-loop Monthly CSV / Live JSON| Harvester_W

    K8sSecret -.->|Inject Env Variables| Harvester_M
    K8sSecret -.->|Inject Env Variables| Harvester_B
    K8sSecret -.->|Auth Verification| Fn_Ingest

    Harvester_M -->|HTTP POST Payload| F_Router
    Harvester_B -->|HTTP POST Payload| F_Router
    Harvester_G -->|HTTP POST Payload| F_Router
    Harvester_W -->|HTTP POST Bulk JSON| F_Router

    F_Router -->|URL Routing| Fn_Middleware
    F_Env -.->|Dynamic Scale-to-Zero Pods| Fn_Middleware
    F_Env -.->|Dynamic Scale-to-Zero Pods| Fn_Ingest
    
    Fn_Middleware -->|Normalized Headers / Decomposed Items| Fn_Ingest
    Fn_Ingest -->|Bulk Upsert with Deterministic _id| ES_Sts
    ES_Sts === ES_PVC

    ES_Sts -.->|Internal Port Access| Kibana_Dep
    
    Jupyter ===|kubectl port-forward Tunnel| ES_Sts
    Jupyter -.->|RESTful Search & Aggregation Queries| ES_Sts

    %% Style Formatting
    classDef ext fill:#eceff1,stroke:#607d8b,stroke-width:2px;
    classDef k8s fill:#e3f2fd,stroke:#1e88e5,stroke-width:2px;
    classDef fission fill:#fff3e0,stroke:#f57c00,stroke-width:2px;
    classDef storage fill:#e8f5e9,stroke:#43a047,stroke-width:2px;
    classDef front fill:#f3e5f5,stroke:#8e24aa,stroke-width:2px;

    class M_API,B_API,G_HTTP,W_BOM ext;
    class Harvester_M,Harvester_B,Harvester_G,Harvester_W,K8sSecret k8s;
    class F_Router,F_Env,Fn_Middleware,Fn_Ingest fission;
    class ES_Sts,ES_PVC,Kibana_Dep storage;
    class Jupyter front;