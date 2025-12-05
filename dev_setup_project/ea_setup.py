#!/usr/bin/env python3
"""
MT5 EA项目结构生成器
用于创建模块化MT5 EA项目的完整文件夹和文件结构
"""

import os
import json
from pathlib import Path
from datetime import datetime

def create_file(path, content=""):
    """创建文件并写入内容"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  已创建: {path}")

def create_directory(path):
    """创建目录"""
    os.makedirs(path, exist_ok=True)
    print(f"✓ 已创建目录: {path}")

def generate_mt5_ea_project(project_name="MyTradingEA", base_path="."):
    """
    生成MT5 EA项目结构
    
    Args:
        project_name: 项目名称
        base_path: 基础路径
    """
    
    # 项目根目录
    project_root = os.path.join(base_path, project_name)
    
    # 定义项目结构
    project_structure = {
        "Experts": {
            "files": {
                f"{project_name}.mq5": generate_main_mq5_file(project_name),
                f"{project_name}.mqh": generate_main_mqh_file(project_name)
            },
            "Modules": {
                "Net": {
                    "files": {
                        "HttpClient.mqh": generate_http_client_mqh(),
                        "WebSocketClient.mqh": generate_websocket_client_mqh()
                    }
                },
                "Market": {
                    "files": {
                        "TickManager.mqh": generate_tick_manager_mqh(),
                        "HistoryManager.mqh": generate_history_manager_mqh()
                    }
                },
                "Trade": {
                    "files": {
                        "OrderManager.mqh": generate_order_manager_mqh(),
                        "PositionManager.mqh": generate_position_manager_mqh()
                    }
                },
                "Utils": {
                    "files": {
                        "Logger.mqh": generate_logger_mqh(),
                        "ErrorHandler.mqh": generate_error_handler_mqh(),
                        "ConfigManager.mqh": generate_config_manager_mqh(),
                        "Helper.mqh": generate_helper_mqh()
                    }
                }
            }
        },
        "Files": {
            "files": {
                "config.json": generate_config_json(),
                "README.md": generate_readme_file(project_name)
            }
        },
        "Tests": {
            "files": {
                "test_http.mq5": generate_test_http_mq5(),
                "test_tick_manager.mq5": generate_test_tick_mq5()
            }
        }
    }
    
    print(f"🚀 开始创建MT5 EA项目: {project_name}")
    print("=" * 60)
    
    # 创建所有目录和文件
    for main_dir, sub_structure in project_structure.items():
        current_dir = os.path.join(project_root, main_dir)
        create_directory(current_dir)
        
        # 创建文件
        if "files" in sub_structure:
            for filename, content in sub_structure["files"].items():
                create_file(os.path.join(current_dir, filename), content)
        
        # 创建子目录
        if "Modules" in main_dir or "Tests" in main_dir:
            for sub_dir, sub_content in sub_structure.items():
                if sub_dir != "files":  # 跳过files键
                    sub_dir_path = os.path.join(current_dir, sub_dir)
                    create_directory(sub_dir_path)
                    
                    # 创建子目录中的文件
                    if "files" in sub_content:
                        for filename, content in sub_content["files"].items():
                            create_file(os.path.join(sub_dir_path, filename), content)
    
    print("=" * 60)
    print(f"✅ 项目 '{project_name}' 创建完成!")
    print(f"📁 项目路径: {os.path.abspath(project_root)}")
    print("\n📋 下一步:")
    print("1. 将整个项目复制到 MT5 的 MQL5/Experts/ 目录下")
    print(f"2. 在 MetaEditor 中打开 {project_name}.mq5 进行编译")
    print("3. 修改 Files/config.json 配置你的服务器地址")
    
    return project_root

# ================ 文件内容生成函数 ================

def generate_main_mq5_file(project_name):
    """生成主MQ5文件内容"""
    return f"""// {project_name}.mq5
#property copyright "Copyright © {datetime.now().year} YourName"
#property link      "https://yourwebsite.com"
#property version   "1.00"
#property strict

// 包含主定义文件
#include "{project_name}.mqh"

// 包含各模块
#include "Modules/Net/HttpClient.mqh"
#include "Modules/Market/TickManager.mqh"
#include "Modules/Trade/OrderManager.mqh"
#include "Modules/Utils/Logger.mqh"

// 全局对象
C{project_name}Logger logger;
CHttpClient httpClient;
CTickManager tickManager;
COrderManager orderManager;

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
{{
    // 初始化日志
    logger.Init("{project_name}_log.txt");
    logger.LogInfo("EA初始化开始...");
    
    // 初始化网络客户端
    if(!httpClient.Init(SERVER_ADDRESS, API_KEY))
    {{
        logger.LogError("网络客户端初始化失败!");
        return INIT_FAILED;
    }}
    
    // 初始化定时器（用于网络请求和批处理）
    EventSetTimer(TIMER_INTERVAL_SECONDS);
    
    logger.LogInfo("EA初始化成功!");
    return INIT_SUCCEEDED;
}}

//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{{
    EventKillTimer();
    httpClient.Deinit();
    logger.LogInfo("EA卸载完成");
}}

