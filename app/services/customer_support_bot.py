# from app.config import GEMINI_API_KEY
# from app.services.response_correction import extract_json_from_llm
# import requests
# import json

# class BusinessChatbot:
#     def __init__(self, model: str = "gemini-2.5-flash", temperature: float = 0.7):
#         self.api_key = GEMINI_API_KEY
#         self.temperature = temperature
#         self.model = model

#     def get_answer(self, question: str, chat_history: str = "", user_id: str = "") -> dict:
#         # Build one string prompt
#         system_prompt = (
#             "You are a helpful business assistant. "
#             "Use the provided context and chat history if relevant. "
#             "If no relevant info found, you may use your general knowledge. "
#             "Respond concisely."
#         )

#         prompt_text = system_prompt
#         if chat_history:
#             prompt_text += f"\nPrevious conversation:\n{chat_history}"
#         prompt_text += f"\nUser question: {question}"

#         url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
#         headers = {"Content-Type": "application/json"}
#         params = {"key": self.api_key}

#         # ✅ THIS is the exact shape Gemini expects:
#         payload = {
#             "contents": [
#                 {
#                     "parts": [
#                         {"text": prompt_text}
#                     ]
#                 }
#             ],
#             "generationConfig": {
#                 "temperature": self.temperature
#             }
#         }

#         try:
#             resp = requests.post(url, headers=headers, params=params, json=payload)
#             resp.raise_for_status()
#             data = resp.json()

#             # Gemini returns text here:
#             content = data["candidates"][0]["content"]["parts"][0]["text"]
#             result = extract_json_from_llm(content)

#             # Update chat history in backend
#             history_url = "https://zyaamali1-backend.onrender.com/api/v1/chatbot-history/create"
#             data = {
#                 "userId": user_id,
#                 "userQuestion": question,
#                 "aiAnswer": result
#             }
#             print("data-------------", data)
#             try:
#                 res = requests.post(history_url, json=data)
#                 print("added history successfully")
#                 res.raise_for_status()  # raise HTTPError for bad status
#             except requests.RequestException as e:
#                 print(f"Error saving chat history: {e}")
                
#             return {"status": "success", "content": result}

#         except Exception as e:
#             return {"status": "error", "content": None, "error": str(e)}






# # import os
# # from langchain.document_loaders import TextLoader
# # from langchain.text_splitter import RecursiveCharacterTextSplitter
# # from langchain_openai import ChatOpenAI, OpenAIEmbeddings
# # from langchain_pinecone import PineconeVectorStore
# # from langchain_core.prompts import PromptTemplate
# # from pinecone import Pinecone, ServerlessSpec
# # from app.config import PINECONE_API_KEY, OPENAI_API_KEY, CONTEXT_DATA
# # import hashlib
# # import json
# # import requests

# # def generate_stable_id(text: str) -> str:
# #     return hashlib.md5(text.encode('utf-8')).hexdigest()

# # class BusinessChatbot:
# #     def __init__(
# #         self,
# #         pinecone_api_key: str,
# #         openai_api_key: str,
# #         index_name: str = "business-chatbot-index",
# #         embedding_model: str = "text-embedding-3-small",
# #         llm_model: str = "gpt-4",
# #         pinecone_region: str = "us-east-1",
# #         pinecone_cloud: str = "aws",
# #         retriever_k: int = 3,
# #         temperature: float = 0,
# #     ):
# #         # Set environment variable for OpenAI
# #         os.environ["OPENAI_API_KEY"] = openai_api_key

# #         # Initialize Pinecone client
# #         self.pc = Pinecone(api_key=pinecone_api_key)
# #         self.index_name = index_name

# #         # Create index if not exists
# #         if index_name not in [i.name for i in self.pc.list_indexes()]:
# #             self.pc.create_index(
# #                 name=index_name,
# #                 dimension=1536,
# #                 metric="cosine",
# #                 spec=ServerlessSpec(cloud=pinecone_cloud, region=pinecone_region),
# #             )

# #         # Initialize embeddings and vectorstore
# #         self.embeddings = OpenAIEmbeddings(model=embedding_model)
# #         self.vectorstore = PineconeVectorStore(
# #             index_name=index_name,
# #             embedding=self.embeddings,
# #             pinecone_api_key=pinecone_api_key,
# #         )
# #         self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": retriever_k})

# #         # Initialize LLM
# #         self.llm = ChatOpenAI(model=llm_model, temperature=temperature)

# #         # Prompt template
# #         template = template = """
# # You are a helpful business assistant. Use the context below to answer the question.
# # If unsure, just say you don't know.
# # - Behave like multilingual

# # Here is the relevant context:
# # {context}

# # Previous conversation (for reference only):
# # {chat_history}

# # The user asks: "{question}"

# # **Task:**
# # 1. Analyze the context and provide a helpful answer to the user's question.
# # 2. Return response as a **valid JSON object** with exactly two keys.

# # **Rules:**
# # - Only answer based on the provided context.
# # - If no relevant information is found, say you don't know.
# # - Respond **ONLY with JSON**, no additional text.
# # - Do not repeat the chat history in your response.
# # - Do not include explanations, introductions, or conclusions.
# # - Do not use markdown formatting or code blocks.
# # - The response must be pure JSON that can be parsed directly.
# # - Behave like multilingual.

# # **Required JSON format:**
# # ```json
# # {{
# #     "question": "{question}",
# #     "answer": "Your answer here based on the context"
# # }}
# # ```

# # CRITICAL INSTRUCTIONS:
# # - Return ONLY the raw JSON object above, nothing else.
# # - The JSON must be valid and parseable.
# # - Use this exact format with "question" and "answer" keys only.
# # """



# #         self.prompt = PromptTemplate.from_template(template)

