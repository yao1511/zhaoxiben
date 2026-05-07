package com.diary.service;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.diary.dto.LoginRequest;
import com.diary.dto.PasswordLoginRequest;
import com.diary.dto.RegisterRequest;
import com.diary.entity.User;
import com.diary.entity.UserStats;
import com.diary.mapper.UserMapper;
import com.diary.mapper.UserStatsMapper;
import com.diary.utils.JwtUtil;
import com.diary.utils.PasswordUtil;
import com.diary.utils.RedisUtil;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.reactive.function.client.WebClient;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@Slf4j
@Service
public class UserService {

    @Autowired
    private UserMapper userMapper;

    @Autowired
    private UserStatsMapper userStatsMapper;

    @Autowired
    private JwtUtil jwtUtil;

    @Autowired
    private PasswordUtil passwordUtil;

    @Autowired
    private RedisUtil redisUtil;

    @Value("${wechat.appid:}")
    private String wechatAppId;

    @Value("${wechat.secret:}")
    private String wechatSecret;

    private final WebClient webClient = WebClient.builder().build();

    // 用户统计缓存过期时间（秒）
    private static final long USER_STATS_CACHE_TTL = 300; // 5分钟

    @Transactional
    public Map<String, Object> guestLogin() {
        String userId = "guest_" + UUID.randomUUID().toString().replace("-", "").substring(0, 16);

        User user = new User();
        user.setUserId(userId);
        user.setNickname("游客" + System.currentTimeMillis() % 10000);
        user.setLoginType("guest");
        userMapper.insert(user);

        UserStats stats = new UserStats();
        stats.setUserId(userId);
        stats.setStreakDays(0);
        stats.setTotalDiaries(0);
        stats.setTotalWords(0);
        userStatsMapper.insert(stats);

        String token = jwtUtil.generateToken(userId);

        Map<String, Object> result = new HashMap<>();
        result.put("token", token);
        result.put("userId", userId);
        result.put("nickname", user.getNickname());
        result.put("loginType", "guest");

        return result;
    }

    @Transactional
    public Map<String, Object> wechatLogin(String code) {
        // 模拟微信登录（实际项目中需要调用微信接口）
        // String url = String.format(
        //     "https://api.weixin.qq.com/sns/jscode2session?appid=%s&secret=%s&js_code=%s&grant_type=authorization_code",
        //     wechatAppId, wechatSecret, code
        // );
        
        // 模拟返回 openid
        String openid = "wx_" + UUID.randomUUID().toString().replace("-", "").substring(0, 16);
        
        // 查询用户是否已存在
        QueryWrapper<User> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", openid);
        User user = userMapper.selectOne(wrapper);
        
        if (user == null) {
            // 新用户，创建账号
            user = new User();
            user.setUserId(openid);
            user.setNickname("微信用户" + System.currentTimeMillis() % 10000);
            user.setLoginType("wechat");
            userMapper.insert(user);
            
            // 创建用户统计
            UserStats stats = new UserStats();
            stats.setUserId(openid);
            stats.setStreakDays(0);
            stats.setTotalDiaries(0);
            stats.setTotalWords(0);
            userStatsMapper.insert(stats);
            
            log.info("新微信用户注册: {}", openid);
        } else {
            log.info("微信用户登录: {}", openid);
        }
        
        String token = jwtUtil.generateToken(openid);
        
        Map<String, Object> result = new HashMap<>();
        result.put("token", token);
        result.put("userId", openid);
        result.put("nickname", user.getNickname());
        result.put("loginType", "wechat");
        result.put("avatar", user.getAvatar());
        
        return result;
    }

    public User getUserById(String userId) {
        QueryWrapper<User> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", userId);
        return userMapper.selectOne(wrapper);
    }

    public boolean updateUser(User user) {
        QueryWrapper<User> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", user.getUserId());
        return userMapper.update(user, wrapper) > 0;
    }

