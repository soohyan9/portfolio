# Bookmark Manager (Spring Boot REST API)
## 1. Project Overview
웹페이지 URL과 메모를 저장·관리하는 **북마크 관리 REST API 및 웹 서비스**입니다.  
Spring Boot와 JPA를 기반으로 CRUD 기능을 구현했으며, **Jsoup 웹 크롤링**을 연동해 URL 입력 시 페이지 제목을 자동으로 수집·저장하도록 구성했습니다.

---
## Tech Stack

| 구분                | 기술                                        |
| :---------------- | :---------------------------------------- |
| **Backend**       | Java, Spring Boot, Spring Data JPA        |
| **Database**      | H2 (또는 MySQL)                             |
| **Crawling**      | Jsoup                                     |
| **Frontend**      | HTML, Bootstrap, jQuery (AJAX)            |
| **Build & Tools** | Maven (`pom.xml`), IntelliJ IDEA, Postman |

---
## Key Features
1. **북마크 CRUD REST API**
   - `@RestController`, `@RequestBody`를 활용한 JSON 기반 요청/응답 처리
   - Spring Data JPA(`Repository`)를 통한 DB 연동 및 데이터 관리
   - DTO–Entity 매핑을 통한 계층 간 데이터 전달 구조 구현
2. **웹페이지 제목 자동 수집 (Jsoup)**
   - `Jsoup.connect(url).get()`을 이용해 입력된 URL의 `<title>` 태그 자동 추출
   - 외부 데이터 수집 → 예외 처리 → DB 적재 흐름 구현
3. **비동기 웹 UI 연동**
   - Bootstrap 모달 창과 jQuery AJAX 요청으로 페이지 새로고침 없이 등록·수정·삭제 지원
---
## API Endpoint

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/bookmark` | 북마크 등록 (URL, 설명, 메모 등 JSON 전달) |
### Request / Response 예시 (`POST /api/bookmark`)
```json
{
  "savedDate": "2025-06-29",
  "pageUrl": "[https://example.com](https://example.com)",
  "pageTitle": "Example Title",
  "description": "Sample bookmark",
  "remark": "Optional memo"
}
````