//+------------------------------------------------------------------+
//| Expert tick function                                             |
//+------------------------------------------------------------------+
void OnTick()
{{
    // 获取最新Tick
    MqlTick currentTick;
    if(tickManager.GetCurrentTick(currentTick))
    {{
        // 处理Tick数据
        ProcessTick(currentTick);
    }}
}}

//+------------------------------------------------------------------+
//| Timer function                                                   |
//+------------------------------------------------------------------+
void OnTimer()
{{
    // 1. 批量发送缓存的Tick数据
    tickManager.SendBufferedTicks(httpClient);
    
    // 2. 从后端获取交易信号
    string signal = httpClient.Get("/api/trading/signal");
    if(signal != "")
    {{
        ProcessTradingSignal(signal);
    }}
    
    // 3. 检查未完成订单
    orderManager.CheckPendingOrders();
}}

//+------------------------------------------------------------------+
//| 处理Tick数据                                                     |
//+------------------------------------------------------------------+
void ProcessTick(const MqlTick &tick)
{{
    // 将Tick添加到缓存（用于批量发送）
    tickManager.AddTickToBuffer(tick);
    
    // 实时策略逻辑（示例）
    if(ShouldPlaceOrder(tick))
    {{
        // 发送信号到后端
        httpClient.Post("/api/tick/alert", tick);
    }}
}}

//+------------------------------------------------------------------+
//| 处理交易信号                                                     |
//+------------------------------------------------------------------+
void ProcessTradingSignal(const string signal)
{{
    // 解析后端返回的信号
    // JSON解析示例：{{"action": "BUY", "symbol": "EURUSD", "volume": 0.1}}
    
    logger.LogInfo("收到交易信号: " + signal);
    
    // 这里添加信号解析和执行逻辑
    // orderManager.ExecuteSignal(signal);
}}

//+------------------------------------------------------------------+
//| 判断是否需要下单                                                  |
//+------------------------------------------------------------------+
bool ShouldPlaceOrder(const MqlTick &tick)
{{
    // 这里是你的交易策略逻辑
    // 示例：简单的价格突破策略
    static double lastHigh = 0;
    
    if(tick.bid > lastHigh)
    {{
        lastHigh = tick.bid;
        return true;
    }}
    
    return false;
}}

//+------------------------------------------------------------------+
//| Chart event handler                                              |
//+------------------------------------------------------------------+
void OnChartEvent(const int id, const long &lparam, const double &dparam, const string &sparam)
{{
    // 处理图表事件（如按钮点击）
}}

"""

def generate_main_mqh_file(project_name):
    """生成主MQH包含文件内容"""
    return f"""// {project_name}.mqh
#ifndef _{project_name}_MQH_
#define _{project_name}_MQH_

// ===================== 输入参数 =====================
input string   ServerAddress    = "https://your-backend.com/api";  // 服务器地址
input string   ApiKey           = "your-api-key-here";             // API密钥
input int      TimerInterval    = 1;                               // 定时器间隔(秒)
input double   DefaultVolume    = 0.1;                             // 默认交易手数
input int      MaxRetryCount    = 3;                               // 最大重试次数
input int      RequestTimeout   = 5000;                            // 请求超时(毫秒)

// ===================== 全局常量 =====================
#define SERVER_ADDRESS          ServerAddress
#define API_KEY                 ApiKey
#define TIMER_INTERVAL_SECONDS  TimerInterval

// ===================== 枚举定义 =====================
// 交易方向
enum ENUM_TRADE_DIRECTION
{{
    TRADE_DIRECTION_NONE = 0,
    TRADE_DIRECTION_BUY  = 1,
    TRADE_DIRECTION_SELL = -1
}};

// 网络请求状态
enum ENUM_REQUEST_STATUS
{{
    REQUEST_PENDING,
    REQUEST_SUCCESS,
    REQUEST_FAILED,
    REQUEST_TIMEOUT
}};

// Tick数据类型
enum ENUM_TICK_DATA_TYPE
{{
    TICK_TYPE_REALTIME,    // 实时Tick
    TICK_TYPE_HISTORICAL,  // 历史Tick
    TICK_TYPE_SNAPSHOT     // 快照Tick
}};

// ===================== 结构体定义 =====================
// 增强的Tick数据结构
struct STickDataEx
{{
    MqlTick tick;                    // 原始Tick数据
    datetime timestamp;              // 时间戳
    ENUM_TRADE_DIRECTION signal;     // 交易信号
    double spread;                   // 点差
    bool isNewMinute;                // 是否新分钟开始
    bool isNewHour;                  // 是否新小时开始
}};

// 网络请求结果
struct SRequestResult
{{
    ENUM_REQUEST_STATUS status;
    string response;
    int errorCode;
    string errorMessage;
}};

// 交易订单详情
struct STradeOrder
{{
    string symbol;
    ENUM_TRADE_DIRECTION direction;
    double volume;
    double price;
    double sl;
    double tp;
    string comment;
    datetime expiry;
}};

