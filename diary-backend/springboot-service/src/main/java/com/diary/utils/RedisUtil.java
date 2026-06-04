package com.diary.utils;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Component;

import java.util.Collection;
import java.util.Set;
import java.util.concurrent.TimeUnit;

/**
 * Redis 工具类
 */
@Slf4j
@Component
public class RedisUtil {

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    /**
     * 缓存基本的对象
     *
     * @param key   缓存的键
     * @param value 缓存的值
     */
    public void set(String key, Object value) {
        try {
            redisTemplate.opsForValue().set(key, value);
        } catch (Exception e) {
            log.error("Redis set error, key: {}", key, e);
        }
    }

    /**
     * 缓存基本的对象，并设置过期时间
     *
     * @param key      缓存的键
     * @param value    缓存的值
     * @param timeout  过期时间（秒）
     */
    public void set(String key, Object value, long timeout) {
        try {
            redisTemplate.opsForValue().set(key, value, timeout, TimeUnit.SECONDS);
        } catch (Exception e) {
            log.error("Redis set error, key: {}", key, e);
        }
    }

    /**
     * 获取缓存的对象
     *
     * @param key 缓存的键
     * @return 缓存的值
     */
    @SuppressWarnings("unchecked")
    public <T> T get(String key) {
        try {
            return (T) redisTemplate.opsForValue().get(key);
        } catch (Exception e) {
            log.error("Redis get error, key: {}", key, e);
            return null;
        }
    }

    /**
     * 删除缓存
     *
     * @param key 缓存的键
     */
    public void delete(String key) {
        try {
            redisTemplate.delete(key);
        } catch (Exception e) {
            log.error("Redis delete error, key: {}", key, e);
        }
    }

    /**
     * 批量删除缓存
     *
     * @param keys 缓存的键集合
     */
    public void delete(Collection<String> keys) {
        try {
            redisTemplate.delete(keys);
        } catch (Exception e) {
            log.error("Redis delete error, keys: {}", keys, e);
        }
    }

    /**
     * 判断 key 是否存在
     *
     * @param key 缓存的键
     * @return true 存在，false 不存在
     */
    public boolean hasKey(String key) {
        try {
            return Boolean.TRUE.equals(redisTemplate.hasKey(key));
        } catch (Exception e) {
            log.error("Redis hasKey error, key: {}", key, e);
            return false;
        }
    }

    /**
     * 设置过期时间
     *
     * @param key     缓存的键
     * @param timeout 过期时间（秒）
     * @return true 成功，false 失败
     */
    public boolean expire(String key, long timeout) {
        try {
            return Boolean.TRUE.equals(redisTemplate.expire(key, timeout, TimeUnit.SECONDS));
        } catch (Exception e) {
            log.error("Redis expire error, key: {}", key, e);
            return false;
        }
    }

    /**
     * 获取过期时间
     *
     * @param key 缓存的键
     * @return 过期时间（秒），-1 表示永不过期，-2 表示已过期或不存在
     */
    public Long getExpire(String key) {
        try {
            return redisTemplate.getExpire(key, TimeUnit.SECONDS);
        } catch (Exception e) {
            log.error("Redis getExpire error, key: {}", key, e);
            return null;
        }
    }

    // ============================ 日记相关缓存 Key 生成 ============================

    /**
     * 获取日记列表缓存 key
     *
     * @param userId 用户ID
     * @param page   页码
     * @param size   每页大小
     * @return 缓存 key
     */
    public static String getDiaryListKey(String userId, int page, int size) {
        return String.format("diary:list:%s:%d:%d", userId, page, size);
    }

    /**
     * 获取日记详情缓存 key
     *
     * @param diaryId 日记ID
     * @return 缓存 key
     */
    public static String getDiaryDetailKey(Long diaryId) {
        return String.format("diary:detail:%d", diaryId);
    }

    /**
     * 获取用户统计缓存 key
     *
     * @param userId 用户ID
     * @return 缓存 key
     */
    public static String getUserStatsKey(String userId) {
        return String.format("user:stats:%s", userId);
    }

    /**
     * 获取日记列表缓存 pattern（用于批量删除）
     *
     * @param userId 用户ID
     * @return pattern
     */
    public static String getDiaryListPattern(String userId) {
        return String.format("diary:list:%s:*", userId);
    }

    /**
     * 清除所有日记相关缓存（用于调试或数据修复）
     */
    public void clearAllDiaryCache() {
        try {
            Set<String> keys = redisTemplate.keys("diary:*");
            if (keys != null && !keys.isEmpty()) {
                redisTemplate.delete(keys);
                log.info("清除所有日记缓存 {} 条", keys.size());
            }
        } catch (Exception e) {
            log.error("清除所有日记缓存失败", e);
        }
    }
}
