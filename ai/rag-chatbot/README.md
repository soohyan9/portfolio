# University Admissions RAG Chatbot
## Project Overview
특정 대학교의 수시·정시 모집요강을 지식베이스로 활용하여, 사용자 질문과 관련된 정보를 검색하고 답변하는 RAG 기반 입시 안내 챗봇 팀 프로젝트
- **Tech Stack:** n8n, Ollama (Qwen2.5), Supabase, Python

## Project Workflow
1. **Document Preprocessing & Chunking** – 모집요강 문서 전처리 및 청크 분할
2. **Embedding & Vector DB** – 문서 임베딩 생성 및 Supabase 저장
3. **n8n Workflow Design** – Chat Trigger, AI Agent 등 노드 구성 및 전체 워크플로우 연결
4. **Prompt Optimization & Response Testing** – 프롬프트 최적화 및 RAG 챗봇과 일반 LLM의 응답 테스트

## System Architecture
n8n을 활용하여 사용자 질문 입력부터 문서 검색 및 답변 생성까지 이어지는 챗봇 워크플로우를 구성했습니다.

**Workflow**
`Chat Trigger → AI Agent → search_docs → Retrieved Documents → LLM Response`

| Node                  | 역할                      |
| --------------------- | ----------------------- |
| Chat Trigger          | 사용자 질문 입력 및 채팅 인터페이스 제공 |
| AI Agent              | 검색 도구 호출 및 답변 생성 제어     |
| Ollama Chat Model     | Qwen2.5 기반 답변 생성        |
| Simple Memory         | 대화 기록 유지                |
| Supabase Vector Store | 관련 문서 검색                |
| Embeddings Ollama     | 사용자 질문 임베딩 생성           |

## My Contribution
**n8n Workflow Design**
- n8n 기반 입시 안내 챗봇 전체 워크플로우 설계 및 구성
- Chat Trigger 설정 및 사용자 채팅 인터페이스 구성
- AI Agent 및 검색 도구 연동
- Ollama Chat Model, Simple Memory, Supabase Vector Store 등 주요 노드 연결
- 워크플로우 실행 및 노드별 동작 확인

## Repository Structure

```
rag-chatbot/
├── README.md
├── workflow/
│   └── 03_rag_workflow_draft.json
└── docs/
    └── workflow-design-report.pdf

```

## Notes
- 본 프로젝트는 공개 모집요강을 활용한 학습용 프로토타입이며, 대학의 공식 서비스가 아닙니다.
- 공개된 Workflow JSON은 프롬프트 최적화 이전의 개발 단계에서 작성한 워크플로우 구성 파일로, 팀 최종 산출물과 다를 수 있습니다.
- 실행을 위해서는 Ollama 및 Supabase 연결 정보를 별도로 설정해야 합니다