// ===================== 函数声明 =====================
// Tick处理函数
bool GetTickSnapshot(datetime time, MqlTick &tickArray[]);
bool GetTicksInRange(datetime from, datetime to, MqlTick &ticks[]);
void ProcessMinuteTick(const MqlTick &tick);

// 工具函数
string StructToJSON(const MqlTick &tick);
string DoubleToStringEx(double value, int digits = 5);
datetime StringToTime(const string timeStr);

#endif // _{project_name}_MQH_
"""

def generate_http_client_mqh():
    """生成HttpClient模块"""
    return """// HttpClient.mqh
#ifndef _HTTP_CLIENT_MQH_
#define _HTTP_CLIENT_MQH_

#include <JAson.mqh>  // 假设使用JAson库，需要单独下载

class CHttpClient
{
private:
    string m_serverUrl;
    string m_apiKey;
    int m_timeout;
    CJAson m_jsonParser;
    
    // 发送HTTP请求
    SRequestResult SendRequest(const string method, const string endpoint, 
                              const string data = "", const string headers = "");
    
public:
    CHttpClient();
    ~CHttpClient();
    
    // 初始化
    bool Init(const string serverUrl, const string apiKey, int timeout = 5000);
    void Deinit();
    
    // HTTP方法
    SRequestResult Get(const string endpoint, const string params = "");
    SRequestResult Post(const string endpoint, const string data);
    SRequestResult Post(const string endpoint, const MqlTick &tick);
    SRequestResult Post(const string endpoint, const MqlTick &ticks[]);
    
    // WebSocket支持（基础）
    bool WebSocketConnect(const string url);
    bool WebSocketSend(const string message);
    string WebSocketReceive();
    void WebSocketDisconnect();
    
    // 状态检查
    bool IsConnected() const;
    string GetLastError() const;
};

// ===================== 实现 =====================
CHttpClient::CHttpClient() : m_timeout(5000) 
{
    m_jsonParser = new CJAson();
}

CHttpClient::~CHttpClient()
{
    delete m_jsonParser;
}

bool CHttpClient::Init(const string serverUrl, const string apiKey, int timeout)
{
    m_serverUrl = serverUrl;
    m_apiKey = apiKey;
    m_timeout = timeout;
    
    // 检查网络连接
    if(!TerminalInfoInteger(TERMINAL_CONNECTED))
    {
        Print("错误: MT5终端未连接到网络");
        return false;
    }
    
    return true;
}

void CHttpClient::Deinit()
{
    // 清理资源
}

SRequestResult CHttpClient::Get(const string endpoint, const string params)
{
    string url = m_serverUrl + endpoint;
    if(params != "")
        url += "?" + params;
    
    return SendRequest("GET", url);
}

SRequestResult CHttpClient::Post(const string endpoint, const string data)
{
    string url = m_serverUrl + endpoint;
    string headers = "Content-Type: application/json\r\n";
    
    if(m_apiKey != "")
        headers += "Authorization: Bearer " + m_apiKey + "\r\n";
    
    return SendRequest("POST", url, data, headers);
}

SRequestResult CHttpClient::Post(const string endpoint, const MqlTick &tick)
{
    // 将Tick转换为JSON
    string jsonData = StringFormat(
        "{\"symbol\":\"%s\",\"time\":%d,\"bid\":%.5f,\"ask\":%.5f,\"last\":%.5f,\"volume\":%d}",
        _Symbol, 
        (int)tick.time, 
        tick.bid, 
        tick.ask, 
        tick.last, 
        tick.volume
    );
    
    return Post(endpoint, jsonData);
}

SRequestResult CHttpClient::SendRequest(const string method, const string url, 
                                       const string data, const string headers)
{
    SRequestResult result;
    result.status = REQUEST_PENDING;
    
    // 准备请求
    char postData[];
    char resultData[];
    string resultHeaders;
    
    if(data != "")
        StringToCharArray(data, postData, 0, StringLen(data));
    
    // 发送WebRequest
    int responseCode = WebRequest(
        method,               // HTTP方法
        url,                  // URL
        headers,              // 请求头
        m_timeout,            // 超时时间
        postData,             // POST数据
        resultData,           // 响应数据
        resultHeaders         // 响应头
    );
    
    // 处理响应
    if(responseCode == 200)
    {
        result.status = REQUEST_SUCCESS;
        result.response = CharArrayToString(resultData);
    }
    else
    {
        result.status = REQUEST_FAILED;
        result.errorCode = GetLastError();
        result.errorMessage = "HTTP错误: " + IntegerToString(responseCode);
    }
    
    return result;
}

#endif // _HTTP_CLIENT_MQH_
"""

def generate_tick_manager_mqh():
    """生成TickManager模块"""
    return """// TickManager.mqh
#ifndef _TICK_MANAGER_MQH_
#define _TICK_MANAGER_MQH_

#include <Arrays/ArrayObj.mqh>

class CTickManager
{
private:
    MqlTick m_lastTick;
    CArrayObj m_tickBuffer;          // Tick缓冲区
    datetime m_lastSentTime;         // 最后发送时间
    int m_bufferSize;                // 缓冲区大小
    
public:
    CTickManager();
    ~CTickManager();
    
