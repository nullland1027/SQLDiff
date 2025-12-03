# SQL Diff 使用说明

## 1. 还原镜像
```bash
docker load -i sql_diff.tar
```

## 2. 启动镜像为容器，并指定通信端口
```bash
docker run -d -p 8501:8501 --name sql_diff sql_diff:0.0.1
```

## 3. 访问
在宿主机上访问 `http://<server_ip>:8501`