# #     def format_docs(self, docs):
# #         # For debugging: uncomment next line if needed
# #         # print(docs)
# #         return "\n\n".join(doc.page_content for doc in docs)

# #     def format_chat(self):
# #         if not self.chat_history:
# #             return ""
# #         return "\n".join(f"Human: {q}\nAssistant: {a}" for q, a in self.chat_history)

# #     def get_answer(self, question: str, history, userId) -> str:
# #         try:
# #             # Retrieve relevant docs from Pinecone retriever
# #             retrive_ans = self.retriever.invoke(question)
# #             answer = self.format_docs(retrive_ans)
# #             # print("relevant answer-------- ", answer)
# #         except Exception as e:
# #             print(f"Error during retrieval: {e}")
# #             answer = ""  # fallback empty context if retrieval fails

# #         # Format full prompt
# #         full_prompt = self.prompt.format(
# #             context=answer,
# #             chat_history=history,
# #             question=question,
# #         )

# #         try:
# #             # Get answer from LLM
# #             response = self.llm.invoke(full_prompt)
# #             answer_json = json.loads(response.content)
# #             print("answer-------------------------------\n", answer_json)
            
# #         except Exception as e:
# #             print(f"Error during LLM call: {e}")
# #             return "Sorry, I couldn't process your request at the moment."

# #         # Update chat history in backend
# #         history_url = "https://zyaamali1-backend.onrender.com/api/v1/chatbot-history/create"
# #         data = {
# #             "userId": userId,
# #             "userQuestion": question,
# #             "aiAnswer": answer_json['answer']
# #         }
# #         print("data-------------", data)
# #         try:
# #             res = requests.post(history_url, json=data)
# #             print("added history successfully")
# #             res.raise_for_status()  # raise HTTPError for bad status
# #         except requests.RequestException as e:
# #             print(f"Error saving chat history: {e}")

# #         return answer_json

# #     def chat_loop(self):
# #         print("Chatbot is ready! Press Ctrl+C to stop.")
# #         try:
# #             while True:
# #                 question = input("\nYou: ").strip()
# #                 if not question:
# #                     print("Please ask something.")
# #                     continue

# #                 answer = self.get_answer(question)
# #                 print(f"Bot: {answer}")

# #         except KeyboardInterrupt:
# #             print("\nExiting chatbot. Bye!")
# #         except Exception as e:
# #             print(f"Error: {e}")

# #     def insert_docs_to_pinecone(self, filepath):
# #         loader = TextLoader(filepath)
# #         documents = loader.load()
        
# #         text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
# #         docs_chunks = text_splitter.split_documents(documents)
        
# #         # vectorstore = PineconeVectorStore.from_documents(docs_chunks, self.embeddings, index_name=self.index_name)
        
# #         print(f"Inserted {len(docs_chunks)} chunks into Pinecone index '{self.index_name}'.")

# # # Usage example
# # if __name__ == "__main__":
# #     bot = BusinessChatbot(
# #         pinecone_api_key=PINECONE_API_KEY,
# #         openai_api_key=OPENAI_API_KEY,
# #     )
# #     # insert context info into pinecone
# #     faq_data = os.path.join(CONTEXT_DATA, "faq.txt")
# #     # bot.insert_docs_to_pinecone(faq_data)
# #     bot.chat_loop()



from app.config import GEMINI_API_KEY
from app.services.response_correction import extract_json_from_llm
import requests

class BusinessChatbot:
    def __init__(self, model: str = "gemini-2.5-flash", temperature: float = 0.7):
        self.api_key = GEMINI_API_KEY
        self.temperature = temperature
        self.model = model

    def get_chat_history(self, session_id: str):
        """Fetch all chatbot history for a session"""
        url = f"https://zyaamali1-backend.onrender.com/api/v1/chatbot/get-single?sessionId={session_id}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            resp = requests.get(url, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            # Combine history into a string
            history_str = ""
            for item in data.get("data", []):
                history_str += f"User: {item.get('userQuestion')}\nAI: {item.get('aiAnswer')}\n"
            return history_str
        except requests.RequestException as e:
            print(f"Error fetching history: {e}")
            return ""

    def get_answer(self, question: str, session_id: str) -> dict:
        # Fetch session-specific chat history
        chat_history = self.get_chat_history(session_id)

        system_prompt = (
            "You are a helpful business assistant. "
            "Use the provided context and chat history if relevant. "
            "If no relevant info found, you may use your general knowledge. "
            "Respond concisely."
        )

        prompt_text = system_prompt
        if chat_history:
            prompt_text += f"\nPrevious conversation:\n{chat_history}"
        prompt_text += f"\nUser question: {question}"

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        headers = {"Content-Type": "application/json"}
        params = {"key": self.api_key}

        payload = {
            "contents": [{"parts": [{"text": prompt_text}]}],
            "generationConfig": {"temperature": self.temperature}
        }

        try:
            resp = requests.post(url, headers=headers, params=params, json=payload)
            resp.raise_for_status()
            data = resp.json()

            # Extract AI answer
            content = data["candidates"][0]["content"]["parts"][0]["text"]
            result = extract_json_from_llm(content)

            # Save answer to backend per session
            history_url = "https://zyaamali1-backend.onrender.com/api/v1/chatbot/create"
            payload = {
                "sessionId": session_id,
                "userQuestion": question,
                "aiAnswer": result
            }
            try:
                res = requests.post(history_url, headers=headers, json=payload)
                res.raise_for_status()
                print("Session history updated successfully")
            except requests.RequestException as e:
                print(f"Error saving session history: {e}")

            return {"status": "success", "content": result}

        except Exception as e:
            return {"status": "error", "content": None, "error": str(e)}
