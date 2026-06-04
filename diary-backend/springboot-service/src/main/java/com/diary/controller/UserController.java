package com.diary.controller;

import com.diary.dto.Result;
import com.diary.dto.UserInfoRequest;
import com.diary.entity.User;
import com.diary.service.UserService;
import com.diary.utils.JwtUtil;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@Slf4j
@RestController
@RequestMapping("/api/user")
public class UserController {

    @Autowired
    private UserService userService;

    @Autowired
    private JwtUtil jwtUtil;

    @GetMapping("/info")
    public Result<Map<String, Object>> getUserInfo(@RequestHeader("Authorization") String authHeader) {
        try {
            String token = authHeader.replace("Bearer ", "");
            String userId = jwtUtil.getUserIdFromToken(token);
            
            User user = userService.getUserById(userId);
            if (user == null) {
                return Result.error("用户不存在");
            }
            
            Map<String, Object> data = new HashMap<>();
            data.put("userId", user.getUserId());
            data.put("nickname", user.getNickname());
            data.put("avatar", user.getAvatar());
            data.put("phone", user.getPhone());
            data.put("email", user.getEmail());
            data.put("gender", user.getGender());
            data.put("birthday", user.getBirthday());
            data.put("signature", user.getSignature());
            data.put("loginType", user.getLoginType());
            data.put("createTime", user.getCreateTime());
            
            return Result.success(data);
        } catch (Exception e) {
            log.error("获取用户信息失败", e);
            return Result.error("获取用户信息失败");
        }
    }

    @PutMapping("/info")
    public Result<Map<String, Object>> updateUserInfo(
            @RequestHeader("Authorization") String authHeader,
            @RequestBody UserInfoRequest request) {
        try {
            String token = authHeader.replace("Bearer ", "");
            String userId = jwtUtil.getUserIdFromToken(token);
            
            log.info("========== 更新用户信息 ==========");
            log.info("用户ID: {}", userId);
            log.info("请求数据 - nickname: {}, avatar: {}, gender: {}, birthday: {}, signature: {}",
                    request.getNickname(), request.getAvatar(), request.getGender(), 
                    request.getBirthday(), request.getSignature());
            
            User user = userService.getUserById(userId);
            if (user == null) {
                log.warn("用户不存在 - userId: {}", userId);
                return Result.error("用户不存在");
            }
            
            log.info("更新前用户数据 - avatar: {}", user.getAvatar());
            
            // 更新允许修改的字段
            if (request.getNickname() != null) {
                user.setNickname(request.getNickname());
            }
            if (request.getAvatar() != null) {
                log.info("更新头像 - 旧值: {}, 新值: {}", user.getAvatar(), request.getAvatar());
                user.setAvatar(request.getAvatar());
            }
            if (request.getPhone() != null) {
                user.setPhone(request.getPhone());
            }
            if (request.getEmail() != null) {
                user.setEmail(request.getEmail());
            }
            if (request.getGender() != null) {
                user.setGender(request.getGender());
            }
            if (request.getBirthday() != null) {
                user.setBirthday(request.getBirthday());
            }
            if (request.getSignature() != null) {
                user.setSignature(request.getSignature());
            }
            
            boolean success = userService.updateUser(user);
            log.info("更新结果: {}", success);
            
            if (success) {
                // 重新查询确认数据已保存
                User updatedUser = userService.getUserById(userId);
                log.info("更新后用户数据 - avatar: {}", updatedUser.getAvatar());
                
                Map<String, Object> data = new HashMap<>();
                data.put("userId", updatedUser.getUserId());
                data.put("nickname", updatedUser.getNickname());
                data.put("avatar", updatedUser.getAvatar());
                data.put("message", "更新成功");
                log.info("========== 用户信息更新完成 ==========");
                return Result.success(data);
            } else {
                log.warn("更新失败 - userId: {}", userId);
                return Result.error("更新失败");
            }
        } catch (Exception e) {
            log.error("更新用户信息失败", e);
            return Result.error("更新用户信息失败");
        }
    }

    @GetMapping("/stats")
    public Result<Map<String, Object>> getUserStats(@RequestHeader("Authorization") String authHeader) {
        try {
            String token = authHeader.replace("Bearer ", "");
            String userId = jwtUtil.getUserIdFromToken(token);
            
            Map<String, Object> stats = userService.getUserStats(userId);
            return Result.success(stats);
        } catch (Exception e) {
            log.error("获取用户统计失败", e);
            return Result.error("获取用户统计失败");
        }
    }
}
