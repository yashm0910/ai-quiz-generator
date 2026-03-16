# AI Quiz Generator

## Overview
Backend system that ingests educational PDFs and generates quizzes using LLMs.

## Features
- PDF ingestion
- Hybrid retrieval (BM25 + vector search)
- LLM quiz generation
- PostgreSQL storage
- FastAPI endpoints

## Tech Stack
FastAPI
Langchain
LangGraph
Groq LLM
FAISS
PostgreSQL

## API Endpoints

POST /ingest  
Upload PDF

POST /generate-quiz  
Generate quiz from topic

GET /quiz  
Retrieve quiz questions

POST /submit-answer  
Submit answer and check correctness

## Run

pip install -r requirements.txt

uvicorn main:app --reload