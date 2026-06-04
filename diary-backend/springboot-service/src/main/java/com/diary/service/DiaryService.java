package com.diary.service;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.diary.client.RagServiceClient;
import com.diary.dto.DiaryRequest;
import com.diary.dto.DiaryResponse;
import com.diary.dto.DiaryListResponse;
import com.diary.dto.DiarySearchRequest;
import com.diary.entity.Diary;
import com.diary.entity.UserStats;
import com.diary.mapper.DiaryMapper;
import com.diary.mapper.UserStatsMapper;
import com.diary.utils.RedisUtil;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.BeanUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;

@Slf4j
@Service
public class DiaryService {

    @Autowired
    private DiaryMapper diaryMapper;

    @Autowired
    private UserStatsMapper userStatsMapper;

    @Autowired
    private RagServiceClient ragServiceClient;

    @Autowired
    private UserService userService;

    @Autowired
    private RedisUtil redisUtil;

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    // 缓存过期时间（秒）
    private static final long DIARY_LIST_CACHE_TTL = 600; // 10分钟
    private static final long DIARY_DETAIL_CACHE_TTL = 3600; // 1小时

    /**
     * 创建日记
     */
    @Transactional
    public DiaryResponse createDiary(String userId, DiaryRequest request) {
        log.info("========== 开始创建日记 ==========");
        log.info("用户ID: {}", userId);
        log.info("日记内容长度: {}", request.getContent() != null ? request.getContent().length() : 0);
        log.info("图片列表: {}", request.getImages());

        Diary diary = new Diary();
        BeanUtils.copyProperties(request, diary);
        diary.setUserId(userId);

        // 计算字数
        if (request.getContent() != null) {
            diary.setWordCount(request.getContent().length());
        }

        // 默认私密
        if (diary.getIsPublic() == null) {
            diary.setIsPublic(false);
        }

        // 生成分享码（如果是公开的）
        if (diary.getIsPublic()) {
            diary.setShareCode(generateShareCode());
        }

        diaryMapper.insert(diary);
        log.info("日记已保存到数据库, ID: {}", diary.getId());

        // 更新用户统计
        updateUserStats(userId);

        // 清除该用户的日记列表缓存和用户统计缓存
        clearDiaryListCache(userId);
        userService.clearUserStatsCache(userId);
        log.info("已清除用户 {} 的缓存", userId);

        // 索引到 RAG 向量数据库
        log.info("开始索引到 RAG...");
        try {
            log.info("调用 ragServiceClient.indexDiary({}, {}, content)", diary.getId(), userId);
            boolean success = ragServiceClient.indexDiary(diary.getId(), userId, request.getContent());
            if (success) {
                log.info("✅ 日记 {} 已成功索引到 RAG", diary.getId());
            } else {
                log.warn("❌ 日记 {} 索引到 RAG 失败", diary.getId());
            }
        } catch (Exception e) {
            log.error("❌ 索引日记到 RAG 时出错: {}", e.getMessage(), e);
        }
        log.info("========== 日记创建完成 ==========");

        return convertToResponse(diary);
    }

    /**
     * 获取日记详情
     */
    public DiaryResponse getDiaryById(String userId, Long id) {
        log.info("获取日记详情 - userId: {}, diaryId: {}", userId, id);
        Diary diary = diaryMapper.selectById(id);
        if (diary == null) {
            log.warn("日记不存在 - diaryId: {}", id);
            return null;
        }
        log.info("日记找到 - diaryUserId: {}, requestUserId: {}, images: {}", 
                diary.getUserId(), userId, diary.getImages());
        if (!diary.getUserId().equals(userId)) {
            log.warn("用户无权访问该日记 - diaryUserId: {}, requestUserId: {}", diary.getUserId(), userId);
            return null;
        }
        DiaryResponse response = convertToResponse(diary);
        log.info("返回响应 - id: {}, images: {}", response.getId(), response.getImages());
        return response;
    }