    public Map<String, Object> getUserStats(String userId) {
        // 生成缓存 key
        String cacheKey = RedisUtil.getUserStatsKey(userId);

        // 先尝试从缓存获取
        @SuppressWarnings("unchecked")
        Map<String, Object> cachedResult = redisUtil.get(cacheKey);
        if (cachedResult != null) {
            log.info("从缓存获取用户统计 - userId: {}", userId);
            return cachedResult;
        }

        log.info("从数据库获取用户统计 - userId: {}", userId);

        QueryWrapper<UserStats> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", userId);
        UserStats stats = userStatsMapper.selectOne(wrapper);

        Map<String, Object> result = new HashMap<>();
        if (stats != null) {
            result.put("streakDays", stats.getStreakDays());
            result.put("totalDiaries", stats.getTotalDiaries());
            result.put("totalWords", stats.getTotalWords());
            result.put("lastDiaryDate", stats.getLastDiaryDate());
        } else {
            result.put("streakDays", 0);
            result.put("totalDiaries", 0);
            result.put("totalWords", 0);
            result.put("lastDiaryDate", null);
        }

        // 存入缓存
        redisUtil.set(cacheKey, result, USER_STATS_CACHE_TTL);
        log.info("用户统计已缓存 - key: {}", cacheKey);

        return result;
    }

    /**
     * 清除用户统计缓存
     */
    public void clearUserStatsCache(String userId) {
        String cacheKey = RedisUtil.getUserStatsKey(userId);
        redisUtil.delete(cacheKey);
        log.info("已清除用户统计缓存 - userId: {}", userId);
    }

    @Transactional
    public Map<String, Object> passwordLogin(PasswordLoginRequest request) {
        // 查询用户
        QueryWrapper<User> wrapper = new QueryWrapper<>();
        wrapper.eq("username", request.getUsername());
        User user = userMapper.selectOne(wrapper);

        if (user == null) {
            throw new RuntimeException("用户名或密码错误");
        }

        // 验证密码
        if (!passwordUtil.matches(request.getPassword(), user.getPassword())) {
            throw new RuntimeException("用户名或密码错误");
        }

        String token = jwtUtil.generateToken(user.getUserId());

        Map<String, Object> result = new HashMap<>();
        result.put("token", token);
        result.put("userId", user.getUserId());
        result.put("nickname", user.getNickname());
        result.put("loginType", "password");
        result.put("avatar", user.getAvatar());

        log.info("用户登录成功: {}", request.getUsername());
        return result;
    }

    @Transactional
    public Map<String, Object> register(RegisterRequest request) {
        // 检查用户名是否已存在
        QueryWrapper<User> wrapper = new QueryWrapper<>();
        wrapper.eq("username", request.getUsername());
        if (userMapper.selectOne(wrapper) != null) {
            throw new RuntimeException("用户名已存在");
        }

        // 生成 userId
        String userId = "user_" + UUID.randomUUID().toString().replace("-", "").substring(0, 16);

        // 创建用户
        User user = new User();
        user.setUserId(userId);
        user.setUsername(request.getUsername());
        user.setPassword(passwordUtil.encode(request.getPassword()));
        user.setNickname(request.getNickname() != null ? request.getNickname() : "用户" + System.currentTimeMillis() % 10000);
        user.setLoginType("password");
        userMapper.insert(user);

        // 创建用户统计
        UserStats stats = new UserStats();
        stats.setUserId(userId);
        stats.setStreakDays(0);
        stats.setTotalDiaries(0);
        stats.setTotalWords(0);
        userStatsMapper.insert(stats);

        String token = jwtUtil.generateToken(userId);

        Map<String, Object> result = new HashMap<>();
        result.put("token", token);
        result.put("userId", userId);
        result.put("nickname", user.getNickname());
        result.put("loginType", "password");

        log.info("新用户注册成功: {}", request.getUsername());
        return result;
    }
}
