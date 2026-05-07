package com.diary.dto;

import lombok.Data;

@Data
public class LoginRequest {
    private String code;
    private String loginType;
}
