package com.diary.controller;

import com.diary.dto.Result;
import jakarta.servlet.http.HttpServletRequest;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@Slf4j
@RestController
@RequestMapping("/api/file")
public class FileController {

    @Value("${file.upload.path}")
    private String uploadPath;

    @PostMapping("/upload")
    public Result<Map<String, String>> uploadFile(
            @RequestParam("file") MultipartFile file,
            HttpServletRequest request) {
        
        String userId = (String) request.getAttribute("userId");
        log.info("========== 开始文件上传 ==========");
        log.info("用户ID: {}", userId);
        log.info("上传路径配置: {}", uploadPath);
        
        if (userId == null) {
            log.error("用户未登录，无法获取 userId");
            return Result.error("未登录");
        }
        
        if (file.isEmpty()) {
            log.warn("上传文件为空");
            return Result.error("文件不能为空");
        }

        try {
            // 检查并创建上传根目录
            File rootDir = new File(uploadPath);
            log.info("上传根目录绝对路径: {}", rootDir.getAbsolutePath());
            log.info("上传根目录是否存在: {}", rootDir.exists());
            log.info("上传根目录是否可写: {}", rootDir.canWrite());
            
            if (!rootDir.exists()) {
                log.info("创建上传根目录...");
                boolean created = rootDir.mkdirs();
                log.info("上传根目录创建结果: {}", created);
                if (!created) {
                    log.error("无法创建上传根目录: {}", uploadPath);
                    return Result.error("服务器配置错误，无法创建上传目录");
                }
            }

            // 创建用户目录
            String userDir = uploadPath + File.separator + userId;
            File dir = new File(userDir);
            log.info("用户目录: {}", dir.getAbsolutePath());
            
            if (!dir.exists()) {
                log.info("创建用户目录...");
                boolean created = dir.mkdirs();
                log.info("用户目录创建结果: {}", created);
                if (!created) {
                    log.error("无法创建用户目录: {}", userDir);
                    return Result.error("无法创建用户上传目录");
                }
            }

            // 生成文件名
            String originalFilename = file.getOriginalFilename();
            log.info("原始文件名: {}", originalFilename);
            
            String extension = "";
            if (originalFilename != null && originalFilename.contains(".")) {
                extension = originalFilename.substring(originalFilename.lastIndexOf("."));
            }
            String newFilename = UUID.randomUUID().toString() + extension;
            log.info("新文件名: {}", newFilename);

            // 保存文件
            Path filePath = Paths.get(userDir, newFilename);
            log.info("文件保存路径: {}", filePath.toAbsolutePath());
            
            Files.write(filePath, file.getBytes());
            log.info("文件写入成功，大小: {} bytes", file.getSize());

            // 返回访问URL
            String fileUrl = "/uploads/" + userId + "/" + newFilename;
            
            Map<String, String> result = new HashMap<>();
            result.put("url", fileUrl);
            result.put("filename", newFilename);

            log.info("文件上传成功，返回URL: {}", fileUrl);
            log.info("========== 文件上传完成 ==========");
            
            return Result.success(result);
        } catch (IOException e) {
            log.error("文件上传失败 - IO错误: {}", e.getMessage(), e);
            return Result.error("上传失败: " + e.getMessage());
        } catch (Exception e) {
            log.error("文件上传失败 - 未知错误: {}", e.getMessage(), e);
            return Result.error("上传失败: " + e.getMessage());
        }
    }
}
