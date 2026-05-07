package com.diary.controller;

import com.diary.dto.*;
import com.diary.service.DiaryService;
import jakarta.servlet.http.HttpServletRequest;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Slf4j
@RestController
@RequestMapping("/api/diary")
public class DiaryController {

    @Autowired
    private DiaryService diaryService;

    private String getUserId(HttpServletRequest request) {
        return (String) request.getAttribute("userId");
    }

    /**
     * 创建日记
     */
    @PostMapping
    public Result<DiaryResponse> createDiary(@RequestBody DiaryRequest request, HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        try {
            DiaryResponse diary = diaryService.createDiary(userId, request);
            return Result.success(diary);
        } catch (Exception e) {
            log.error("创建日记失败", e);
            return Result.error("保存失败: " + e.getMessage());
        }
    }

    /**
     * 获取日记列表（分页）
     */
    @GetMapping
    public Result<DiaryListResponse> getDiaryList(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        try {
            DiaryListResponse response = diaryService.getDiaryList(userId, page, size);
            return Result.success(response);
        } catch (Exception e) {
            log.error("获取日记列表失败", e);
            return Result.error("获取失败: " + e.getMessage());
        }
    }

    /**
     * 获取日记详情
     */
    @GetMapping("/{id}")
    public Result<DiaryResponse> getDiaryById(@PathVariable String id, HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        log.info("获取日记详情请求 - id: {}, userId: {}", id, userId);
        try {
            Long diaryId = Long.parseLong(id);
            DiaryResponse diary = diaryService.getDiaryById(userId, diaryId);
            if (diary == null) {
                return Result.error("日记不存在");
            }
            log.info("返回日记详情 - id: {}, images: {}", diary.getId(), diary.getImages());
            return Result.success(diary);
        } catch (NumberFormatException e) {
            log.error("日记ID格式错误 - id: {}", id);
            return Result.error("日记ID格式错误");
        } catch (Exception e) {
            log.error("获取日记详情失败", e);
            return Result.error("获取失败: " + e.getMessage());
        }
    }

    /**
     * 更新日记
     */
    @PutMapping("/{id}")
    public Result<DiaryResponse> updateDiary(
            @PathVariable Long id,
            @RequestBody DiaryRequest request,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        try {
            DiaryResponse diary = diaryService.updateDiary(userId, id, request);
            if (diary == null) {
                return Result.error("日记不存在");
            }
            return Result.success(diary);
        } catch (Exception e) {
            log.error("更新日记失败", e);
            return Result.error("更新失败: " + e.getMessage());
        }
    }

    /**
     * 删除日记
     */
    @DeleteMapping("/{id}")
    public Result<Void> deleteDiary(@PathVariable Long id, HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        try {
            boolean success = diaryService.deleteDiary(userId, id);
            if (!success) {
                return Result.error("日记不存在");
            }
            return Result.success();
        } catch (Exception e) {
            log.error("删除日记失败", e);
            return Result.error("删除失败: " + e.getMessage());
        }
    }

    /**
     * 搜索日记
     */
    @GetMapping("/search")
    public Result<DiaryListResponse> searchDiaries(
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) String mood,
            @RequestParam(required = false) String weather,
            @RequestParam(required = false) String startDate,
            @RequestParam(required = false) String endDate,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        try {
            DiarySearchRequest searchRequest = new DiarySearchRequest();
            searchRequest.setKeyword(keyword);
            searchRequest.setMood(mood);
            searchRequest.setWeather(weather);
            searchRequest.setStartDate(startDate);
            searchRequest.setEndDate(endDate);
            searchRequest.setPage(page);
            searchRequest.setSize(size);
            
            DiaryListResponse response = diaryService.searchDiaries(userId, searchRequest);
            return Result.success(response);
        } catch (Exception e) {
            log.error("搜索日记失败", e);
            return Result.error("搜索失败: " + e.getMessage());
        }
    }

    /**
     * 按日期获取日记
     */
    @GetMapping("/by-date")
    public Result<List<DiaryResponse>> getDiariesByDate(
            @RequestParam String date,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        try {
            List<DiaryResponse> diaries = diaryService.getDiariesByDate(userId, date);
            return Result.success(diaries);
        } catch (Exception e) {
            log.error("按日期获取日记失败", e);
            return Result.error("获取失败: " + e.getMessage());
        }
    }
}
