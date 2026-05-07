package com.diary.controller;

import com.diary.dto.LoginRequest;
import com.diary.dto.PasswordLoginRequest;
import com.diary.dto.RegisterRequest;
import com.diary.dto.Result;
import com.diary.service.UserService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@Slf4j
@RestController
@RequestMapping("/api/auth")
public class AuthController {

    @Autowired
    private UserService userService;

    @PostMapping("/guest")
    public Result<Map<String, Object>> guestLogin() {
        try {
            Map<String, Object> result = userService.guestLogin();
            return Result.success(result);
        } catch (Exception e) {
            log.error("游客登录失败", e);
            return Result.error("登录失败");
        }
    }

    @PostMapping("/wechat")
    public Result<Map<String, Object>> wechatLogin(@RequestBody LoginRequest request) {
        try {
            if (request.getCode() == null || request.getCode().isEmpty()) {
                return Result.error("微信授权码不能为空");
            }
            Map<String, Object> result = userService.wechatLogin(request.getCode());
            return Result.success(result);
        } catch (Exception e) {
            log.error("微信登录失败", e);
            return Result.error("微信登录失败: " + e.getMessage());
        }
    }

    @PostMapping("/login")
    public Result<Map<String, Object>> passwordLogin(@RequestBody PasswordLoginRequest request) {
        try {
            if (request.getUsername() == null || request.getUsername().isEmpty()) {
                return Result.error("用户名不能为空");
            }
            if (request.getPassword() == null || request.getPassword().isEmpty()) {
                return Result.error("密码不能为空");
            }
            Map<String, Object> result = userService.passwordLogin(request);
            return Result.success(result);
        } catch (Exception e) {
            log.error("账号密码登录失败", e);
            return Result.error(e.getMessage());
        }
    }

    @PostMapping("/register")
    public Result<Map<String, Object>> register(@RequestBody RegisterRequest request) {
        try {
            if (request.getUsername() == null || request.getUsername().isEmpty()) {
                return Result.error("用户名不能为空");
            }
            if (request.getPassword() == null || request.getPassword().isEmpty()) {
                return Result.error("密码不能为空");
            }
            if (request.getUsername().length() < 3 || request.getUsername().length() > 20) {
                return Result.error("用户名长度需在 3-20 位之间");
            }
            if (request.getPassword().length() < 6 || request.getPassword().length() > 20) {
                return Result.error("密码长度需在 6-20 位之间");
            }
            Map<String, Object> result = userService.register(request);
            return Result.success(result);
        } catch (Exception e) {
            log.error("用户注册失败", e);
            return Result.error(e.getMessage());
        }
    }
}