    /**
     * 获取日记列表（分页）- 带缓存
     */
    public DiaryListResponse getDiaryList(String userId, Integer page, Integer size) {
        // 生成缓存 key
        String cacheKey = RedisUtil.getDiaryListKey(userId, page, size);

        // 先尝试从缓存获取
        DiaryListResponse cachedResponse = redisUtil.get(cacheKey);
        if (cachedResponse != null) {
            log.info("从缓存获取日记列表 - userId: {}, page: {}, size: {}", userId, page, size);
            // 验证缓存数据是否包含 images
            boolean hasEmptyImages = cachedResponse.getList().stream()
                    .anyMatch(diary -> diary.getImages() == null || diary.getImages().isEmpty());
            if (!hasEmptyImages) {
                return cachedResponse;
            }
            log.warn("缓存数据缺少 images，重新从数据库获取 - userId: {}", userId);
        }

        log.info("从数据库获取日记列表 - userId: {}, page: {}, size: {}", userId, page, size);

        Page<Diary> pageParam = new Page<>(page, size);

        QueryWrapper<Diary> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", userId)
               .orderByDesc("create_time");

        IPage<Diary> diaryPage = diaryMapper.selectPage(pageParam, wrapper);

        // 调试：打印从数据库查出的原始数据
        diaryPage.getRecords().forEach(diary -> {
            log.info("数据库查询结果 - id: {}, images: {}", diary.getId(), diary.getImages());
        });

        DiaryListResponse response = new DiaryListResponse();
        response.setList(diaryPage.getRecords().stream()
                .map(this::convertToResponse)
                .collect(Collectors.toList()));
        response.setTotal(diaryPage.getTotal());
        response.setPage((int) diaryPage.getCurrent());
        response.setSize((int) diaryPage.getSize());

        // 存入缓存
        redisUtil.set(cacheKey, response, DIARY_LIST_CACHE_TTL);
        log.info("日记列表已缓存 - key: {}, 条数: {}", cacheKey, response.getList().size());

        return response;
    }

    /**
     * 更新日记
     */
    @Transactional
    public DiaryResponse updateDiary(String userId, Long id, DiaryRequest request) {
        Diary diary = diaryMapper.selectById(id);
        if (diary == null || !diary.getUserId().equals(userId)) {
            return null;
        }

        BeanUtils.copyProperties(request, diary);
        diary.setId(id);
        diary.setUserId(userId);

        // 重新计算字数
        if (request.getContent() != null) {
            diary.setWordCount(request.getContent().length());
        }

        // 如果改为公开且没有分享码，生成一个
        if (Boolean.TRUE.equals(diary.getIsPublic()) && !StringUtils.hasText(diary.getShareCode())) {
            diary.setShareCode(generateShareCode());
        }

        diaryMapper.updateById(diary);

        // 清除相关缓存
        clearDiaryListCache(userId);
        redisUtil.delete(RedisUtil.getDiaryDetailKey(id));
        userService.clearUserStatsCache(userId);
        log.info("已清除日记相关缓存 - userId: {}, diaryId: {}", userId, id);

        return convertToResponse(diary);
    }

    /**
     * 删除日记
     */
    @Transactional
    public boolean deleteDiary(String userId, Long id) {
        Diary diary = diaryMapper.selectById(id);
        if (diary == null || !diary.getUserId().equals(userId)) {
            return false;
        }

        int result = diaryMapper.deleteById(id);

        // 更新用户统计
        updateUserStats(userId);

        // 清除相关缓存
        clearDiaryListCache(userId);
        redisUtil.delete(RedisUtil.getDiaryDetailKey(id));
        userService.clearUserStatsCache(userId);
        log.info("已清除日记相关缓存 - userId: {}, diaryId: {}", userId, id);

        return result > 0;
    }

    /**
     * 搜索日记
     */
    public DiaryListResponse searchDiaries(String userId, DiarySearchRequest searchRequest) {
        Page<Diary> pageParam = new Page<>(searchRequest.getPage(), searchRequest.getSize());
        
        QueryWrapper<Diary> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", userId);
        
        // 关键词搜索（内容或标签）
        if (StringUtils.hasText(searchRequest.getKeyword())) {
            wrapper.and(w -> w.like("content", searchRequest.getKeyword())
                    .or()
                    .like("tags", searchRequest.getKeyword()));
        }
        
        // 心情筛选
        if (StringUtils.hasText(searchRequest.getMood())) {
            wrapper.eq("mood", searchRequest.getMood());
        }
        
        // 天气筛选
        if (StringUtils.hasText(searchRequest.getWeather())) {
            wrapper.eq("weather", searchRequest.getWeather());
        }
        
        // 日期范围筛选
        if (StringUtils.hasText(searchRequest.getStartDate())) {
            wrapper.ge("create_time", searchRequest.getStartDate() + " 00:00:00");
        }
        if (StringUtils.hasText(searchRequest.getEndDate())) {
            wrapper.le("create_time", searchRequest.getEndDate() + " 23:59:59");
        }
        
        wrapper.orderByDesc("create_time");
        
        IPage<Diary> diaryPage = diaryMapper.selectPage(pageParam, wrapper);
        
        DiaryListResponse response = new DiaryListResponse();
        response.setList(diaryPage.getRecords().stream()
                .map(this::convertToResponse)
                .collect(Collectors.toList()));
        response.setTotal(diaryPage.getTotal());
        response.setPage((int) diaryPage.getCurrent());
        response.setSize((int) diaryPage.getSize());
        
        return response;
    }

