package com.diary.controller;

import com.diary.dto.Result;
import com.diary.service.MoodService;
import com.diary.utils.JwtUtil;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@Slf4j
@RestController
@RequestMapping("/api/mood")
public class MoodController {

    @Autowired
    private MoodService moodService;

    @Autowired
    private JwtUtil jwtUtil;

    @GetMapping("/weekly")
    public Result<Map<String, Object>> getMoodWeekly(
            @RequestHeader("Authorization") String authHeader) {
        try {
            String token = authHeader.replace("Bearer ", "");
            String userId = jwtUtil.getUserIdFromToken(token);

            Map<String, Object> weeklyReport = moodService.generateWeeklyReport(userId);
            return Result.success(weeklyReport);
        } catch (Exception e) {
            log.error("获取情绪周报失败", e);
            return Result.error("获取情绪周报失败: " + e.getMessage());
        }
    }
}
