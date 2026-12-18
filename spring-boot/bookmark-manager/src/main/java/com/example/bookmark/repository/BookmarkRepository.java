package com.example.bookmark.repository;

import org.springframework.data.repository.CrudRepository;

import com.example.bookmark.entity.Bookmark;

public interface BookmarkRepository
	extends CrudRepository<Bookmark, Long> {
	

}
