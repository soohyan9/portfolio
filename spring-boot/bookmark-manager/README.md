![[file:C:/Users/budin/OneDrive/바탕 화면/2607~/github_pf/spring-boot/bookmark-manager/docs/bookmark_modal_ui.png]]# Bookmark Manager (Spring Boot REST API)
## 1. Project Overview
웹페이지 URL과 메모를 저장·관리하는 **북마크 관리 REST API 및 웹 서비스**입니다.  
Spring Boot와 JPA를 기반으로 CRUD 기능을 구현했으며, **Jsoup 웹 크롤링**을 연동해 URL 입력 시 페이지 제목을 자동으로 수집·저장하도록 구성했습니다.
또한 jQuery AJAX를 활용해 페이지 새로고침 없이 북마크를 등록·수정·삭제할 수 있도록 구현했습니다.

## 2. Tech Stack

| 구분                | 기술                                        |
| :---------------- | :---------------------------------------- |
| **Backend**       | Java, Spring Boot, Spring Data JPA        |
| **Database**      | H2                                        |
| **Crawling**      | Jsoup                                     |
| **Frontend**      | HTML, Bootstrap, jQuery (AJAX)            |
| **Build & Tools** | Maven (`pom.xml`), IntelliJ IDEA, Postman |

## 3. Application Architecture
### Architecture Diagram

```mermaid
flowchart LR
    A[Client] --> B[Controller / RestController]
    B <--> C[DTO]
    B --> E[Repository]
    E <--> F[Entity]
    F <--> G[(Database)]
```
### 주요 구성 요소
| 구성 요소            | 역할                             |
| ---------------- | ------------------------------ |
| `Controller`     | 일반 웹 요청 처리 및 View 반환           |
| `RestController` | REST API 요청 처리 및 JSON 응답       |
| `DTO`            | 요청 및 응답 데이터 전달                 |
| `Entity`         | 데이터베이스 테이블과 매핑되는 객체            |
| `Repository`     | Spring Data JPA 기반 데이터 조회 및 저장 |

## 4. Key Features
1. **북마크 CRUD**
    - `@RestController`를 활용한 JSON 기반 REST API 구현
    - Spring Data JPA를 통한 북마크 데이터 저장 및 조회
    - DTO와 Entity를 활용한 요청 데이터 전달 및 데이터베이스 매핑
2. **웹페이지 제목 자동 수집**
    - Jsoup을 활용한 URL 접속 및 HTML 문서 수집
    - 페이지의 `<title>` 태그에서 제목 자동 추출
    - 외부 페이지 요청 과정의 예외 처리 및 수집 데이터 저장
3. **비동기 웹 UI**
    - Bootstrap 모달을 활용한 북마크 등록 및 수정 UI
    - jQuery AJAX를 통한 비동기 요청 처리
    - 페이지 새로고침 없이 북마크 등록·수정·삭제 지원

## 5. Repository Structure
```
bookmark-manager/
├── README.md
├── src/
│   ├── main/
│   │   ├── java/
│   │   │   └── com/example/bookmark/
│   │   │       ├── controller/
│   │   │       ├── restcontroller/
│   │   │       ├── dto/
│   │   │       ├── entity/
│   │   │       ├── repository/
│   │   │       └── BookmarkApplication.java
│   │   └── resources/
│   │       ├── static/
│   │       ├── templates/
│   │       └── application.yml
│   └── test/
├── docs/
│   ├── bookmark_modal_ui.png
│   └── postman_api_test.png
└── pom.xml
```

## 6. Screenshots
### Postman API Test
![Postman API Test|491](docs/postman_api_test.png)
### Bookmark Modal UI
![Bookmark Modal UI|302](docs/bookmark_modal_ui.png)