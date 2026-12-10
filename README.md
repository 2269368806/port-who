# port-who

端口被占用时，Windows 只说地址已经在使用。这个脚本告诉你是哪个进程。

```powershell
python port_who.py
python port_who.py 8080
```

不带参数列出正在监听的端口。带一个端口号就只看那一个。

只查询。不结束进程，不改防火墙。

## 许可

MIT
