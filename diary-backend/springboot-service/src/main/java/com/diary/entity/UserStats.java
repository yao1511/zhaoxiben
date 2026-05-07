package com.diary.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("user_stats")
public class UserStats {
    
    @TableId(type = IdType.INPUT)
    private String userId;
    
    private Integer streakDays;
    
    private Integer totalDiaries;
    
    private Integer totalWords;
    
    private String lastDiaryDate;
    
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;
    
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updateTime;
}
