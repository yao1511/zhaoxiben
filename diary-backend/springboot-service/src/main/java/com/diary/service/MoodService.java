package com.diary.service;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.diary.entity.Diary;
import com.diary.mapper.DiaryMapper;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;

@Slf4j
@Service
public class MoodService {

    @Autowired
    private DiaryMapper diaryMapper;

    public Map<String, Object> generateWeeklyReport(String userId) {
        // 获取最近7天的日记
        LocalDateTime endDate = LocalDateTime.now();
        LocalDateTime startDate = endDate.minusDays(6);

        QueryWrapper<Diary> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", userId)
                .eq("deleted", 0)
                .ge("create_time", startDate)
                .le("create_time", endDate)
                .orderByDesc("create_time");

        List<Diary> diaries = diaryMapper.selectList(wrapper);

        // 构建周报数据
        Map<String, Object> report = new HashMap<>();

        // 日期范围
        String dateRange = formatDateRange(startDate.toLocalDate(), endDate.toLocalDate());
        report.put("dateRange", dateRange);

        // 情绪概览
        Map<String, Object> overallMood = analyzeOverallMood(diaries);
        report.put("overallMood", overallMood);

        // 情绪标签
        List<Map<String, String>> moodTags = generateMoodTags(diaries);
        report.put("moodTags", moodTags);

        // 周数据（用于图表）
        List<Map<String, Object>> weeklyData = generateWeeklyData(diaries, startDate.toLocalDate());
        report.put("weeklyData", weeklyData);

        // 日记摘录
        List<Map<String, String>> excerpts = generateExcerpts(diaries);
        report.put("excerpts", excerpts);

        // AI 建议
        String suggestion = generateSuggestion(diaries, overallMood);
        report.put("suggestion", suggestion);

        return report;
    }

    private String formatDateRange(LocalDate start, LocalDate end) {
        DateTimeFormatter formatter = DateTimeFormatter.ofPattern("M月d日");
        return start.format(formatter) + " - " + end.format(formatter);
    }

    private Map<String, Object> analyzeOverallMood(List<Diary> diaries) {
        Map<String, Object> result = new HashMap<>();

        if (diaries.isEmpty()) {
            result.put("emoji", "😐");
            result.put("description", "本周还没有写日记记录，开始记录第一篇日记吧！");
            return result;
        }

        // 统计情绪
        Map<String, Integer> moodCount = new HashMap<>();
        for (Diary diary : diaries) {
            String mood = diary.getMood();
            if (mood != null) {
                moodCount.put(mood, moodCount.getOrDefault(mood, 0) + 1);
            }
        }

        // 找出主要情绪
        String dominantMood = moodCount.entrySet().stream()
                .max(Map.Entry.comparingByValue())
                .map(Map.Entry::getKey)
                .orElse("平静");

        // 根据主要情绪设置 emoji 和描述
        String emoji;
        String description;

        switch (dominantMood) {
            case "开心":
            case "高兴":
            case "愉快":
                emoji = "😊";
                description = "本周整体情绪积极向上，充满正能量！";
                break;
            case "平静":
            case "放松":
                emoji = "😌";
                description = "本周情绪平稳，心态平和，生活节奏良好。";
                break;
            case "疲惫":
            case "累":
                emoji = "😔";
                description = "本周可能有些疲惫，注意休息和调整。";
                break;
            case "焦虑":
            case "紧张":
                emoji = "😰";
                description = "本周情绪有些波动，建议适当放松减压。";
                break;
            default:
                emoji = "😐";
                description = "本周情绪状态平稳，继续保持记录习惯。";
        }

        result.put("emoji", emoji);
        result.put("description", description);

        return result;
    }

    private List<Map<String, String>> generateMoodTags(List<Diary> diaries) {
        List<Map<String, String>> tags = new ArrayList<>();

        if (diaries.isEmpty()) {
            return tags;
        }

        // 分析内容关键词
        Set<String> positiveWords = new HashSet<>(Arrays.asList(
                "开心", "快乐", "幸福", "满足", "充实", "美好", "棒", "优秀", "成功", "喜欢", "爱", "感恩"
        ));
        Set<String> activityWords = new HashSet<>(Arrays.asList(
                "工作", "学习", "运动", "阅读", "旅行", "聚会", "电影", "美食"
        ));

        boolean hasPositive = false;
        boolean hasWork = false;
        boolean hasRelax = false;

        for (Diary diary : diaries) {
            String content = diary.getContent();
            if (content == null) continue;

            for (String word : positiveWords) {
                if (content.contains(word)) {
                    hasPositive = true;
                    break;
                }
            }

            if (content.contains("工作") || content.contains("项目") || content.contains("学习")) {
                hasWork = true;
            }
            if (content.contains("休息") || content.contains("放松") || content.contains("娱乐")) {
                hasRelax = true;
            }
        }

        if (hasPositive) {
            tags.add(createTag("积极", "positive"));
        }
        if (hasWork) {
            tags.add(createTag("充实", "positive"));
        }
        if (hasRelax) {
            tags.add(createTag("放松", "neutral"));
        }
        if (diaries.size() >= 5) {
            tags.add(createTag("坚持", "positive"));
        }

        if (tags.isEmpty()) {
            tags.add(createTag("记录", "neutral"));
        }

        return tags;
    }

