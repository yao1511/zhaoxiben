package com.diary.client;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

import java.util.HashMap;
import java.util.Map;

@Slf4j
@Component
public class RagServiceClient {

    @Value("${ai.service.url:http://localhost:8000}")
    private String aiServiceUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    /**
     * 索引日记到向量数据库
     */
    public boolean indexDiary(Long diaryId, String userId, String content) {
        try {
            String url = aiServiceUrl + "/v1/rag/index";
            log.info("正在索引日记到RAG: diary_id={}, user_id={}, url={}", diaryId, userId, url);

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            Map<String, Object> request = new HashMap<>();
            request.put("diary_id", diaryId);
            request.put("user_id", userId);
            request.put("content", content);

            HttpEntity<Map<String, Object>> entity = new HttpEntity<>(request, headers);
            log.debug("请求体: {}", request);

            ResponseEntity<Map> response = restTemplate.postForEntity(url, entity, Map.class);
            log.info("RAG索引响应: status={}, body={}", response.getStatusCode(), response.getBody());

            if (response.getBody() != null) {
                Integer code = (Integer) response.getBody().get("code");
                boolean success = code != null && code == 0;
                log.info("日记 {} 索引结果: {}", diaryId, success ? "成功" : "失败");
                return success;
            }
            log.warn("RAG响应体为空");
            return false;
        } catch (Exception e) {
            log.error("索引日记到RAG失败: diary_id={}, error={}", diaryId, e.getMessage(), e);
            return false;
        }
    }

    /**
     * 使用RAG进行对话
     */
    public Map<String, Object> chatWithRag(String userId, String message) {
        try {
            String url = aiServiceUrl + "/v1/rag/chat";

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            Map<String, Object> request = new HashMap<>();
            request.put("user_id", userId);
            request.put("message", message);

            HttpEntity<Map<String, Object>> entity = new HttpEntity<>(request, headers);
            ResponseEntity<Map> response = restTemplate.postForEntity(url, entity, Map.class);

            if (response.getBody() != null) {
                Integer code = (Integer) response.getBody().get("code");
                if (code != null && code == 0) {
                    return (Map<String, Object>) response.getBody().get("data");
                }
            }
            return null;
        } catch (Exception e) {
            log.error("RAG对话失败: {}", e.getMessage());
            return null;
        }
    }

    /**
     * 搜索相关日记
     */
    public Map<String, Object> searchDiaries(String userId, String query, int topK) {
        try {
            String url = String.format("%s/v1/rag/search/%s?query=%s&top_k=%d",
                    aiServiceUrl, userId, query, topK);

            ResponseEntity<Map> response = restTemplate.getForEntity(url, Map.class);

            if (response.getBody() != null) {
                Integer code = (Integer) response.getBody().get("code");
                if (code != null && code == 0) {
                    return (Map<String, Object>) response.getBody().get("data");
                }
            }
            return null;
        } catch (Exception e) {
            log.error("搜索日记失败: {}", e.getMessage());
            return null;
        }
    }

    /**
     * 基于RAG分析情绪
     */
    public Map<String, Object> analyzeEmotion(String userId) {
        try {
            String url = aiServiceUrl + "/v1/rag/analyze/" + userId;

            ResponseEntity<Map> response = restTemplate.getForEntity(url, Map.class);

            if (response.getBody() != null) {
                Integer code = (Integer) response.getBody().get("code");
                if (code != null && code == 0) {
                    return (Map<String, Object>) response.getBody().get("data");
                }
            }
            return null;
        } catch (Exception e) {
            log.error("RAG情绪分析失败: {}", e.getMessage());
            return null;
        }
    }
}
