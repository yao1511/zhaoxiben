package com.diary.dto;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
public class DiaryResponse {
    private Long id;
    private String content;
    private String weather;
    private String mood;
    private List<String> images;
    private String voiceUrl;
    private List<String> tags;
    private Integer wordCount;
    private Boolean isPublic;
    private String shareCode;
    private LocalDateTime createTime;
    private LocalDateTime updateTime;
}