    private Map<String, String> createTag(String name, String type) {
        Map<String, String> tag = new HashMap<>();
        tag.put("name", name);
        tag.put("type", type);
        return tag;
    }

    private List<Map<String, Object>> generateWeeklyData(List<Diary> diaries, LocalDate startDate) {
        List<Map<String, Object>> data = new ArrayList<>();
        String[] days = {"周一", "周二", "周三", "周四", "周五", "周六", "周日"};

        // 按日期分组日记
        Map<LocalDate, List<Diary>> diaryByDate = new HashMap<>();
        for (Diary diary : diaries) {
            LocalDate date = diary.getCreateTime().toLocalDate();
            diaryByDate.computeIfAbsent(date, k -> new ArrayList<>()).add(diary);
        }

        for (int i = 0; i < 7; i++) {
            LocalDate currentDate = startDate.plusDays(i);
            List<Diary> dayDiaries = diaryByDate.getOrDefault(currentDate, new ArrayList<>());

            Map<String, Object> dayData = new HashMap<>();
            dayData.put("day", days[i]);

            if (dayDiaries.isEmpty()) {
                dayData.put("emoji", "📝");
                dayData.put("color", "#E0E0E0");
                dayData.put("score", 30);
            } else {
                // 根据情绪设置颜色和分数
                String mood = dayDiaries.get(0).getMood();
                int score = calculateMoodScore(mood);
                dayData.put("emoji", getMoodEmoji(mood));
                dayData.put("color", getMoodColor(mood));
                dayData.put("score", score);
            }

            data.add(dayData);
        }

        return data;
    }

    private int calculateMoodScore(String mood) {
        if (mood == null) return 50;
        switch (mood) {
            case "开心":
            case "高兴":
            case "愉快":
                return 90;
            case "平静":
            case "放松":
                return 70;
            case "疲惫":
            case "累":
                return 40;
            case "焦虑":
            case "难过":
                return 30;
            default:
                return 60;
        }
    }

    private String getMoodEmoji(String mood) {
        if (mood == null) return "😐";
        switch (mood) {
            case "开心":
            case "高兴":
            case "愉快":
                return "😊";
            case "平静":
            case "放松":
                return "😌";
            case "疲惫":
            case "累":
                return "😔";
            case "焦虑":
            case "紧张":
                return "😰";
            case "难过":
            case "伤心":
                return "😢";
            default:
                return "😐";
        }
    }

    private String getMoodColor(String mood) {
        if (mood == null) return "#9E9E9E";
        switch (mood) {
            case "开心":
            case "高兴":
            case "愉快":
                return "#4CAF50";
            case "平静":
            case "放松":
                return "#8BC34A";
            case "疲惫":
            case "累":
                return "#FFC107";
            case "焦虑":
            case "紧张":
                return "#FF9800";
            case "难过":
            case "伤心":
                return "#F44336";
            default:
                return "#9E9E9E";
        }
    }

    private List<Map<String, String>> generateExcerpts(List<Diary> diaries) {
        List<Map<String, String>> excerpts = new ArrayList<>();

        // 选择最多3篇日记作为摘录
        int count = Math.min(diaries.size(), 3);
        for (int i = 0; i < count; i++) {
            Diary diary = diaries.get(i);
            Map<String, String> excerpt = new HashMap<>();

            LocalDate date = diary.getCreateTime().toLocalDate();
            DateTimeFormatter formatter = DateTimeFormatter.ofPattern("M月d日");
            excerpt.put("date", date.format(formatter));
            excerpt.put("mood", getMoodEmoji(diary.getMood()));

            // 截取内容前100字
            String content = diary.getContent();
            if (content.length() > 100) {
                content = content.substring(0, 100) + "...";
            }
            excerpt.put("content", content);

            excerpts.add(excerpt);
        }

        return excerpts;
    }

    private String generateSuggestion(List<Diary> diaries, Map<String, Object> overallMood) {
        if (diaries.isEmpty()) {
            return "本周还没有写日记记录。建议每天花几分钟记录心情和感受，这样能更好地了解自己的情绪变化。";
        }

        String description = (String) overallMood.get("description");

        if (description.contains("积极")) {
            return "本周你的情绪状态很好！保持这种积极的心态，同时也要注意劳逸结合。建议继续记录生活中的美好时刻，这些回忆会成为宝贵的财富。";
        } else if (description.contains("疲惫")) {
            return "检测到本周你有些疲惫，建议适当放慢节奏，给自己一些休息时间。可以尝试冥想、运动或与朋友聊天来缓解压力。记住，照顾好自己是最重要的。";
        } else if (description.contains("波动")) {
            return "本周情绪有些起伏，这是正常的。建议关注引发情绪变化的原因，找到合适的调节方式。可以尝试写日记来梳理思绪，或者寻求朋友、家人的支持。";
        } else {
            return "本周整体状态平稳。建议继续保持记录习惯，尝试在日记中多记录一些感恩的事情，这有助于提升幸福感。同时，也要关注生活中的小确幸。";
        }
    }
}
