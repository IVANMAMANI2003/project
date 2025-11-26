package com.upeu.attendance.controller;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.HashMap;
import java.util.Map;

import javax.sql.DataSource;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Controlador para verificar el estado de la aplicación y la base de datos
 */
@RestController
@RequestMapping("/health")
public class HealthController {

    @Autowired
    private DataSource dataSource;

    @GetMapping("/db")
    public ResponseEntity<Map<String, Object>> checkDatabase() {
        Map<String, Object> response = new HashMap<>();
        
        try (Connection connection = dataSource.getConnection()) {
            if (connection != null && !connection.isClosed()) {
                response.put("status", "UP");
                response.put("database", "PostgreSQL");
                response.put("url", connection.getMetaData().getURL());
                response.put("driver", connection.getMetaData().getDriverName());
                response.put("version", connection.getMetaData().getDriverVersion());
                return ResponseEntity.ok(response);
            } else {
                response.put("status", "DOWN");
                response.put("error", "Connection is null or closed");
                return ResponseEntity.status(500).body(response);
            }
        } catch (SQLException e) {
            response.put("status", "DOWN");
            response.put("error", e.getMessage());
            response.put("sqlState", e.getSQLState());
            response.put("errorCode", e.getErrorCode());
            return ResponseEntity.status(500).body(response);
        }
    }

    @GetMapping("/app")
    public ResponseEntity<Map<String, Object>> checkApplication() {
        Map<String, Object> response = new HashMap<>();
        response.put("status", "UP");
        response.put("application", "UPeU Attendance System");
        response.put("version", "1.0.0");
        return ResponseEntity.ok(response);
    }

    @GetMapping("/tables")
    public ResponseEntity<Map<String, Object>> checkTables() {
        Map<String, Object> response = new HashMap<>();
        
        try (Connection connection = dataSource.getConnection()) {
            var metaData = connection.getMetaData();
            var resultSet = metaData.getTables(null, null, "%", new String[]{"TABLE"});
            
            var tables = new java.util.ArrayList<String>();
            while (resultSet.next()) {
                tables.add(resultSet.getString("TABLE_NAME"));
            }
            
            response.put("status", "UP");
            response.put("tables", tables);
            response.put("count", tables.size());
            return ResponseEntity.ok(response);
        } catch (SQLException e) {
            response.put("status", "ERROR");
            response.put("error", e.getMessage());
            return ResponseEntity.status(500).body(response);
        }
    }

    @GetMapping("/students-structure")
    public ResponseEntity<Map<String, Object>> checkStudentsStructure() {
        Map<String, Object> response = new HashMap<>();
        
        try (Connection connection = dataSource.getConnection()) {
            var metaData = connection.getMetaData();
            var resultSet = metaData.getColumns(null, null, "students", "%");
            
            var columns = new java.util.ArrayList<Map<String, Object>>();
            while (resultSet.next()) {
                var column = new java.util.HashMap<String, Object>();
                column.put("name", resultSet.getString("COLUMN_NAME"));
                column.put("type", resultSet.getString("TYPE_NAME"));
                column.put("size", resultSet.getInt("COLUMN_SIZE"));
                column.put("nullable", resultSet.getString("IS_NULLABLE"));
                columns.add(column);
            }
            
            response.put("status", "UP");
            response.put("table", "students");
            response.put("columns", columns);
            response.put("count", columns.size());
            return ResponseEntity.ok(response);
        } catch (SQLException e) {
            response.put("status", "ERROR");
            response.put("error", e.getMessage());
            return ResponseEntity.status(500).body(response);
        }
    }

    @GetMapping("/students-sample")
    public ResponseEntity<Map<String, Object>> getStudentsSample() {
        Map<String, Object> response = new HashMap<>();
        
        try (Connection connection = dataSource.getConnection()) {
            var statement = connection.createStatement();
            var resultSet = statement.executeQuery("SELECT * FROM students LIMIT 3");
            
            var students = new java.util.ArrayList<Map<String, Object>>();
            var metaData = resultSet.getMetaData();
            var columnCount = metaData.getColumnCount();
            
            while (resultSet.next()) {
                var student = new java.util.HashMap<String, Object>();
                for (int i = 1; i <= columnCount; i++) {
                    var columnName = metaData.getColumnName(i);
                    var value = resultSet.getObject(i);
                    student.put(columnName, value);
                }
                students.add(student);
            }
            
            response.put("status", "UP");
            response.put("table", "students");
            response.put("sample_data", students);
            response.put("count", students.size());
            return ResponseEntity.ok(response);
        } catch (SQLException e) {
            response.put("status", "ERROR");
            response.put("error", e.getMessage());
            return ResponseEntity.status(500).body(response);
        }
    }

    @GetMapping("/table-counts")
    public ResponseEntity<Map<String, Object>> getTableCounts() {
        Map<String, Object> response = new HashMap<>();
        
        try (Connection connection = dataSource.getConnection()) {
            var statement = connection.createStatement();
            var counts = new java.util.HashMap<String, Long>();
            
            String[] tables = {"students", "attendances", "class_sessions", "emotion_records", "system_configurations", "system_logs"};
            
            for (String table : tables) {
                try {
                    var resultSet = statement.executeQuery("SELECT COUNT(*) FROM " + table);
                    if (resultSet.next()) {
                        counts.put(table, resultSet.getLong(1));
                    }
                } catch (SQLException e) {
                    counts.put(table, -1L); // Error
                }
            }
            
            response.put("status", "UP");
            response.put("table_counts", counts);
            return ResponseEntity.ok(response);
        } catch (SQLException e) {
            response.put("status", "ERROR");
            response.put("error", e.getMessage());
            return ResponseEntity.status(500).body(response);
        }
    }
}
