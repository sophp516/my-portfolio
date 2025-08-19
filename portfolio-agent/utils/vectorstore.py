import chromadb
from chromadb.config import Settings
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
import os, re

class PortfolioVectorStore:
    def __init__(self):
        self.ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.embeddings = OllamaEmbeddings(
            model="mistral",  # Use mistral for embeddings - it's already available
            base_url=self.ollama_url
        )

        # Initialize ChromaDB client (using in-memory for now to avoid file permission issues)
        self.client = chromadb.Client(
            settings=Settings(anonymized_telemetry=False)
        )

        # Create or get collection
        self.collection_name = "sophie_portfolio"
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

        # Initialize vector store
        self.vectorstore = Chroma(
            client=self.client,
            collection_name=self.collection_name,
            embedding_function=self.embeddings
        )

        # Store raw portfolio data for keyword search
        self.portfolio_data = []

        # Initialize with portfolio data
        self._initialize_portfolio_data()

    def _initialize_portfolio_data(self):
        """Initialize the vector store with Sophie's portfolio data"""
        # Clear existing collection to ensure fresh data
        try:
            results = self.collection.get()
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                print("Cleared existing ChromaDB collection")
        except Exception as e:
            print(f"Error clearing collection: {e}")

        portfolio_data = [
            # Education
            {
                "content": "Sophie Park attends Dartmouth College in Hanover, NH. She is pursuing a Bachelor of Arts with a major in Computer Science. Her GPA is 3.98 and she was in the 2023 First Honor Group. She is expected to graduate in July 2027.",
                "metadata": {"category": "education", "type": "academic_background",
                             "institution": "Dartmouth College"},
                "keywords": ["dartmouth", "computer science", "education", "college", "gpa", "graduation"]
            },

            # Current Experience - Caterpillar
            {
                "content": "Software Engineering Intern at Caterpillar Inc. (May 2025 - Present): Created and integrated an AI agent registry system into Caterpillar's internal agent platform using LangGraph Server, enabling communication with over 200 externally developed agents via the ACP protocol.",
                "metadata": {"category": "experience", "type": "current_role", "company": "Caterpillar Inc",
                             "role": "Software Engineering Intern"},
                "keywords": ["caterpillar", "software engineering", "intern", "ai", "langgraph", "agent"]
            },
            {
                "content": "At Caterpillar: Developed a Retrieve-and-Augment (RAG) AI agent with text extraction and data transformation capabilities using LangGraph, Azure AI Search, and Blob Storage. Serving 3000+ users, the cloud-based agent matches the performance of the existing local ChromaDB system while improving scalability and reducing dependencies.",
                "metadata": {"category": "experience", "type": "current_role", "company": "Caterpillar Inc",
                             "role": "Software Engineering Intern",
                             "technologies": "LangGraph, Azure AI Search, Blob Storage, ChromaDB"},
                "keywords": ["caterpillar", "rag", "ai", "langgraph", "azure", "chromadb", "cloud"]
            },
            {
                "content": "At Caterpillar: Built a vision agent using a DALL·E model to identify machinery parts, increasing worker productivity by 270%. Won 1st place in the Caterpillar IT Hackathon for building a company onboarding agent with ticket automation, Workday task tracking, and RAG capabilities.",
                "metadata": {"category": "experience", "type": "current_role", "company": "Caterpillar Inc",
                             "role": "Software Engineering Intern", "technologies": "DALL-E, RAG, Workday"},
                "keywords": ["caterpillar", "vision", "dall-e", "hackathon", "workday", "automation"]
            },

            # DALI Lab Experience
            {
                "content": "Production Lead (Core Leadership) and Software Engineer at DALI Lab, Dartmouth College (January 2024 - Present): Managed CI/CD pipelines and access control for tools like GitHub and AWS and maintained code templates. Built 50+ automations with Zapier to streamline hiring, workshops, partnerships, and project delivery.",
                "metadata": {"category": "experience", "type": "leadership", "organization": "DALI Lab",
                             "role": "Production Lead", "technologies": "CI/CD, GitHub, AWS, Zapier"},
                "keywords": ["dali", "production lead", "leadership", "cicd", "github", "aws", "zapier", "automation"]
            },
            {
                "content": "At DALI Lab: Led a team of engineers for client projects in 10-week Agile sprints as the developer mentor, contributing 20+ hours/week and successfully shipping 4+ digital projects.",
                "metadata": {"category": "experience", "type": "leadership", "organization": "DALI Lab",
                             "role": "Production Lead", "methodology": "Agile"},
                "keywords": ["dali", "team lead", "agile", "mentor", "projects", "engineering"]
            },

            # PixCell Experience
            {
                "content": "Full-stack Developer at PixCell, Hanover, NH (August 2024 - March 2025): Developed an OS for a Raspberry Pi-based digital microscope, reducing time-to-diagnosis by 200% compared to the traditional Mouse and Monitor approach, streamlining cancer diagnosis for pathologists.",
                "metadata": {"category": "experience", "type": "previous_role", "company": "PixCell",
                             "role": "Full-stack Developer", "technologies": "Raspberry Pi, OS Development"},
                "keywords": ["pixcell", "full-stack", "raspberry pi", "os", "microscope", "healthcare", "cancer"]
            },
            {
                "content": "At PixCell: Built a React.js frontend connecting to AWS SageMaker cancer cell diagnosis models and S3-stored images. Dockerized the frontend for independent deployment and microservice communication via NATS. Received NIH DEBUT Prize Honorable Mention and was a South by Southwest Student Innovation Prize finalist.",
                "metadata": {"category": "experience", "type": "previous_role", "company": "PixCell",
                             "role": "Full-stack Developer",
                             "technologies": "React.js, AWS SageMaker, S3, Docker, NATS"},
                "keywords": ["pixcell", "react", "reactjs", "aws", "sagemaker", "docker", "nats", "nih", "sxsw"]
            },

            # ZebraMD Project
            {
                "content": "ZebraMD Project: Built a search portal to improve rare disease diagnosis accessibility, integrating with major health portals and an ML-based diagnosis algorithm, supporting user-uploaded data from a patient group of 200+. Technologies: TypeScript, Node.js, AWS.",
                "metadata": {"category": "projects", "type": "healthcare", "project": "ZebraMD",
                             "technologies": "TypeScript, Node.js, AWS"},
                "keywords": ["zebramd", "healthcare", "rare disease", "typescript", "nodejs", "aws", "ml"]
            },
            {
                "content": "ZebraMD: Built an NLP pipeline using OCR, text extraction, and Amazon Comprehend Medical to generate ICD codes from user files, improving diagnosis model accuracy by 10% and designing the architecture for HIPAA compliance.",
                "metadata": {"category": "projects", "type": "healthcare", "project": "ZebraMD",
                             "technologies": "NLP, OCR, Amazon Comprehend Medical, HIPAA"},
                "keywords": ["zebramd", "nlp", "ocr", "amazon comprehend", "icd", "hipaa", "medical"]
            },
            {
                "content": "ZebraMD: Implemented SMART on FHIR authentication for Epic and Cerner sandbox portals, enabling secure access to patient data across multiple EHR systems.",
                "metadata": {"category": "projects", "type": "healthcare", "project": "ZebraMD",
                             "technologies": "SMART on FHIR, Epic, Cerner, EHR"},
                "keywords": ["zebramd", "smart on fhir", "epic", "cerner", "ehr", "authentication"]
            },

            # Terminal Editor Project
            {
                "content": "Terminal-Based Text Editor: Built a terminal UI with file/directory navigation using C/C++ and ncurses; tested on 1000+ files. Enabled editing and saving of text files with support for real-time updates and autosave every 60 seconds.",
                "metadata": {"category": "projects", "type": "system_development", "project": "Terminal Text Editor",
                             "technologies": "C/C++, ncurses"},
                "keywords": ["terminal", "text editor", "c++", "ncurses", "file system", "ui"]
            },
            {
                "content": "Terminal Editor: Implemented file version control using binary trees, supporting up to 50+ version checkpoints per file and instant rollback to previous states.",
                "metadata": {"category": "projects", "type": "system_development", "project": "Terminal Text Editor",
                             "technologies": "C/C++, version control, binary trees"},
                "keywords": ["terminal", "version control", "binary trees", "c++", "rollback"]
            },

            # Dineable Project - Enhanced with more keywords
            {
                "content": "Dineable: Built a React Native app that allows users to share college dining hall menus with their friends. Users can view, review, and share the menu with their social network. This mobile application demonstrates Sophie's experience with React Native development and mobile app creation.",
                "metadata": {"category": "projects", "type": "mobile_app", "project": "Dineable",
                             "technologies": "React Native, Mobile Development"},
                "keywords": ["dineable", "react native", "mobile app", "mobile development", "app", "dining", "social"]
            },

            # Rust VTS Timestamp Project
            {
                "content": "Verifiable Timestamp Service (August 2024 - January 2025): Built a dockerized microservice in Rust that processes client's messages and returns digitally signed timestamp receipts.",
                "metadata": {"category": "projects", "type": "system_development",
                             "project": "Verifiable Timestamp Service", "technologies": "Rust, Docker, Microservices"},
                "keywords": ["vts", "rust", "docker", "microservice", "timestamp", "cryptography"]
            },
            {
                "content": "VTS Project: Managed key pair generation and storage using GitHub Personal Access Tokens within the CI/CD workflow. Designed and implemented endpoints for receiving, modifying, and posting messages.",
                "metadata": {"category": "projects", "type": "system_development",
                             "project": "Verifiable Timestamp Service",
                             "technologies": "Rust, GitHub, CI/CD, API Development"},
                "keywords": ["vts", "rust", "github", "cicd", "api", "cryptography", "endpoints"]
            },

            # Technical Skills - Enhanced
            {
                "content": "Computer Languages: JavaScript/TypeScript, Java, Python, C/C++, Rust, SQL, HTML/CSS. Sophie is proficient in multiple programming languages including modern web technologies and systems programming languages.",
                "metadata": {"category": "skills", "type": "programming_languages"},
                "keywords": ["javascript", "typescript", "java", "python", "c++", "rust", "sql", "html", "css",
                             "programming"]
            },
            {
                "content": "Frameworks & Libraries: LangGraph, React.js, React Native, Next.js, Node.js, Express.js, FastAPI, Sklearn. Sophie has extensive experience with modern web frameworks and AI/ML libraries.",
                "metadata": {"category": "skills", "type": "frameworks"},
                "keywords": ["langgraph", "react", "reactjs", "react native", "nextjs", "nodejs", "express", "fastapi",
                             "sklearn", "frameworks"]
            },
            {
                "content": "Cloud Platforms/Services: Azure, AWS, Google Cloud. Sophie has hands-on experience with major cloud platforms.",
                "metadata": {"category": "skills", "type": "cloud_platforms"},
                "keywords": ["azure", "aws", "google cloud", "gcp", "cloud", "platforms"]
            },
            {
                "content": "Developer Tools: Git, VS Code, PyCharm, IntelliJ, Eclipse, XCode, Docker, Node.js",
                "metadata": {"category": "skills", "type": "developer_tools"},
                "keywords": ["git", "vscode", "pycharm", "intellij", "eclipse", "xcode", "docker", "tools"]
            },
            {
                "content": "Databases: Firebase, MongoDB, PostgreSQL, MySQL, Redis",
                "metadata": {"category": "skills", "type": "databases"},
                "keywords": ["firebase", "mongodb", "postgresql", "mysql", "redis", "databases"]
            },
            {
                "content": "Tools: Docker, Prisma, Git, Bash",
                "metadata": {"category": "skills", "type": "tools"},
                "keywords": ["docker", "prisma", "git", "bash", "tools"]
            },

            # Languages
            {
                "content": "Languages: Native in Korean and English, Intermediate in Chinese",
                "metadata": {"category": "languages", "type": "spoken_languages"},
                "keywords": ["korean", "english", "chinese", "languages", "bilingual"]
            },

            # Background Summary
            {
                "content": "Sophie Park is a Computer Science major at Dartmouth College with a 3.98 GPA. She is interested in Full-stack development, Cloud technology, Systems design, and generative AI. She has experience in AI/ML, healthcare technology, and system development.",
                "metadata": {"category": "background", "type": "summary"},
                "keywords": ["sophie park", "computer science", "full-stack", "cloud", "systems", "ai", "ml",
                             "healthcare"]
            }
        ]

        # Store for keyword search
        self.portfolio_data = portfolio_data

        # Check if collection is empty before adding data
        if self.collection.count() == 0:
            print("Initializing portfolio data in ChromaDB...")
            for i, item in enumerate(portfolio_data):
                self.vectorstore.add_texts(
                    texts=[item["content"]],
                    metadatas=[item["metadata"]],
                    ids=[f"portfolio_{i}"]
                )
            print(f"Added {len(portfolio_data)} portfolio items to ChromaDB")
        else:
            print(f"ChromaDB already contains {self.collection.count()} items")

    def _keyword_search(self, query: str, k: int = 10):
        """Perform keyword-based search on portfolio data"""
        query_lower = query.lower()
        query_words = re.findall(r'\w+', query_lower)

        scored_items = []
        for item in self.portfolio_data:
            score = 0
            content_lower = item["content"].lower()
            keywords_lower = [kw.lower() for kw in item["keywords"]]

            # Exact phrase match (highest score)
            if query_lower in content_lower:
                score += 10

            # Keyword matches
            for word in query_words:
                if word in keywords_lower:
                    score += 5
                elif word in content_lower:
                    score += 2

            # Technology/framework specific bonuses
            if any(word in ["react native", "reactnative"] for word in [query_lower]):
                if "react native" in keywords_lower:
                    score += 15

            if score > 0:
                scored_items.append((item, score))

        # Sort by score and return top k
        scored_items.sort(key=lambda x: x[1], reverse=True)
        return [item[0] for item in scored_items[:k]]

    def search(self, query: str, k: int = 3, use_hybrid: bool = True):
        """Enhanced search combining vector similarity and keyword search"""
        try:
            if use_hybrid:
                # Get keyword search results
                keyword_results = self._keyword_search(query, k=k * 2)

                # Get vector search results
                vector_results = self.vectorstore.similarity_search(query, k=k * 2)

                # Combine and deduplicate results
                combined_results = []
                seen_content = set()

                # Prioritize keyword results
                for item in keyword_results:
                    if item["content"] not in seen_content:
                        combined_results.append(type('Document', (), {
                            'page_content': item["content"],
                            'metadata': item["metadata"]
                        })())
                        seen_content.add(item["content"])

                # Add vector results if not already included
                for doc in vector_results:
                    if doc.page_content not in seen_content:
                        combined_results.append(doc)
                        seen_content.add(doc.page_content)

                return combined_results[:k]
            else:
                # Fall back to vector search only
                return self.vectorstore.similarity_search(query, k=k)

        except Exception as e:
            print(f"Error in hybrid search: {e}")
            # Fallback to keyword search
            try:
                keyword_results = self._keyword_search(query, k=k)
                return [type('Document', (), {
                    'page_content': item["content"],
                    'metadata': item["metadata"]
                })() for item in keyword_results]
            except Exception as e2:
                print(f"Fallback search also failed: {e2}")
                return []

    def add_document(self, content: str, metadata: dict = None, keywords: list = None):
        """Add a new document to the vector store"""
        try:
            if metadata is None:
                metadata = {"category": "custom", "type": "user_added"}
            if keywords is None:
                keywords = []

            self.vectorstore.add_texts(
                texts=[content],
                metadatas=[metadata]
            )

            # Also add to portfolio data for keyword search
            self.portfolio_data.append({
                "content": content,
                "metadata": metadata,
                "keywords": keywords
            })

            print(f"Added document to vector store: {content[:50]}...")
        except Exception as e:
            print(f"Error adding document: {e}")

    def reset_collection(self):
        """Reset the collection and reinitialize with portfolio data"""
        try:
            results = self.collection.get()
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                print("Collection cleared successfully")
            self._initialize_portfolio_data()
            print("Collection reinitialized with fresh portfolio data")
        except Exception as e:
            print(f"Error resetting collection: {e}")


# Global instance - lazy initialization
_vectorstore_instance = None

def get_vectorstore():
    """Get or create the vectorstore instance"""
    global _vectorstore_instance
    if _vectorstore_instance is None:
        max_retries = 5
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                _vectorstore_instance = PortfolioVectorStore()
                print("Vectorstore initialized successfully!")
                break
            except Exception as e:
                retry_count += 1
                print(f"Failed to initialize vectorstore (attempt {retry_count}/{max_retries}): {e}")
                if retry_count < max_retries:
                    import time
                    time.sleep(2)
                else:
                    print("Failed to initialize vectorstore after maximum retries")
                    raise e
    
    return _vectorstore_instance

# For backward compatibility
vectorstore = None  # Will be initialized when needed
