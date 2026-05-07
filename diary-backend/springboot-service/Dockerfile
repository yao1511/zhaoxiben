FROM eclipse-temurin:17-jdk-alpine

WORKDIR /app

# 复制打包好的 jar 文件
COPY target/diary-springboot-1.0.0.jar app.jar

# 暴露端口
EXPOSE 8080

# 启动命令
ENTRYPOINT ["java", "-jar", "app.jar"]