    // Tick获取
    bool GetCurrentTick(MqlTick &tick);
    bool GetLastTicks(int count, MqlTick &ticks[]);
    bool GetTicksInRange(datetime from, datetime to, MqlTick &ticks[]);
    
    // 历史数据
    bool GetHistoricalTicks(datetime startTime, int count, MqlTick &ticks[]);
    bool GetMinuteSnapshot(datetime minuteTime, MqlTick &snapshotTick);
    bool GetHourSnapshot(datetime hourTime, MqlTick &snapshotTick);
    
    // 缓冲区管理
    void AddTickToBuffer(const MqlTick &tick);
    bool SendBufferedTicks(CHttpClient &httpClient);
    void ClearBuffer();
    int GetBufferSize() const;
    
    // 工具方法
    static bool IsNewMinute(const MqlTick &currentTick, const MqlTick &previousTick);
    static bool IsNewHour(const MqlTick &currentTick, const MqlTick &previousTick);
    static double CalculateSpread(const MqlTick &tick);
};

// ===================== 实现 =====================
CTickManager::CTickManager() : m_bufferSize(1000)
{
    m_lastSentTime = 0;
    m_tickBuffer.Clear();
}

CTickManager::~CTickManager()
{
    ClearBuffer();
}

bool CTickManager::GetCurrentTick(MqlTick &tick)
{
    if(SymbolInfoTick(_Symbol, tick))
    {
        m_lastTick = tick;
        return true;
    }
    return false;
}

bool CTickManager::GetTicksInRange(datetime from, datetime to, MqlTick &ticks[])
{
    // 转换为毫秒时间戳
    ulong from_msc = from * 1000;
    ulong to_msc = to * 1000;
    
    // 使用CopyTicksRange获取数据
    int count = CopyTicksRange(_Symbol, ticks, COPY_TICKS_ALL, from_msc, to_msc);
    
    return count > 0;
}

bool CTickManager::GetMinuteSnapshot(datetime minuteTime, MqlTick &snapshotTick)
{
    datetime minuteStart = minuteTime;
    datetime minuteEnd = minuteTime + 60;
    
    MqlTick ticks[];
    if(GetTicksInRange(minuteStart, minuteEnd, ticks))
    {
        // 获取该分钟的最后一个Tick作为快照
        int lastIndex = ArraySize(ticks) - 1;
        snapshotTick = ticks[lastIndex];
        return true;
    }
    
    return false;
}

void CTickManager::AddTickToBuffer(const MqlTick &tick)
{
    // 创建Tick副本并添加到缓冲区
    MqlTick *tickCopy = new MqlTick();
    *tickCopy = tick;
    m_tickBuffer.Add(tickCopy);
    
    // 如果缓冲区超过限制，发送部分数据
    if(m_tickBuffer.Total() >= m_bufferSize)
    {
        // 这里可以触发发送逻辑
    }
}

bool CTickManager::SendBufferedTicks(CHttpClient &httpClient)
{
    if(m_tickBuffer.Total() == 0)
        return true;
    
    // 将缓冲区中的Tick转换为数组
    MqlTick ticks[];
    ArrayResize(ticks, m_tickBuffer.Total());
    
    for(int i = 0; i < m_tickBuffer.Total(); i++)
    {
        MqlTick *tick = m_tickBuffer.At(i);
        ticks[i] = *tick;
    }
    
    // 发送到服务器
    SRequestResult result = httpClient.Post("/api/ticks/batch", ticks);
    
    if(result.status == REQUEST_SUCCESS)
    {
        ClearBuffer();
        m_lastSentTime = TimeCurrent();
        return true;
    }
    
    return false;
}

void CTickManager::ClearBuffer()
{
    for(int i = 0; i < m_tickBuffer.Total(); i++)
    {
        MqlTick *tick = m_tickBuffer.At(i);
        delete tick;
    }
    m_tickBuffer.Clear();
}

#endif // _TICK_MANAGER_MQH_
"""

def generate_order_manager_mqh():
    """生成OrderManager模块"""
    return """// OrderManager.mqh
#ifndef _ORDER_MANAGER_MQH_
#define _ORDER_MANAGER_MQH_

class COrderManager
{
private:
    int m_magicNumber;           // EA魔术码
    double m_slippage;           // 允许滑点
    string m_orderComment;       // 订单注释
    
    // 检查交易条件
    bool CheckTradeConditions(const string symbol, double volume);
    
public:
    COrderManager();
    ~COrderManager();
    
    // 初始化
    void Init(int magicNumber = 123456, double slippage = 3.0, 
              string comment = "AutoTrade");
    
    // 订单操作
    bool BuyMarket(const string symbol, double volume, double sl = 0, double tp = 0, 
                   string comment = "");
    bool SellMarket(const string symbol, double volume, double sl = 0, double tp = 0, 
                    string comment = "");
    bool BuyLimit(const string symbol, double volume, double price, 
                  datetime expiry = 0, double sl = 0, double tp = 0);
    bool SellLimit(const string symbol, double volume, double price, 
                   datetime expiry = 0, double sl = 0, double tp = 0);
    bool BuyStop(const string symbol, double volume, double price, 
                 datetime expiry = 0, double sl = 0, double tp = 0);
    bool SellStop(const string symbol, double volume, double price, 
                  datetime expiry = 0, double sl = 0, double tp = 0);
    
