package com.example.bookmark.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table (name="Bookmark")
public class Bookmark {
	
	@Id
	@GeneratedValue(strategy=GenerationType.IDENTITY)	
	private Long id;
		
	@Column(name="SAVEDDATE")
	private String savedDate;
	
	@Column(name="PAGEURL")
	private String pageUrl;
	
	@Column(name="PAGETITLE")
	private String pageTitle;
	
	@Column(name="DESCRIPTION")
	private String description;
	
	@Column(name="REMARK")
	private String remark;

	public Long getId() {
		return id;
	}

	public void setId(Long id) {
		this.id = id;
	}

	public String getSavedDate() {
		return savedDate;
	}

	public void setSavedDate(String savedDate) {
		this.savedDate = savedDate;
	}

	public String getPageUrl() {
		return pageUrl;
	}

	public void setPageUrl(String pageUrl) {
		this.pageUrl = pageUrl;
	}

	public String getPageTitle() {
		return pageTitle;
	}

	public void setPageTitle(String pageTitle) {
		this.pageTitle = pageTitle;
	}

	public String getDescription() {
		return description;
	}

	public void setDescription(String description) {
		this.description = description;
	}

	public String getRemark() {
		return remark;
	}

	public void setRemark(String remark) {
		this.remark = remark;
	}

	public Bookmark() {
		super();
		// TODO Auto-generated constructor stub
	}

	public Bookmark(Long id, String savedDate, String pageUrl, String pageTitle, String description, String remark) {
		super();
		this.id = id;
		this.savedDate = savedDate;
		this.pageUrl = pageUrl;
		this.pageTitle = pageTitle;
		this.description = description;
		this.remark = remark;
	}

	@Override
	public String toString() {
		return "Bookmark [id=" + id + ", savedDate=" + savedDate + ", pageUrl=" + pageUrl + ", pageTitle=" + pageTitle
				+ ", description=" + description + ", remark=" + remark + "]";
	}
	
}
