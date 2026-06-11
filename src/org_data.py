"""
Synthetic organizational knowledge graph data.
28 nodes: 6 People, 5 Projects, 6 Skills, 4 Documents, 3 Decisions, 4 Tools.
"""

NODES = [
    # PEOPLE (6)
    {
        "id": "alice_chen",
        "type": "Person",
        "name": "Alice Chen",
        "role": "CTO",
        "department": "Engineering",
        "description": "Chief Technology Officer with 15 years experience in cloud architecture and distributed systems. Leads technical strategy and oversees all engineering projects.",
    },
    {
        "id": "bob_martinez",
        "type": "Person",
        "name": "Bob Martinez",
        "role": "Lead Engineer",
        "department": "Platform Engineering",
        "description": "Lead Software Engineer specializing in Kubernetes, distributed systems, and cloud-native architectures. Key contributor to infrastructure modernization.",
    },
    {
        "id": "carol_johnson",
        "type": "Person",
        "name": "Carol Johnson",
        "role": "Senior Data Scientist",
        "department": "Data & AI",
        "description": "Senior Data Scientist with expertise in machine learning, deep learning, and data pipeline engineering. Leads ML platform development.",
    },
    {
        "id": "dave_kim",
        "type": "Person",
        "name": "Dave Kim",
        "role": "Security Engineer",
        "department": "Security",
        "description": "Security Engineer specializing in threat modeling, SIEM tools, penetration testing, and zero-trust architecture implementation.",
    },
    {
        "id": "eve_rodriguez",
        "type": "Person",
        "name": "Eve Rodriguez",
        "role": "Product Manager",
        "department": "Product",
        "description": "Product Manager focused on compliance-driven product features, data governance, and regulatory requirements integration into product roadmap.",
    },
    {
        "id": "frank_liu",
        "type": "Person",
        "name": "Frank Liu",
        "role": "Chief Compliance Officer",
        "department": "Legal & Compliance",
        "description": "Chief Compliance Officer responsible for GDPR, SOC2, HIPAA compliance programs and regulatory framework implementation across the organization.",
    },

    # PROJECTS (5)
    {
        "id": "project_titan",
        "type": "Project",
        "name": "Project Titan",
        "status": "Completed",
        "year": 2023,
        "description": "Major cloud migration initiative moving on-premises infrastructure to AWS. Involved containerization with Kubernetes and infrastructure-as-code with Terraform.",
    },
    {
        "id": "project_phoenix",
        "type": "Project",
        "name": "Project Phoenix",
        "status": "Completed",
        "year": 2023,
        "description": "Annual compliance audit covering GDPR requirements, data handling procedures, security controls assessment, and remediation planning. The last major compliance audit.",
    },
    {
        "id": "project_nova",
        "type": "Project",
        "name": "Project Nova",
        "status": "Active",
        "year": 2024,
        "description": "Machine learning platform development using MLflow for experiment tracking and model registry. Enables data science teams to train, deploy, and monitor ML models at scale.",
    },
    {
        "id": "project_shield",
        "type": "Project",
        "name": "Project Shield",
        "status": "Completed",
        "year": 2023,
        "description": "Comprehensive security overhaul implementing zero-trust network architecture and deploying Splunk SIEM for centralized log management and threat detection.",
    },
    {
        "id": "project_compass",
        "type": "Project",
        "name": "Project Compass",
        "status": "Active",
        "year": 2024,
        "description": "Data governance initiative establishing data lineage tracking, quality standards, catalog management, and data access policies across the organization.",
    },

    # SKILLS (6)
    {
        "id": "skill_python",
        "type": "Skill",
        "name": "Python",
        "category": "Programming",
        "description": "Python programming language used for data science, automation, API development, and infrastructure scripting.",
    },
    {
        "id": "skill_kubernetes",
        "type": "Skill",
        "name": "Kubernetes",
        "category": "Infrastructure",
        "description": "Container orchestration platform for deploying, scaling, and managing containerized applications in production.",
    },
    {
        "id": "skill_ml",
        "type": "Skill",
        "name": "Machine Learning",
        "category": "Data Science",
        "description": "Statistical and deep learning techniques for building predictive models, including supervised learning, neural networks, and model evaluation.",
    },
    {
        "id": "skill_security_audit",
        "type": "Skill",
        "name": "Security Auditing",
        "category": "Security",
        "description": "Systematic evaluation of security controls, vulnerability assessment, penetration testing, and compliance verification.",
    },
    {
        "id": "skill_data_eng",
        "type": "Skill",
        "name": "Data Engineering",
        "category": "Data",
        "description": "Building and maintaining data pipelines, ETL processes, data warehouse design, and data infrastructure management.",
    },
    {
        "id": "skill_compliance",
        "type": "Skill",
        "name": "Regulatory Compliance",
        "category": "Legal",
        "description": "Deep knowledge of GDPR, SOC2, HIPAA, and other regulatory frameworks, including audit preparation and compliance program management.",
    },

    # DOCUMENTS (4)
    {
        "id": "doc_cloud_arch",
        "type": "Document",
        "name": "Cloud Architecture Blueprint",
        "created": "2023-Q2",
        "description": "Detailed technical specification for AWS cloud migration including VPC design, security groups, auto-scaling policies, cost optimization strategies, and disaster recovery procedures.",
    },
    {
        "id": "doc_compliance_report",
        "type": "Document",
        "name": "2023 Compliance Audit Report",
        "created": "2023-Q4",
        "description": "Comprehensive annual compliance audit findings covering 47 GDPR controls, data handling assessment, security gaps, remediation roadmap, and compliance certification status.",
    },
    {
        "id": "doc_ml_design",
        "type": "Document",
        "name": "ML Platform Design Document",
        "created": "2024-Q1",
        "description": "Architecture guide for MLflow-based machine learning platform covering model training infrastructure, experiment tracking, model registry, and production deployment patterns.",
    },
    {
        "id": "doc_security_policy",
        "type": "Document",
        "name": "Security Policy v3.0",
        "created": "2023-Q3",
        "description": "Updated organizational security policy implementing zero-trust principles, MFA requirements, privileged access management, incident response procedures, and security monitoring standards.",
    },

    # DECISIONS (3)
    {
        "id": "decision_k8s",
        "type": "Decision",
        "name": "Standardize on Kubernetes",
        "date": "2023-Q1",
        "description": "Strategic decision to adopt Kubernetes as the standard container orchestration platform, replacing legacy deployment scripts and enabling consistent deployment across all environments.",
    },
    {
        "id": "decision_gdpr",
        "type": "Decision",
        "name": "GDPR Compliance Program Adoption",
        "date": "2023-Q4",
        "description": "Decision to implement a comprehensive GDPR compliance program including Data Protection Officer appointment, privacy-by-design principles, and data subject rights management system.",
    },
    {
        "id": "decision_zero_trust",
        "type": "Decision",
        "name": "Zero-Trust Security Architecture",
        "date": "2023-Q2",
        "description": "Decision to replace perimeter-based security with zero-trust model requiring continuous verification for all users and devices, regardless of network location.",
    },

    # TOOLS (4)
    {
        "id": "tool_aws",
        "type": "Tool",
        "name": "AWS",
        "category": "Cloud Platform",
        "description": "Amazon Web Services cloud platform providing EC2, S3, RDS, EKS, and other managed services for the organization's cloud infrastructure.",
    },
    {
        "id": "tool_terraform",
        "type": "Tool",
        "name": "Terraform",
        "category": "Infrastructure as Code",
        "description": "HashiCorp Terraform for defining and provisioning cloud infrastructure as code, enabling reproducible and version-controlled infrastructure deployments.",
    },
    {
        "id": "tool_mlflow",
        "type": "Tool",
        "name": "MLflow",
        "category": "ML Operations",
        "description": "Open source MLOps platform for managing the complete machine learning lifecycle including experiment tracking, model versioning, and deployment.",
    },
    {
        "id": "tool_splunk",
        "type": "Tool",
        "name": "Splunk SIEM",
        "category": "Security",
        "description": "Splunk Security Information and Event Management platform for centralized log aggregation, real-time threat detection, security analytics, and compliance reporting.",
    },
]

