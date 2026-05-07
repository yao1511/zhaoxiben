package com.diary.dto;

import lombok.Data;

import java.util.List;

@Data
public class DiaryListResponse {
    private List<DiaryResponse> list;
    private Long total;
    private Integer page;
    private Integer size;
}