    /**
     * 按日期获取日记
     */
    public List<DiaryResponse> getDiariesByDate(String userId, String date) {
        QueryWrapper<Diary> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", userId)
               .likeRight("create_time", date)
               .orderByDesc("create_time");
        
        List<Diary> diaries = diaryMapper.selectList(wrapper);
        return diaries.stream()
                .map(this::convertToResponse)
                .collect(Collectors.toList());
    }

    /**
     * 转换实体为响应对象
     */
    private DiaryResponse convertToResponse(Diary diary) {
        DiaryResponse response = new DiaryResponse();
        
        // 手动复制字段，避免 BeanUtils 的问题
        response.setId(diary.getId());
        response.setContent(diary.getContent());
        response.setWeather(diary.getWeather());
        response.setMood(diary.getMood());
        response.setVoiceUrl(diary.getVoiceUrl());
        response.setTags(diary.getTags());
        response.setWordCount(diary.getWordCount());
        response.setIsPublic(diary.getIsPublic());
        response.setShareCode(diary.getShareCode());
        response.setCreateTime(diary.getCreateTime());
        response.setUpdateTime(diary.getUpdateTime());
        
        // 特别处理 images 字段
        List<String> images = diary.getImages();
        log.info("转换前 images - id: {}, images: {}, isNull: {}", diary.getId(), images, images == null);
        if (images != null && !images.isEmpty()) {
            response.setImages(new java.util.ArrayList<>(images));
        } else {
            response.setImages(java.util.Collections.emptyList());
        }
        
        log.info("转换日记响应 - id: {}, images: {}", response.getId(), response.getImages());
        return response;
    }

    /**
     * 生成分享码
     */
    private String generateShareCode() {
        return UUID.randomUUID().toString().replace("-", "").substring(0, 8).toUpperCase();
    }

    /**
     * 更新用户统计
     */
    private void updateUserStats(String userId) {
        // 查询日记总数和总字数
        QueryWrapper<Diary> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", userId);
        List<Diary> diaries = diaryMapper.selectList(wrapper);
        
        int totalDiaries = diaries.size();
        int totalWords = diaries.stream()
                .mapToInt(d -> d.getWordCount() != null ? d.getWordCount() : 0)
                .sum();
        
        // 计算连续打卡天数
        int streakDays = calculateStreakDays(diaries);
        
        // 获取最后写日记日期
        String lastDiaryDate = diaries.stream()
                .findFirst()
                .map(d -> d.getCreateTime().format(DateTimeFormatter.ofPattern("yyyy-MM-dd")))
                .orElse(null);
        
        // 更新或插入统计记录
        UserStats stats = userStatsMapper.selectById(userId);
        if (stats == null) {
            stats = new UserStats();
            stats.setUserId(userId);
            stats.setCreateTime(LocalDateTime.now());
        }
        
        stats.setTotalDiaries(totalDiaries);
        stats.setTotalWords(totalWords);
        stats.setStreakDays(streakDays);
        stats.setLastDiaryDate(lastDiaryDate);
        stats.setUpdateTime(LocalDateTime.now());
        
        userStatsMapper.updateById(stats);
    }

    /**
     * 计算连续打卡天数
     */
    private int calculateStreakDays(List<Diary> diaries) {
        if (diaries.isEmpty()) {
            return 0;
        }

        List<LocalDate> dates = diaries.stream()
                .map(d -> d.getCreateTime().toLocalDate())
                .distinct()
                .sorted((d1, d2) -> -d1.compareTo(d2))  // 降序
                .collect(Collectors.toList());

        LocalDate today = LocalDate.now();
        LocalDate yesterday = today.minusDays(1);

        // 如果今天或昨天没有写日记，连续天数为0
        if (!dates.get(0).equals(today) && !dates.get(0).equals(yesterday)) {
            return 0;
        }

        int streak = 1;
        for (int i = 1; i < dates.size(); i++) {
            if (dates.get(i).equals(dates.get(i - 1).minusDays(1))) {
                streak++;
            } else {
                break;
            }
        }

        return streak;
    }

    /**
     * 清除用户的日记列表缓存
     */
    private void clearDiaryListCache(String userId) {
        try {
            String pattern = RedisUtil.getDiaryListPattern(userId);
            Set<String> keys = redisTemplate.keys(pattern);
            if (keys != null && !keys.isEmpty()) {
                redisUtil.delete(keys);
                log.info("清除日记列表缓存 {} 条 - userId: {}", keys.size(), userId);
            }
        } catch (Exception e) {
            log.error("清除日记列表缓存失败 - userId: {}", userId, e);
        }
    }
}
