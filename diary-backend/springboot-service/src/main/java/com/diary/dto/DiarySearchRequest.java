package com.diary.dto;

import lombok.Data;

@Data
public class DiarySearchRequest {
    private String keyword;
    private String mood;
    private String weather;
    private String startDate;
    private String endDate;
    private Integer page = 1;
    private Integer size = 10;
}
