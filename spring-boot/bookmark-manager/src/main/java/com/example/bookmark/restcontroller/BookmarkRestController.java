	package com.example.bookmark.restcontroller;

import org.jsoup.Jsoup;
import org.jsoup.nodes.Document;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.example.bookmark.dto.BookmarkForm;
import com.example.bookmark.entity.Bookmark;
import com.example.bookmark.repository.BookmarkRepository;

@RestController
public class BookmarkRestController {
	
	@Autowired
	BookmarkRepository bookmarkRepository;
	
	// 전체 조회
	@GetMapping("/api/bookmark")
	public Iterable<Bookmark> getBookmarkAll() {
		return bookmarkRepository.findAll();
	}	
	
	// 등록
	@PostMapping("/api/bookmark")
	public Bookmark bookmarkCreate(
		// DTO
		@RequestBody BookmarkForm bookmarkForm) {
		
		// Entity table
		Bookmark bookmark = new Bookmark();
		bookmark.setSavedDate(bookmarkForm.getSavedDate());
		bookmark.setPageUrl(bookmarkForm.getPageUrl());
		bookmark.setPageTitle(bookmarkForm.getPageTitle());
		bookmark.setDescription(bookmarkForm.getDescription());
		bookmark.setRemark(bookmarkForm.getRemark());
		
		bookmarkRepository.save(bookmark);
		
		return bookmark;
	}
	
	
	// 수정
	@PutMapping("/api/bookmark")
	public Bookmark bookmarkput(
		// DTO
		@RequestBody BookmarkForm bookmarkForm) {
		
		// Entity table
		Bookmark bookmark = new Bookmark();
		bookmark.setId(bookmarkForm.getId());
		bookmark.setSavedDate(bookmarkForm.getSavedDate());
		bookmark.setPageUrl(bookmarkForm.getPageUrl());
		bookmark.setPageTitle(bookmarkForm.getPageTitle());
		bookmark.setDescription(bookmarkForm.getDescription());
		bookmark.setRemark(bookmarkForm.getRemark());
		
		bookmarkRepository.save(bookmark);
		
		return bookmark;
	}
	
	
	// 삭제
	@DeleteMapping("/api/bookmark")
	public Bookmark bookmarkDelete(
		@RequestBody BookmarkForm bookmarkForm) {
		
		Bookmark bookmark = new Bookmark();
		bookmark.setId(bookmarkForm.getId());
		
		bookmarkRepository.deleteById(bookmarkForm.getId());
		
		return bookmark;
	}	
	
	//url에 접속해 title가져오기
	@GetMapping("/api/fetch-title")
    public String fetchTitle(@RequestParam String url) {
        try {
            Document doc = Jsoup.connect(url).get();
            return doc.title();
        } catch (Exception e) {
            e.printStackTrace();
            return "제목을 가져올 수 없음";
        }
    }

}