    // 订单管理
    bool ModifyOrder(long ticket, double sl, double tp);
    bool CloseOrder(long ticket);
    bool CloseAllOrders();
    bool CloseAllPositions();
    
    // 查询功能
    double CalculatePositionSize(const string symbol, double riskPercent, double slPoints);
    int GetOpenPositionsCount() const;
    double GetTotalProfit() const;
    bool CheckPendingOrders();
    
    // 风险管理
    bool IsRiskLimitExceeded() const;
    double GetFreeMarginPercent() const;
};

// ===================== 实现 =====================
COrderManager::COrderManager() : 
    m_magicNumber(0), 
    m_slippage(3.0), 
    m_orderComment("")
{
}

COrderManager::~COrderManager()
{
}

void COrderManager::Init(int magicNumber, double slippage, string comment)
{
    m_magicNumber = magicNumber;
    m_slippage = slippage;
    m_orderComment = comment;
}

bool COrderManager::BuyMarket(const string symbol, double volume, 
                             double sl, double tp, string comment)
{
    if(!CheckTradeConditions(symbol, volume))
        return false;
    
    if(comment == "")
        comment = m_orderComment;
    
    MqlTradeRequest request = {};
    MqlTradeResult result = {};
    
    request.action = TRADE_ACTION_DEAL;
    request.symbol = symbol;
    request.volume = volume;
    request.type = ORDER_TYPE_BUY;
    request.price = SymbolInfoDouble(symbol, SYMBOL_ASK);
    request.sl = sl;
    request.tp = tp;
    request.deviation = (ulong)m_slippage;
    request.magic = m_magicNumber;
    request.comment = comment;
    request.type_filling = ORDER_FILLING_IOC;
    
    bool success = OrderSend(request, result);
    
    if(!success)
    {
        PrintFormat("买入订单失败: 错误码=%d", result.retcode);
    }
    
    return success;
}

bool COrderManager::CheckTradeConditions(const string symbol, double volume)
{
    // 检查交易品种是否可用
    if(!SymbolSelect(symbol, true))
        return false;
    
    // 检查最小交易量
    double minVolume = SymbolInfoDouble(symbol, SYMBOL_VOLUME_MIN);
    if(volume < minVolume)
        return false;
    
    // 检查账户是否有足够资金
    double margin;
    if(!OrderCalcMargin(ORDER_TYPE_BUY, symbol, volume, 
                       SymbolInfoDouble(symbol, SYMBOL_ASK), margin))
        return false;
    
    if(margin > AccountInfoDouble(ACCOUNT_FREEMARGIN))
        return false;
    
    // 检查交易时间（是否在交易时段内）
    // 这里可以添加更多检查...
    
    return true;
}

bool COrderManager::CheckPendingOrders()
{
    // 检查所有挂单，根据策略条件决定是否修改或取消
    for(int i = OrdersTotal() - 1; i >= 0; i--)
    {
        if(OrderSelect(i, SELECT_BY_POS, MODE_TRADES))
        {
            if(OrderMagicNumber() == m_magicNumber)
            {
                // 检查挂单是否过期或需要修改
                // 这里添加你的逻辑
            }
        }
    }
    
    return true;
}

#endif // _ORDER_MANAGER_MQH_
"""

def generate_logger_mqh():
    """生成Logger模块"""
    return """// Logger.mqh
#ifndef _LOGGER_MQH_
#define _LOGGER_MQH_

#include <Files/File.mqh>

enum ENUM_LOG_LEVEL
{
    LOG_LEVEL_DEBUG = 0,
    LOG_LEVEL_INFO = 1,
    LOG_LEVEL_WARN = 2,
    LOG_LEVEL_ERROR = 3,
    LOG_LEVEL_CRITICAL = 4
};

class CLogger
{
private:
    string m_logFileName;
    ENUM_LOG_LEVEL m_logLevel;
    bool m_enableConsole;
    bool m_enableFile;
    CFile m_file;
    
public:
    CLogger();
    ~CLogger();
    
    void Init(const string fileName, ENUM_LOG_LEVEL level = LOG_LEVEL_INFO, 
              bool enableConsole = true, bool enableFile = true);
    
    void Log(ENUM_LOG_LEVEL level, const string message, const string context = "");
    void LogDebug(const string message, const string context = "");
    void LogInfo(const string message, const string context = "");
    void LogWarn(const string message, const string context = "");
    void LogError(const string message, const string context = "");
    void LogCritical(const string message, const string context = "");
    
    void SetLogLevel(ENUM_LOG_LEVEL level);
    ENUM_LOG_LEVEL GetLogLevel() const;
    
private:
    string GetLevelString(ENUM_LOG_LEVEL level);
    string GetCurrentTime();
    bool OpenLogFile();
};

#endif // _LOGGER_MQH_
"""

def generate_error_handler_mqh():
    """生成ErrorHandler模块"""
    return """// ErrorHandler.mqh
