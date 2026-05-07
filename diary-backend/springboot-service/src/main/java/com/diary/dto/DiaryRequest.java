package com.diary.dto;

import lombok.Data;

import java.util.List;

@Data
public class DiaryRequest {
    private String content;
    private String weather;
    private String mood;
    private List<String> images;
    private String voiceUrl;
    private List<String> tags;
    private Boolean isPublic;
}
