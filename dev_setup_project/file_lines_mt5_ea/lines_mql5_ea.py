def file_lines():
    # MQL5 EA代码示例
    lines = """// MT5 EA WebSocket客户端
#property copyright "Quant Trading EA"
#property version   "1.00"
#property strict

// 输入参数
input string   ServerURL    = "ws://your-server-ip:8000";  // 服务器地址
input string   EA_ID        = "EA_001";                    // EA唯一ID
input int      AccountID    = 123456;                      // 账户ID
input string   SymbolList   = "EURUSD,GBPUSD,USDJPY";      // 监控品种
input ENUM_TIMEFRAMES TimeFrame = PERIOD_M5;               // 时间帧

// 全局变量
string ws_url;
int ws_handle = INVALID_HANDLE;
bool connected = false;
string session_id;
datetime last_request_time;
int heartbeat_interval = 30;
datetime next_heartbeat;

//+------------------------------------------------------------------+
//| EA初始化函数                                                     |
//+------------------------------------------------------------------+
int OnInit()
{
    // 构建WebSocket URL
    ws_url = StringFormat("%s/ws/ea/%s", ServerURL, EA_ID);
    
    // 初始化连接
    if(!InitWebSocket())
    {
        Print("WebSocket初始化失败");
        return INIT_FAILED;
    }
    
    // 发送握手请求
    if(!SendHandshake())
    {
        Print("握手失败");
        return INIT_FAILED;
    }
    
    // 设置定时器
    EventSetMillisecondTimer(1000);  // 1秒检查一次
    
    return INIT_SUCCEEDED;
}

//+------------------------------------------------------------------+
//| EA去初始化函数                                                   |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
    // 关闭WebSocket连接
    if(ws_handle != INVALID_HANDLE)
    {
        WebSocketClose(ws_handle);
    }
    
    // 移除定时器
    EventKillTimer();
}

//+------------------------------------------------------------------+
//| 定时器事件处理                                                   |
//+------------------------------------------------------------------+
void OnTimer()
{
    // 检查连接状态
    if(!connected)
    {
        if(!Reconnect())
        {
            return;
        }
    }
    
    // 发送心跳
    if(TimeCurrent() >= next_heartbeat)
    {
        SendHeartbeat();
        next_heartbeat = TimeCurrent() + heartbeat_interval;
    }
    
    // 检查是否需要请求参数或发送数据
    CheckTradingCycle();
}

//+------------------------------------------------------------------+
//| 初始化WebSocket连接                                              |
//+------------------------------------------------------------------+
bool InitWebSocket()
{
    ws_handle = WebSocketConnect(ws_url);
    if(ws_handle == INVALID_HANDLE)
    {
        Print("WebSocket连接失败: ", GetLastError());
        return false;
    }
    
    Print("WebSocket连接成功");
    return true;
}

//+------------------------------------------------------------------+
//| 重连                                                            |
//+------------------------------------------------------------------+
bool Reconnect()
{
    Print("尝试重新连接...");
    
    if(ws_handle != INVALID_HANDLE)
    {
        WebSocketClose(ws_handle);
    }
    
    ws_handle = WebSocketConnect(ws_url);
    if(ws_handle == INVALID_HANDLE)
    {
        return false;
    }
    
    // 重新握手
    if(!SendHandshake())
    {
        return false;
    }
    
    connected = true;
    Print("重新连接成功");
    return true;
}

//+------------------------------------------------------------------+
//| 发送握手请求                                                     |
//+------------------------------------------------------------------+
bool SendHandshake()
{
    string request_id = GenerateRequestID();
    
    string json_request = StringFormat(
        "{\"request_id\":\"%s\",\"ea_id\":\"%s\",\"account_id\":%d,\"action\":\"HANDSHAKE\",\"timestamp\":\"%s\"}",
        request_id,
        EA_ID,
        AccountID,
        TimeToString(TimeCurrent(), TIME_DATE|TIME_SECONDS)
    );
    
    if(!WebSocketSend(ws_handle, json_request))
    {
        Print("发送握手请求失败");
        return false;
    }
    
    // 接收响应
    string response = WebSocketReceive(ws_handle, 5000);
    if(response == "")
    {
        Print("握手响应超时");
        return false;
    }
    
    // 解析响应
    if(!ParseHandshakeResponse(response))
    {
        return false;
    }
    
    connected = true;
    Print("握手成功，会话ID: ", session_id);
    return true;
}

//+------------------------------------------------------------------+
//| 发送参数请求                                                     |
//+------------------------------------------------------------------+
bool SendParameterRequest(string symbol)
{
    string request_id = GenerateRequestID();
    string timeframe_str = TimeFrameToString(TimeFrame);
    
    string json_request = StringFormat(
        "{\"request_id\":\"%s\",\"ea_id\":\"%s\",\"account_id\":%d,\"action\":\"REQUEST_PARAMS\",\"symbol\":\"%s\",\"timeframe\":\"%s\",\"timestamp\":\"%s\"}",
        request_id,
        EA_ID,
        AccountID,
        symbol,
        timeframe_str,
        TimeToString(TimeCurrent(), TIME_DATE|TIME_SECONDS)
    );
    
    if(!WebSocketSend(ws_handle, json_request))
    {
        Print("发送参数请求失败");
        return false;
    }
    
    // 接收响应
    string response = WebSocketReceive(ws_handle, 5000);
    if(response == "")
    {
        Print("参数请求响应超时");
        return false;
    }
    
    // 解析响应并执行后续操作
    return ParseParameterResponse(response, symbol);
}

//+------------------------------------------------------------------+
//| 发送Tick数据                                                     |
//+------------------------------------------------------------------+
bool SendTickData(string symbol, string timeframe, MqlRates &rates[])
{
    string request_id = GenerateRequestID();
    
    // 构建Tick数据数组
    string tick_data_json = "[";
    for(int i = 0; i < ArraySize(rates); i++)
    {
        if(i > 0) tick_data_json += ",";
        
        tick_data_json += StringFormat(
            "{\"symbol\":\"%s\",\"time\":\"%s\",\"bid\":%.5f,\"ask\":%.5f,\"last\":%.5f,\"volume\":%d,\"spread\":%.1f}",
            symbol,
            TimeToString(rates[i].time, TIME_DATE|TIME_SECONDS),
            rates[i].close,  // 使用close作为bid
            rates[i].close + 0.0001,  // ask = bid + spread
            rates[i].close,
            (int)rates[i].tick_volume,
            (rates[i].close + 0.0001 - rates[i].close) * 10000
        );
    }
    tick_data_json += "]";
    
    string json_request = StringFormat(
        "{\"request_id\":\"%s\",\"ea_id\":\"%s\",\"account_id\":%d,\"action\":\"SEND_TICK_DATA\",\"symbol\":\"%s\",\"timeframe\":\"%s\",\"tick_data\":%s,\"timestamp\":\"%s\"}",
        request_id,
        EA_ID,
        AccountID,
        symbol,
        timeframe,
        tick_data_json,
        TimeToString(TimeCurrent(), TIME_DATE|TIME_SECONDS)
    );
    
    if(!WebSocketSend(ws_handle, json_request))
    {
        Print("发送Tick数据失败");
        return false;
    }
    
    // 接收响应
    string response = WebSocketReceive(ws_handle, 10000);
    if(response == "")
    {
        Print("Tick数据响应超时");
        return false;
    }
    
    // 解析响应并执行交易
    return ParseTradingSignal(response);
}

//+------------------------------------------------------------------+
//| 发送心跳                                                        |
//+------------------------------------------------------------------+
bool SendHeartbeat()
{
    string request_id = GenerateRequestID();
    
    string json_request = StringFormat(
        "{\"request_id\":\"%s\",\"ea_id\":\"%s\",\"account_id\":%d,\"action\":\"HEARTBEAT\",\"timestamp\":\"%s\"}",
        request_id,
        EA_ID,
        AccountID,
        TimeToString(TimeCurrent(), TIME_DATE|TIME_SECONDS)
    );
    
    return WebSocketSend(ws_handle, json_request);
}

//+------------------------------------------------------------------+
//| 检查交易周期                                                     |
//+------------------------------------------------------------------+
void CheckTradingCycle()
{
    static string current_symbol = "";
    static string current_timeframe = "";
    static int tick_count_needed = 0;
    static datetime next_request_time = 0;
    
    // 如果没有当前交易品种，请求参数
    if(current_symbol == "" || TimeCurrent() >= next_request_time)
    {
        // 从品种列表中轮流选择
        string symbols[];
        int count = StringSplit(SymbolList, ',', symbols);
        
        for(int i = 0; i < count; i++)
        {
            if(SendParameterRequest(symbols[i]))
            {
                current_symbol = symbols[i];
                break;
            }
        }
    }
    
    // 如果有交易品种和时间帧，收集数据并发送
    if(current_symbol != "" && current_timeframe != "" && tick_count_needed > 0)
    {
        MqlRates rates[];
        int copied = CopyRates(current_symbol, TimeFrame, 0, tick_count_needed, rates);
        
        if(copied >= tick_count_needed)
        {
            if(SendTickData(current_symbol, current_timeframe, rates))
            {
                // 重置，等待下一次请求
                current_symbol = "";
                current_timeframe = "";
                tick_count_needed = 0;
            }
        }
    }
}

//+------------------------------------------------------------------+
//| 解析握手响应                                                     |
//+------------------------------------------------------------------+
bool ParseHandshakeResponse(string response)
{
    // 解析JSON响应
    // 这里需要实现JSON解析逻辑
    // 设置session_id, heartbeat_interval等
    
    return true;
}

//+------------------------------------------------------------------+
//| 解析参数响应                                                     |
//+------------------------------------------------------------------+
bool ParseParameterResponse(string response, string symbol)
{
    // 解析JSON响应
    // 获取tick_count, next_request_time等参数
    // 设置全局变量
    
    return true;
}

//+------------------------------------------------------------------+
//| 解析交易信号                                                     |
//+------------------------------------------------------------------+
bool ParseTradingSignal(string response)
{
    // 解析JSON响应
    // 如果收到交易信号，执行交易
    
    // 示例：解析信号并执行
    // if(signal.action_required)
    // {
    //     ExecuteTrade(signal);
    // }
    
    return true;
}

//+------------------------------------------------------------------+
//| 执行交易                                                        |
//+------------------------------------------------------------------+
bool ExecuteTrade(string signal_json)
{
    // 解析信号
    // 执行买入、卖出、平仓等操作
    
    return true;
}

//+------------------------------------------------------------------+
//| 生成请求ID                                                       |
//+------------------------------------------------------------------+
string GenerateRequestID()
{
    return IntegerToString(GetTickCount()) + "_" + IntegerToString(AccountID);
}

//+------------------------------------------------------------------+
//| 时间帧转字符串                                                   |
//+------------------------------------------------------------------+
string TimeFrameToString(ENUM_TIMEFRAMES tf)
{
    switch(tf)
    {
        case PERIOD_M1: return "M1";
        case PERIOD_M5: return "M5";
        case PERIOD_M15: return "M15";
        case PERIOD_M30: return "M30";
        case PERIOD_H1: return "H1";
        case PERIOD_H4: return "H4";
        case PERIOD_D1: return "D1";
        case PERIOD_W1: return "W1";
        case PERIOD_MN1: return "MN1";
        default: return "M5";
    }
}
"""
    return lines, ""