# (source_id, target_id, attributes)
EDGES = [
    # PERSON -> PROJECT : WORKED_ON
    ("alice_chen", "project_titan", {"relationship": "WORKED_ON", "role": "Executive Sponsor", "contribution": "Defined technical strategy and approved architecture decisions"}),
    ("alice_chen", "project_shield", {"relationship": "WORKED_ON", "role": "Executive Sponsor", "contribution": "Championed zero-trust adoption and secured budget for security overhaul"}),
    ("bob_martinez", "project_titan", {"relationship": "WORKED_ON", "role": "Technical Lead", "contribution": "Led Kubernetes cluster design and Terraform module development"}),
    ("bob_martinez", "project_nova", {"relationship": "WORKED_ON", "role": "Infrastructure Lead", "contribution": "Designed MLflow deployment architecture and Kubernetes infrastructure"}),
    ("carol_johnson", "project_nova", {"relationship": "WORKED_ON", "role": "Lead Data Scientist", "contribution": "Defined ML platform requirements and led model training pipeline development"}),
    ("carol_johnson", "project_compass", {"relationship": "WORKED_ON", "role": "Data Architect", "contribution": "Designed data lineage framework and catalog schema"}),
    ("dave_kim", "project_phoenix", {"relationship": "WORKED_ON", "role": "Security Assessor", "contribution": "Conducted security controls assessment and identified GDPR security gaps"}),
    ("dave_kim", "project_shield", {"relationship": "WORKED_ON", "role": "Lead Engineer", "contribution": "Architected zero-trust network and implemented Splunk SIEM"}),
    ("eve_rodriguez", "project_phoenix", {"relationship": "WORKED_ON", "role": "Product Owner", "contribution": "Managed audit timeline, stakeholder communication, and remediation tracking"}),
    ("eve_rodriguez", "project_compass", {"relationship": "WORKED_ON", "role": "Product Manager", "contribution": "Defined product requirements for data governance features"}),
    ("frank_liu", "project_phoenix", {"relationship": "WORKED_ON", "role": "Compliance Lead", "contribution": "Led GDPR assessment, coordinated with external auditors, produced compliance report"}),
    ("frank_liu", "project_compass", {"relationship": "WORKED_ON", "role": "Governance Lead", "contribution": "Established data governance policies and regulatory framework"}),

    # PERSON -> SKILL : HAS_SKILL
    ("alice_chen", "skill_kubernetes", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 6}),
    ("alice_chen", "skill_python", {"relationship": "HAS_SKILL", "proficiency": "Advanced", "years": 12}),
    ("bob_martinez", "skill_kubernetes", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 5}),
    ("bob_martinez", "skill_python", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 10}),
    ("bob_martinez", "skill_data_eng", {"relationship": "HAS_SKILL", "proficiency": "Advanced", "years": 4}),
    ("carol_johnson", "skill_ml", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 7}),
    ("carol_johnson", "skill_python", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 9}),
    ("carol_johnson", "skill_data_eng", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 5}),
    ("dave_kim", "skill_security_audit", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 8}),
    ("dave_kim", "skill_compliance", {"relationship": "HAS_SKILL", "proficiency": "Advanced", "years": 5}),
    ("eve_rodriguez", "skill_compliance", {"relationship": "HAS_SKILL", "proficiency": "Advanced", "years": 6}),
    ("frank_liu", "skill_compliance", {"relationship": "HAS_SKILL", "proficiency": "Expert", "years": 15}),
    ("frank_liu", "skill_security_audit", {"relationship": "HAS_SKILL", "proficiency": "Intermediate", "years": 4}),

    # PROJECT -> TOOL : USED_TOOL
    ("project_titan", "tool_aws", {"relationship": "USED_TOOL", "purpose": "Primary cloud platform for EC2, EKS, S3, and RDS services"}),
    ("project_titan", "tool_terraform", {"relationship": "USED_TOOL", "purpose": "Infrastructure provisioning and configuration management"}),
    ("project_nova", "tool_mlflow", {"relationship": "USED_TOOL", "purpose": "ML experiment tracking, model registry, and deployment"}),
    ("project_nova", "tool_aws", {"relationship": "USED_TOOL", "purpose": "GPU instances for model training and S3 for data storage"}),
    ("project_shield", "tool_splunk", {"relationship": "USED_TOOL", "purpose": "SIEM deployment for centralized logging and threat detection"}),
    ("project_phoenix", "tool_splunk", {"relationship": "USED_TOOL", "purpose": "Security log analysis and compliance evidence collection"}),

    # PROJECT -> DOCUMENT : PRODUCED
    ("project_titan", "doc_cloud_arch", {"relationship": "PRODUCED", "doc_type": "Technical Specification"}),
    ("project_phoenix", "doc_compliance_report", {"relationship": "PRODUCED", "doc_type": "Audit Report"}),
    ("project_nova", "doc_ml_design", {"relationship": "PRODUCED", "doc_type": "Design Document"}),
    ("project_shield", "doc_security_policy", {"relationship": "PRODUCED", "doc_type": "Policy Document"}),

    # PROJECT -> DECISION : MADE_DECISION
    ("project_titan", "decision_k8s", {"relationship": "MADE_DECISION", "rationale": "Standardization needed for cloud-native deployment"}),
    ("project_phoenix", "decision_gdpr", {"relationship": "MADE_DECISION", "rationale": "Audit findings required comprehensive GDPR program"}),
    ("project_shield", "decision_zero_trust", {"relationship": "MADE_DECISION", "rationale": "Security assessment revealed perimeter model inadequacy"}),

    # DECISION -> DOCUMENT : DOCUMENTED_IN
    ("decision_k8s", "doc_cloud_arch", {"relationship": "DOCUMENTED_IN"}),
    ("decision_gdpr", "doc_compliance_report", {"relationship": "DOCUMENTED_IN"}),
    ("decision_zero_trust", "doc_security_policy", {"relationship": "DOCUMENTED_IN"}),
]
