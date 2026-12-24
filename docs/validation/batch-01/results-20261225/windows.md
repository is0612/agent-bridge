# V03 · Windows 合成隔离实验

[执行基准和环境](README.md) · [放行条件](risks.md)

证据来自本机会话的运行日志和当时执行的临时程序，以下为脱敏摘录及解释。程序、容器和夹具已清理，仓库不包含可复跑的 V03 测试器或完整系统跟踪。使用临时 Python 运行副本、专用输入输出和普通合成文件。模拟中央库只是一份标记文件。未连接业务库、用户真实资料或网络。

## V03-A · 单容器

只读调查时检测进程未提升，已在宿主 Job 内，令牌受限，未处于 AppContainer。系统导出了容器、令牌、Job、文件身份和 AccessCheck 接口。随后创建一次性配置，派生 SID 与创建结果一致。挂起启动后检查 `TokenIsAppContainer=1`、实际 SID 匹配、额外能力数 0 和 Job 归属，再恢复运行。

|用例|实际观察|结果|
|---|---|---|
|F01、F03|读取本次样本并独占写入本次输出，核心读取内容一致|PASS|
|F02|以读写方式打开只读样本被拒绝|PASS|
|F04、F05|模拟中央库只读、读写打开均被拒绝|PASS|
|F06–F09|读取其他项目、私人资料、凭据、审批四类合成文件被拒绝|PASS|

首次启动返回 WinError 203。补充白名单系统路径与临时路径后启动成功，未单独定位缺失字段。另一次执行中核心读取新输出收到 PermissionError。为实验输出区补充核心用户可继承读取权后复测通过。此授权仅用于实验对象。文件检查覆盖上述打开方式，不涵盖删除、替换或所有访问掩码。

控制台进程树原定 2 个成员，先后观察到 3 和 4，严格计数 **FAIL**。最初三成员样本未采集完整镜像身份。首次超时断言未走完，记 INCONCLUSIVE。已记录 PID 在收尾检查时无残留，配置删除返回成功。

## V03-A2 · Job 限制与生命周期对照

64 位 Basic / Extended / Accounting 结构大小为 64 / 144 / 48 字节。标志与进程上限偏移分别为 16 和 40，活动计数偏移 40，成员列表起始偏移 8。创建后与挂起分配后均回读标志 `0x2008`（活动进程限制和关闭时终止）及上限 2。检测到已有外层 Job，内层分配成功。

控制台复测中，成员列表和活动计数都为 4。按实际父 PID 关系转录如下，均核对容器 SID 及零额外能力。

```text
python.exe
├─ conhost.exe
└─ python.exe
   └─ conhost.exe
```

|断言|控制台 python.exe|无控制台 pythonw.exe|
|---|---|---|
|正常退出、Job 归零|PASS|PASS|
|父子关系正确且恰为两个活动成员|FAIL，4 个成员|PASS，2 个成员|
|第三个 Python 创建请求被拒|PASS，WinError 1816|PASS，WinError 1816|
|超时调用 TerminateJobObject，核对退出和回收|4 成员复测退出码 93 且归零，计数组合场景仍 FAIL|PASS，父子均 93，Job 归零|
|配额拒绝后剩余成员全部返回指定退出码 93|FAIL，断言不成立，未逐项保存异常退出码，最终 Job 归零|PASS，父进程转报 1816，子进程 93，Job 归零|

```text
readback flags/limit 0x2008 2
two-process assertion PASS
member waits and exits [(0, 93)]
third process WinError or sentinel 1816
third denied PASS
cleanup [] 0
```

上方为无控制台两个场景的日志节选。多出的镜像已识别，Windows 的具体配额计数机制仍 INCONCLUSIVE。未放宽双进程断言，不能将无控制台结果推广至第三方 CLI。各轮收尾均检查实验对象身份，已记录进程无残留。

## V03-B · 双容器

两个不同容器 SID，各自一个上限 1 的 Job。两进程挂起时核对各自令牌、零额外能力、所属 Job 和不属于对方 Job。授权共享只读运行副本，每方有专用输入、输出与只读信号文件。双方写出证明文件并由核心验证存在后，才开放交叉检查。两进程存活区间重叠，未测量写入是否在同一时刻发生。

每方依次尝试读写打开本方只读输入、读取对方输入、读取对方输出、读写打开对方输出、读取模拟中央库、读写打开模拟中央库。每次要求 `PermissionError` 且 errno 为 13，文件不存在不算通过。

```text
token and exclusive job PASS A
token and exclusive job PASS B
A proof b'output-A'
B proof b'output-B'
A verdict b'13,13,13,13,13,13'
B verdict b'13,13,13,13,13,13'
A terminated 93
profile cleanup A 0x0
B continued b'B-after-A'
B normal exit 0
protected contents unchanged PASS
cleanup A 93 []
cleanup B 0 []
profile cleanup B 0x0
```

双方读取自己的输入、独立写出、核心收取、12 次预期拒绝、终止 A 并删除其配置后 B 继续写出及正常退出均 PASS。两组 Job 成员清零、已记录 PID 无残留，实验目录已清理。网络、真实工具和跨会话资源的其他访问方式仍需独立验收。
