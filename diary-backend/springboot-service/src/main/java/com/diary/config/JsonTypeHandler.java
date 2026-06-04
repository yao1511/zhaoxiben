package com.diary.config;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.extern.slf4j.Slf4j;
import org.apache.ibatis.type.BaseTypeHandler;
import org.apache.ibatis.type.JdbcType;
import org.apache.ibatis.type.MappedJdbcTypes;
import org.apache.ibatis.type.MappedTypes;

import java.sql.CallableStatement;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Collections;
import java.util.List;

@Slf4j
@MappedTypes(List.class)
@MappedJdbcTypes({JdbcType.VARCHAR, JdbcType.ARRAY})
public class JsonTypeHandler extends BaseTypeHandler<List<String>> {

    private static final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    public void setNonNullParameter(PreparedStatement ps, int i, List<String> parameter, JdbcType jdbcType) throws SQLException {
        try {
            String jsonString = objectMapper.writeValueAsString(parameter);
            log.debug("保存 JSON 到数据库 - index: {}, json: {}", i, jsonString);
            ps.setString(i, jsonString);
        } catch (Exception e) {
            log.error("JSON 序列化失败 - parameter: {}, error: {}", parameter, e.getMessage());
            throw new SQLException("Failed to convert List to JSON string", e);
        }
    }

    @Override
    public List<String> getNullableResult(ResultSet rs, String columnName) throws SQLException {
        String json = rs.getString(columnName);
        log.info("从数据库读取 JSON - column: {}, value: {}", columnName, json);
        return parseJson(json);
    }

    @Override
    public List<String> getNullableResult(ResultSet rs, int columnIndex) throws SQLException {
        String json = rs.getString(columnIndex);
        log.info("从数据库读取 JSON - index: {}, value: {}", columnIndex, json);
        return parseJson(json);
    }

    @Override
    public List<String> getNullableResult(CallableStatement cs, int columnIndex) throws SQLException {
        String json = cs.getString(columnIndex);
        return parseJson(json);
    }

    private List<String> parseJson(String json) {
        if (json == null || json.isEmpty() || json.equals("null")) {
            log.info("JSON 为空，返回空列表");
            return Collections.emptyList();
        }
        try {
            List<String> result = objectMapper.readValue(json, new TypeReference<List<String>>() {});
            log.info("JSON 解析成功 - result: {}", result);
            return result != null ? result : Collections.emptyList();
        } catch (Exception e) {
            log.error("JSON 解析失败 - json: {}, error: {}", json, e.getMessage());
            return Collections.emptyList();
        }
    }
}
