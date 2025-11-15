from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import FAISS
from typing import Optional
from ..config import settings

llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=settings.gemini_api_key,
    temperature=0.7
)

class ChatService:
    def __init__(self):
        # Indented 4 spaces under __init__
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.gemini_api_key
        )
        self.qa_chain = self._setup_rag_chain()

    def _setup_rag_chain(self):
        # Prompt for character consistency (PDF Section 5.5)
        prompt_template = """
        You are {character_name}, from the story. Stay in character: {traits}. Use speaking style: moderate, playful.
        Relevant context: {context}
        User: {question}
        Respond naturally in your voice.
        """
        PROMPT = PromptTemplate(
            template=prompt_template, input_variables=["context", "question", "character_name", "traits"]
        )


        # Load vector store (embeddings from text chunks)
        # Assume FAISS index from embeddings (create if needed)
        vectorstore = FAISS.load_local("./data/vectors", self.embeddings, allow_dangerous_deserialization=True)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

        return RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": PROMPT}
        )
    

    def generate_response(self, character_id: str, message: str, session_id: Optional[str] = None, context_window: int = 10, temperature: float = 0.7) -> dict:
        """
        Generate chat response (PDF Listing 19, page 24)
        """
        # Load character profile (from extraction)
        character_profile = self._load_character_profile(character_id)

        # Retrieve context
        docs = self.qa_chain.retriever.get_relevant_documents(message)[:context_window]
        context = "\n".join([doc.page_content for doc in docs])

        # Generate with chain
        llm.temperature = temperature
        result = self.qa_chain({
            "query": message,
            "character_name": character_profile["name"],
            "traits": ", ".join(character_profile["traits"])
        })

        # Save to session (placeholder)
        if session_id:
            self._save_to_session(session_id, {"user": message, "ai": result["result"]})

        return {
            "reply": result["result"],
            "retrieved_chunks": [doc.page_content]
        }