package com.diary.controller;

import com.diary.client.AiServiceClient;
import com.diary.client.RagServiceClient;
import com.diary.dto.Result;
import jakarta.servlet.http.HttpServletRequest;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@Slf4j
@RestController
@RequestMapping("/api/chat")
public class ChatController {

    @Autowired
    private AiServiceClient aiServiceClient;

    @Autowired
    private RagServiceClient ragServiceClient;

    private String getUserId(HttpServletRequest request) {
        return (String) request.getAttribute("userId");
    }

    /**
     * 发送聊天消息
     */
    @PostMapping
    public Result<Map<String, String>> chat(
            @RequestBody Map<String, String> requestBody,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        String message = requestBody.get("message");

        if (message == null || message.trim().isEmpty()) {
            return Result.error("消息不能为空");
        }

        try {
            String reply = aiServiceClient.chat(userId, message);
            Map<String, String> result = new HashMap<>();
            result.put("reply", reply);
            return Result.success(result);
        } catch (Exception e) {
            log.error("聊天失败", e);
            return Result.error("聊天服务暂时不可用");
        }
    }

    /**
     * 获取聊天历史
     */
    @GetMapping("/history")
    @SuppressWarnings("unchecked")
    public Result<Map<String, Object>> getChatHistory(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int pageSize,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);

        try {
            Map<String, Object> history = aiServiceClient.getChatHistory(userId, page, pageSize);
            return Result.success(history);
        } catch (Exception e) {
            log.error("获取聊天历史失败", e);
            return Result.error("获取聊天历史失败");
        }
    }

    /**
     * 清空聊天历史
     */
    @DeleteMapping("/history")
    public Result<Boolean> clearChatHistory(HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);

        try {
            boolean success = aiServiceClient.clearChatHistory(userId);
            return Result.success(success);
        } catch (Exception e) {
            log.error("清空聊天历史失败", e);
            return Result.error("清空聊天历史失败");
        }
    }

    /**
     * 情感分析
     */
    @PostMapping("/analyze")
    @SuppressWarnings("unchecked")
    public Result<Map<String, Object>> analyzeSentiment(@RequestBody Map<String, String> requestBody) {
        String content = requestBody.get("content");

        if (content == null || content.trim().isEmpty()) {
            return Result.error("内容不能为空");
        }

        try {
            Map<String, Object> result = aiServiceClient.analyzeSentiment(content);
            return Result.success(result);
        } catch (Exception e) {
            log.error("情感分析失败", e);
            return Result.error("情感分析失败");
        }
    }

    /**
     * AI 服务健康检查
     */
    @GetMapping("/health")
    public Result<Map<String, Object>> healthCheck() {
        boolean healthy = aiServiceClient.healthCheck();
        Map<String, Object> result = new HashMap<>();
        result.put("healthy", healthy);
        result.put("service", "ai-service");
        return Result.success(result);
    }

    // ========== RAG 相关接口 ==========

    /**
     * 使用 RAG 进行对话
     */
    @PostMapping("/rag")
    @SuppressWarnings("unchecked")
    public Result<Map<String, Object>> ragChat(
            @RequestBody Map<String, String> requestBody,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);
        String message = requestBody.get("message");

        if (message == null || message.trim().isEmpty()) {
            return Result.error("消息不能为空");
        }

        try {
            Map<String, Object> result = ragServiceClient.chatWithRag(userId, message);
            if (result != null) {
                return Result.success(result);
            } else {
                // RAG 失败时回退到普通对话
                String reply = aiServiceClient.chat(userId, message);
                Map<String, Object> fallbackResult = new HashMap<>();
                fallbackResult.put("reply", reply);
                fallbackResult.put("sources", new Object[]{});
                fallbackResult.put("used_rag", false);
                return Result.success(fallbackResult);
            }
        } catch (Exception e) {
            log.error("RAG 对话失败", e);
            return Result.error("对话服务暂时不可用");
        }
    }

    /**
     * 搜索相关日记
     */
    @GetMapping("/rag/search")
    @SuppressWarnings("unchecked")
    public Result<Map<String, Object>> searchDiaries(
            @RequestParam String query,
            @RequestParam(defaultValue = "5") int topK,
            HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);

        if (query == null || query.trim().isEmpty()) {
            return Result.error("查询内容不能为空");
        }

        try {
            Map<String, Object> result = ragServiceClient.searchDiaries(userId, query, topK);
            if (result != null) {
                return Result.success(result);
            } else {
                return Result.error("搜索失败");
            }
        } catch (Exception e) {
            log.error("搜索日记失败", e);
            return Result.error("搜索服务暂时不可用");
        }
    }

    /**
     * 基于 RAG 分析用户情绪
     */
    @GetMapping("/rag/analyze")
    @SuppressWarnings("unchecked")
    public Result<Map<String, Object>> analyzeEmotionWithRag(HttpServletRequest httpRequest) {
        String userId = getUserId(httpRequest);

        try {
            Map<String, Object> result = ragServiceClient.analyzeEmotion(userId);
            if (result != null) {
                return Result.success(result);
            } else {
                return Result.error("分析失败");
            }
        } catch (Exception e) {
            log.error("RAG 情绪分析失败", e);
            return Result.error("分析服务暂时不可用");
        }
    }
}