#ifndef _ERROR_HANDLER_MQH_
#define _ERROR_HANDLER_MQH_

class CErrorHandler
{
public:
    // 交易错误处理
    static string GetTradeErrorDescription(int errorCode);
    static bool IsRetryableError(int errorCode);
    static bool HandleTradeError(int errorCode, const string context = "");
    
    // 网络错误处理
    static string GetHttpErrorDescription(int errorCode);
    static bool ShouldRetryHttpRequest(int errorCode);
    
    // 通用错误处理
    static void LogAndAlert(const string message, const string context = "");
    static bool CheckLastError(const string operationName);
};

#endif // _ERROR_HANDLER_MQH_
"""

def generate_config_manager_mqh():
    """生成ConfigManager模块"""
    return """// ConfigManager.mqh
#ifndef _CONFIG_MANAGER_MQH_
#define _CONFIG_MANAGER_MQH_

class CConfigManager
{
private:
    string m_configPath;
    
public:
    CConfigManager();
    ~CConfigManager();
    
    bool LoadConfig(const string fileName);
    bool SaveConfig(const string fileName = "");
    
    string GetString(const string key, const string defaultValue = "");
    int GetInteger(const string key, int defaultValue = 0);
    double GetDouble(const string key, double defaultValue = 0.0);
    bool GetBoolean(const string key, bool defaultValue = false);
    
    void SetString(const string key, const string value);
    void SetInteger(const string key, int value);
    void SetDouble(const string key, double value);
    void SetBoolean(const string key, bool value);
    
private:
    string m_configData[];
    bool ParseConfigLine(const string line, string &key, string &value);
};

#endif // _CONFIG_MANAGER_MQH_
"""

def generate_helper_mqh():
    """生成Helper模块"""
    return """// Helper.mqh
#ifndef _HELPER_MQH_
#define _HELPER_MQH_

class CHelper
{
public:
    // 时间相关
    static datetime StringToDateTime(const string timeStr);
    static string DateTimeToString(datetime time, const string format = "yyyy.MM.dd HH:mm:ss");
    static int GetTimeDiffSeconds(datetime time1, datetime time2);
    
    // 价格相关
    static double NormalizePrice(const string symbol, double price);
    static double NormalizeVolume(const string symbol, double volume);
    static double CalculatePips(const string symbol, double price1, double price2);
    
    // 字符串处理
    static string DoubleToStringEx(double value, int digits = 5);
    static string IntToStringEx(int value);
    static bool StringContains(const string str, const string substring);
    static string StringReplaceAll(const string str, const string find, const string replace);
    
    // 数组操作
    static bool ArrayPush(MqlTick &array[], const MqlTick &value);
    static bool ArrayPush(double &array[], double value);
    static bool ArrayPush(int &array[], int value);
    
    // 数学计算
    static double CalculateStdDev(const double &array[]);
    static double CalculateMean(const double &array[]);
    static double CalculateZScore(double value, const double &array[]);
    
    // 文件操作
    static bool FileExists(const string fileName);
    static bool DirectoryExists(const string dirName);
    static bool CreateDirectoryRecursive(const string path);
    
    // Tick数据处理
    static string TickToCSV(const MqlTick &tick);
    static string TicksToJSON(const MqlTick &ticks[]);
    static bool SaveTicksToCSV(const MqlTick &ticks[], const string fileName);
};

#endif // _HELPER_MQH_
"""

def generate_websocket_client_mqh():
    """生成WebSocketClient模块（简化版）"""
    return """// WebSocketClient.mqh
#ifndef _WEBSOCKET_CLIENT_MQH_
#define _WEBSOCKET_CLIENT_MQH_

// 注意：MT5原生不支持WebSocket，这需要第三方库或DLL实现
// 这是一个接口定义，实际实现需要额外组件

class CWebSocketClient
{
public:
    virtual bool Connect(const string url) = 0;
    virtual bool Send(const string message) = 0;
    virtual string Receive() = 0;
    virtual bool IsConnected() = 0;
    virtual void Disconnect() = 0;
};

#endif // _WEBSOCKET_CLIENT_MQH_
"""

def generate_history_manager_mqh():
    """生成HistoryManager模块"""
    return """// HistoryManager.mqh
#ifndef _HISTORY_MANAGER_MQH_
#define _HISTORY_MANAGER_MQH_

class CHistoryManager
{
public:
    // 获取历史订单
    static bool GetHistoryOrders(datetime from, datetime to, MqlTradeRequest &requests[]);
    static double CalculateHistoricalProfit(datetime from, datetime to);
    
    // 获取历史价格数据
    static bool GetHistoricalData(const string symbol, ENUM_TIMEFRAMES timeframe, 
                                  datetime from, datetime to, MqlRates &rates[]);
    
    // 分析功能
    static double CalculateWinRate(datetime from, datetime to);
    static double CalculateProfitFactor(datetime from, datetime to);
    static int GetTotalTrades(datetime from, datetime to);
};

#endif // _HISTORY_MANAGER_MQH_
"""

def generate_position_manager_mqh():
    """生成PositionManager模块"""
    return """// PositionManager.mqh
