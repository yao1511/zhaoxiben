package com.diary.client;

import com.diary.dto.Result;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.HashMap;
import java.util.Map;

@Slf4j
@Component
public class AiServiceClient {

    private final String aiServiceUrl;
    private final WebClient webClient;

    public AiServiceClient(@Value("${ai.service.url}") String aiServiceUrl) {
        this.aiServiceUrl = aiServiceUrl;
        this.webClient = WebClient.builder()
                .baseUrl(aiServiceUrl)
                .build();
    }

    /**
     * 发送聊天消息
     *
     * @param userId  用户ID
     * @param message 消息内容
     * @return AI回复
     */
    public String chat(String userId, String message) {
        try {
            Map<String, String> requestBody = new HashMap<>();
            requestBody.put("user_id", userId);
            requestBody.put("message", message);

            Result<Map<String, Object>> response = webClient.post()
                    .uri("/v1/chat")
                    .contentType(MediaType.APPLICATION_JSON)
                    .bodyValue(requestBody)
                    .retrieve()
                    .onStatus(HttpStatusCode::isError, clientResponse ->
                            clientResponse.bodyToMono(String.class)
                                    .flatMap(errorBody -> {
                                        log.error("AI服务调用失败: {}", errorBody);
                                        return Mono.error(new RuntimeException("AI服务调用失败"));
                                    })
                    )
                    .bodyToMono(new ParameterizedTypeReference<Result<Map<String, Object>>>() {})
                    .block();

            if (response != null && response.getCode() == 0 && response.getData() != null) {
                return (String) response.getData().get("reply");
            }

            return "抱歉，AI服务暂时不可用，请稍后再试。";
        } catch (Exception e) {
            log.error("调用AI服务失败", e);
            return "抱歉，发生了一些错误，请稍后再试。";
        }
    }

    /**
     * 分析情感
     *
     * @param content 日记内容
     * @return 情感分析结果
     */
    @SuppressWarnings("unchecked")
    public Map<String, Object> analyzeSentiment(String content) {
        try {
            Map<String, String> requestBody = new HashMap<>();
            requestBody.put("content", content);

            Result<Map<String, Object>> response = webClient.post()
                    .uri("/v1/analyze")
                    .contentType(MediaType.APPLICATION_JSON)
                    .bodyValue(requestBody)
                    .retrieve()
                    .onStatus(HttpStatusCode::isError, clientResponse ->
                            clientResponse.bodyToMono(String.class)
                                    .flatMap(errorBody -> {
                                        log.error("情感分析服务调用失败: {}", errorBody);
                                        return Mono.error(new RuntimeException("情感分析服务调用失败"));
                                    })
                    )
                    .bodyToMono(new ParameterizedTypeReference<Result<Map<String, Object>>>() {})
                    .block();

            if (response != null && response.getCode() == 0 && response.getData() != null) {
                return response.getData();
            }

            // 返回默认结果
            Map<String, Object> defaultResult = new HashMap<>();
            defaultResult.put("sentiment", "neutral");
            defaultResult.put("score", 0.5);
            return defaultResult;
        } catch (Exception e) {
            log.error("调用情感分析服务失败", e);
            Map<String, Object> defaultResult = new HashMap<>();
            defaultResult.put("sentiment", "neutral");
            defaultResult.put("score", 0.5);
            return defaultResult;
        }
    }

    /**
     * 获取聊天历史
     *
     * @param userId   用户ID
     * @param page     页码
     * @param pageSize 每页数量
     * @return 聊天历史
     */
    @SuppressWarnings("unchecked")
    public Map<String, Object> getChatHistory(String userId, int page, int pageSize) {
        try {
            Result<Map<String, Object>> response = webClient.get()
                    .uri(uriBuilder -> uriBuilder
                            .path("/v1/chat/history/{user_id}")
                            .queryParam("page", page)
                            .queryParam("page_size", pageSize)
                            .build(userId))
                    .retrieve()
                    .onStatus(HttpStatusCode::isError, clientResponse ->
                            clientResponse.bodyToMono(String.class)
                                    .flatMap(errorBody -> {
                                        log.error("获取聊天历史失败: {}", errorBody);
                                        return Mono.error(new RuntimeException("获取聊天历史失败"));
                                    })
                    )
                    .bodyToMono(new ParameterizedTypeReference<Result<Map<String, Object>>>() {})
                    .block();

            if (response != null && response.getCode() == 0 && response.getData() != null) {
                return response.getData();
            }

            return new HashMap<>();
        } catch (Exception e) {
            log.error("获取聊天历史失败", e);
            return new HashMap<>();
        }
    }

    /**
     * 清空聊天历史
     *
     * @param userId 用户ID
     * @return 是否成功
     */
    public boolean clearChatHistory(String userId) {
        try {
            Result<Map<String, Object>> response = webClient.delete()
                    .uri("/v1/chat/history/{user_id}", userId)
                    .retrieve()
                    .onStatus(HttpStatusCode::isError, clientResponse ->
                            clientResponse.bodyToMono(String.class)
                                    .flatMap(errorBody -> {
                                        log.error("清空聊天历史失败: {}", errorBody);
                                        return Mono.error(new RuntimeException("清空聊天历史失败"));
                                    })
                    )
                    .bodyToMono(new ParameterizedTypeReference<Result<Map<String, Object>>>() {})
                    .block();

            return response != null && response.getCode() == 0;
        } catch (Exception e) {
            log.error("清空聊天历史失败", e);
            return false;
        }
    }

    /**
     * 健康检查
     *
     * @return 是否健康
     */
    public boolean healthCheck() {
        try {
            Map<String, Object> response = webClient.get()
                    .uri("/health")
                    .retrieve()
                    .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {})
                    .block();

            return response != null && "healthy".equals(response.get("status"));
        } catch (Exception e) {
            log.error("AI服务健康检查失败", e);
            return false;
        }
    }
}
