package com.diary.dto;

import lombok.Data;

@Data
public class UserInfoRequest {
    private String nickname;
    private String avatar;
    private String phone;
    private String email;
    private Integer gender;
    private String birthday;
    private String signature;
}
