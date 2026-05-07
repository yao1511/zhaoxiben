package com.diary.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
@TableName("diaries")
public class Diary {
    
    @TableId(type = IdType.ASSIGN_ID)
    private Long id;
    
    private String userId;
    
    private String content;
    
    private String weather;
    
    private String mood;
    
    @TableField(typeHandler = com.diary.config.JsonTypeHandler.class)
    private List<String> images;

    private String voiceUrl;

    @TableField(typeHandler = com.diary.config.JsonTypeHandler.class)
    private List<String> tags;
    
    private Integer wordCount;
    
    private Boolean isPublic;
    
    private String shareCode;
    
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;
    
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updateTime;
    
    private LocalDateTime deleteTime;
    
    @TableLogic
    private Integer deleted;
}
