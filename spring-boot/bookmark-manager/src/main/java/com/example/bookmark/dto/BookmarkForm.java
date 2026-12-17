package com.example.bookmark.dto;

public class BookmarkForm {

	private Long id;
	private String savedDate;
	private String pageUrl;
	private String pageTitle;
	private String description;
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
	
	public BookmarkForm() {
		super();
		// TODO Auto-generated constructor stub
	}
	
	public BookmarkForm(Long id, String savedDate, String pageUrl, String pageTitle, String description,
			String remark) {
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
		return "BookmarkForm [id=" + id + ", savedDate=" + savedDate + ", pageUrl=" + pageUrl + ", pageTitle="
				+ pageTitle + ", description=" + description + ", remark=" + remark + "]";
	}
	
}
