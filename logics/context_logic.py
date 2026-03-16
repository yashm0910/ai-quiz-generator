def build_pdf_retriever(pdf_path, chunk_size=300, chunk_overlap=90):

    import fitz
    import re
    import faiss

    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS
    from langchain_community.docstore.in_memory import InMemoryDocstore
    from langchain_community.retrievers import BM25Retriever
    from langchain_classic.retrievers import EnsembleRetriever

    # ---------- LOAD ----------
    doc = fitz.open(pdf_path)

    text = ""
    for page in doc:
        blocks = page.get_text("blocks")
        for b in blocks:
            text += b[4] + "\n"

    # ---------- CLEAN ----------
    text = re.sub(r"-\n", "", text)
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = text.strip()

    # ---------- CHUNK ----------
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " "]
    )

    documents = splitter.create_documents([text])

    # ---------- VECTOR ----------
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    dim = len(embeddings.embed_query("test"))
    index = faiss.IndexHNSWFlat(dim, 32)

    vectorstore = FAISS(
        embedding_function=embeddings,
        index=index,
        docstore=InMemoryDocstore({}),
        index_to_docstore_id={}
    )

    vectorstore.add_documents(documents)

    # ---------- BM25 ----------
    bm25 = BM25Retriever.from_documents(documents)
    bm25.k = 10

    vector_retriever = vectorstore.as_retriever(search_kwargs={"k": 10})

    hybrid = EnsembleRetriever(
        retrievers=[bm25, vector_retriever],
        weights=[0.1, 0.9]
    )

    return hybrid

def retrieve_chunks(topic, retriever, k=6):

    docs = retriever.invoke(topic)

    chunks = [doc.page_content for doc in docs[:k]]

    return chunks

def build_context(chunks):

    context = ""

    for i, chunk in enumerate(chunks):
        context += f"[Chunk {i+1}]\n{chunk}\n\n"

    return context

def get_context(pdf_path, topic):

    retriever = build_pdf_retriever(pdf_path)

    docs = retrieve_chunks(topic, retriever=retriever)

    context = build_context(docs)

    return context