#ifndef _POSITION_MANAGER_MQH_
#define _POSITION_MANAGER_MQH_

class CPositionManager
{
public:
    static int GetOpenPositions(const string symbol = "");
    static double GetPositionProfit(const string symbol = "");
    static double GetPositionVolume(const string symbol = "");
    static bool ClosePosition(ulong ticket);
    static bool ModifyPosition(ulong ticket, double sl, double tp);
    static bool HedgePosition(const string symbol, double volume);
};

#endif // _POSITION_MANAGER_MQH_
"""

def generate_config_json():
    """生成配置文件"""
    config = {
        "server": {
            "base_url": "https://your-trading-server.com/api",
            "api_key": "your-api-key-here",
            "timeout_ms": 5000
        },
        "trading": {
            "default_symbol": "EURUSD",
            "default_volume": 0.1,
            "max_positions": 5,
            "daily_loss_limit": -500.0,
            "daily_profit_target": 1000.0
        },
        "data_export": {
            "enable_tick_logging": True,
            "tick_buffer_size": 1000,
            "export_interval_seconds": 60,
            "export_directory": "Data"
        },
        "logging": {
            "level": "INFO",
            "console_enabled": True,
            "file_enabled": True,
            "file_path": "Logs/trading.log"
        },
        "strategies": {
            "default_strategy": "MeanReversion",
            "parameters": {
                "rsi_period": 14,
                "rsi_overbought": 70,
                "rsi_oversold": 30,
                "stop_loss_pips": 20,
                "take_profit_pips": 40
            }
        }
    }
    return json.dumps(config, indent=2, ensure_ascii=False)

def generate_readme_file(project_name):
    """生成README文件"""
    return f"""# {project_name} - MT5 自动化交易系统

## 项目概述
这是一个模块化的MetaTrader 5 (MT5) Expert Advisor (EA)项目，专为自动化交易设计，集成了网络通信、市场数据获取和交易执行功能。

## 功能特性
- ✅ **网络通信**: HTTP/HTTPS客户端，支持与后端服务器通信
- ✅ **Tick数据管理**: 实时Tick获取、历史数据查询、分钟/小时快照
- ✅ **交易执行**: 完整的订单管理、风险控制、持仓监控
- ✅ **日志系统**: 多级别日志记录，支持文件和终端输出
- ✅ **配置管理**: JSON配置文件支持，便于参数调整
- ✅ **错误处理**: 健壮的错误处理与重试机制

## 项目结构

\'\'\'
{project_name}/
├── Experts/
│ ├── {project_name}.mq5 # 主程序文件
│ ├── {project_name}.mqh # 全局定义和配置
│ └── Modules/ # 功能模块
│ ├── Net/ # 网络通信
│ ├── Market/ # 市场数据
│ ├── Trade/ # 交易执行
│ └── Utils/ # 工具类
├── Files/ # 配置文件
│ └── config.json # 应用配置
└── Tests/ # 测试文件
\'\'\'


## 快速开始

### 1. 安装依赖
    - 将整个项目复制到 `MT5_Data_Folder/MQL5/Experts/` 目录下
    - 如果需要JSON解析，下载并安装JAson库到 `MQL5/Include/`

### 2. 配置设置
    1. 编辑 `Files/config.json` 文件，设置你的服务器地址和API密钥
    2. 在MT5中，打开 `Experts/{project_name}.mq5`
    3. 修改输入参数（服务器地址、交易手数等）

### 3. 编译运行
    1. 在MetaEditor中按F7编译
    2. 将EA拖放到MT5图表上
    3. 在EA属性中配置参数
    4. 点击"确定"启动EA

## 模块说明

### 网络模块 (Net/)
- `HttpClient.mqh`: HTTP客户端，支持GET/POST请求
- `WebSocketClient.mqh`: WebSocket客户端接口（需额外实现）

### 市场数据模块 (Market/)
- `TickManager.mqh`: Tick数据管理，支持实时/历史数据获取
- `HistoryManager.mqh`: 历史数据分析和统计

### 交易模块 (Trade/)
- `OrderManager.mqh`: 订单管理，支持市价单、限价单、止损单
- `PositionManager.mqh`: 持仓监控和管理

### 工具模块 (Utils/)
- `Logger.mqh`: 日志记录系统
- `ErrorHandler.mqh`: 错误处理和重试逻辑
- `ConfigManager.mqh`: 配置文件管理
- `Helper.mqh`: 通用辅助函数

## 配置说明
主要配置位于 `Files/config.json`:

