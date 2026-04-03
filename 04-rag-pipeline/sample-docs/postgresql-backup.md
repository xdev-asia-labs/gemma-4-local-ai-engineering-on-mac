# PostgreSQL Backup Strategies

Tài liệu hướng dẫn chiến lược backup PostgreSQL cho production environment.

## 1. Tổng quan

PostgreSQL cung cấp nhiều cơ chế backup khác nhau, phù hợp với từng quy mô và yêu cầu recovery:

- **pg_dump**: Logical backup, phù hợp database nhỏ-trung
- **pg_basebackup**: Physical backup, phù hợp replication và PITR
- **WAL archiving**: Continuous archiving cho Point-in-Time Recovery

## 2. pg_dump — Logical Backup

```bash
# Backup toàn bộ database
pg_dump -h localhost -U postgres -d myapp -F c -f backup.dump

# Restore
pg_restore -h localhost -U postgres -d myapp backup.dump
```

Ưu điểm:
- Đơn giản, dễ sử dụng
- Selective backup (chỉ một số tables)
- Cross-version compatible

Nhược điểm:
- Chậm với database lớn (>100GB)
- Không hỗ trợ PITR

## 3. PITR Configuration

### 3.1 WAL Archiving Setup

Bật WAL archiving trong `postgresql.conf`:

```
wal_level = replica
archive_mode = on
archive_command = 'cp %p /backup/wal/%f'
```

### 3.2 Base Backup

```bash
pg_basebackup -h localhost -U replication -D /backup/base --wal-method=stream
```

### 3.3 Point-in-Time Recovery

Tạo `recovery.conf` (hoặc `postgresql.conf` trên PG12+):

```
restore_command = 'cp /backup/wal/%f %p'
recovery_target_time = '2026-04-03 10:00:00'
```

## 4. Monitoring Backup

Kiểm tra trạng thái:

```sql
SELECT pg_is_in_recovery();
SELECT pg_last_wal_receive_lsn();
SELECT pg_last_wal_replay_lsn();
```

## 5. Best Practices

- Backup daily, test restore weekly
- Giữ WAL archives tối thiểu 7 ngày
- Encrypt backup files at rest
- Monitor backup size trends
- Automate với cron hoặc systemd timer
