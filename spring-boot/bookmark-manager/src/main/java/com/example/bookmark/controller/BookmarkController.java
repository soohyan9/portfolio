package com.example.bookmark.controller;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
public class BookmarkController {

	@GetMapping("/bookmark")
	public String bookmarkMain() {
		return "/bookmark/main.html";
	}
	
}