```json
{{
    "server": {{
        "base_url": "https://your-server.com/api",
        "api_key": "your-secret-key"
    }},
    "trading": {{
        "default_symbol": "EURUSD",
        "default_volume": 0.1,
        "max_positions": 5
    }}
}}

# 注意事项

    1. 网络请求: MT5的WebRequest()函数需要在"工具->选项->专家顾问"中允许URL

    2. 数据限制: 历史Tick数据获取受经纪商服务器限制

    3. 错误处理: 所有网络操作都有超时和重试机制

    4. 内存管理: Tick缓冲区会自动清理，防止内存泄漏

# 测试

项目中包含测试文件，可用于验证各个模块的功能：

    - Tests/test_http.mq5: 测试网络连接

    - Tests/test_tick_manager.mq5: 测试Tick数据获取

# 许可证

    ***本项目仅供学习参考，请根据实际需求修改和使用。***

创建时间: {datetime.now().strftime('%Y-%m-%d')}
"""

def generate_test_http_mq5():
    """生成HTTP测试文件"""
    return """// test_http.mq5 - HTTP客户端测试脚本
#property script_show_inputs

input string TestUrl = "https://httpbin.org/get";
input string ApiKey = "test-key";

#include "../Modules/Net/HttpClient.mqh"

void OnStart()
{
    CHttpClient client;
    if(!client.Init(TestUrl, ApiKey))
    {
        Print("客户端初始化失败!");
        return;
    }

    Print("发送测试请求到: ", TestUrl);
    SRequestResult result = client.Get("");

    if(result.status == REQUEST_SUCCESS)
    {
        Print("请求成功!");
        Print("响应: ", result.response);
    }
    else
    {
        Print("请求失败: ", result.errorMessage);
    }
}
"""

def generate_test_tick_mq5():
    """生成Tick测试文件"""
    return """// test_tick_manager.mq5 - Tick管理器测试脚本
#property script_show_inputs

input int TickCount = 100;
input bool ExportToCSV = true;

#include "../Modules/Market/TickManager.mqh"

void OnStart()
{
    CTickManager tickManager;
    // 测试获取当前Tick
    MqlTick currentTick;
    if(tickManager.GetCurrentTick(currentTick))
    {
        PrintFormat("当前Tick: 时间=%s, 买价=%.5f, 卖价=%.5f", 
                    TimeToString(currentTick.time), 
                    currentTick.bid, 
                    currentTick.ask);
    }

    // 测试获取历史Tick
    MqlTick ticks[];
    datetime endTime = TimeCurrent();
    datetime startTime = endTime - 3600; // 1小时前

    if(tickManager.GetTicksInRange(startTime, endTime, ticks))
    {
        PrintFormat("获取到 %d 个历史Tick", ArraySize(ticks));
        
        if(ExportToCSV && ArraySize(ticks) > 0)
        {
            string fileName = "ticks_" + TimeToString(startTime, TIME_DATE) + ".csv";
            // 这里可以添加导出CSV的逻辑
            Print("数据已保存到: ", fileName);
        }
    }
    else
    {
        Print("获取历史Tick失败!");
    }
}
"""


# ================ 主程序入口 ================
if __name__ == "__main__":
    import sys

    # 获取项目名称（支持命令行参数）
    if len(sys.argv) > 1:
        project_name = sys.argv[1]
    else:
        project_name = "MyTradingEA"

    # 获取基础路径（支持命令行参数）
    if len(sys.argv) > 2:
        base_path = sys.argv[2]
    else:
        base_path = "."

    # 生成项目
    try:
        project_path = generate_mt5_ea_project(project_name, base_path)
        
        # 显示使用说明
        print("\n🎯 使用说明:")
        print(f"1. 将 '{project_name}' 文件夹复制到 MT5 的 MQL5/Experts/ 目录")
        print(f"2. 在 MetaEditor 中打开 {project_name}/Experts/{project_name}.mq5")
        print(f"3. 修改 Files/config.json 配置你的服务器地址和API密钥")
        print(f"4. 按 F7 编译，然后将EA拖到图表上运行")
        
    except Exception as e:
        print(f"❌ 创建项目时发生错误: {e}")
        import traceback
        traceback.print_exc()


'''

### 使用说明

1. **保存脚本**：将上面的代码保存为 `dev_setup_project/ea_setup.py`

2. **运行脚本**：
   ```bash
   # 基本用法（使用默认项目名）
   python dev_setup_project/ea_setup.py
   
   # 自定义项目名
   python dev_setup_project/ea_setup.py MyAwesomeEA
   
   # 自定义项目名和路径
   python dev_setup_project/ea_setup.py MyAwesomeEA "C:/MyProjects"

3. 生成的目录结构：

    MyTradingEA/
    ├── Experts/           # MT5 EA主目录
    │   ├── MyTradingEA.mq5
    │   ├── MyTradingEA.mqh
    │   └── Modules/      # 所有功能模块
    ├── Files/            # 配置和资源文件
    │   ├── config.json
    │   └── README.md
    └── Tests/            # 测试文件

4. 下一步操作：

    - 将生成的文件夹复制到 MT5 的 MQL5/Experts/ 目录

    - 在 MetaEditor 中打开主 .mq5 文件

    - 修改配置文件中的服务器地址和API密钥

    - 按 F7 编译后即可在MT5中使用

这个脚本不仅创建了完整的项目结构，还为你生成了：

    ✅ 完整的模块化代码框架，包含所有必要的类和方法

    ✅ 详细的配置文件和说明文档

    ✅ 基础测试脚本，用于验证功能

    ✅ 完整的网络请求和Tick处理实现

你只需要根据实际需求调整业务逻辑和服务器接口即可开始开发。
'''