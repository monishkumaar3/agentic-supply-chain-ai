"use client";
import { useState, useEffect, useRef } from "react";
import axios from "axios";
import { Send, AlertTriangle, Activity, Bot, User } from "lucide-react";

export default function Dashboard() {
  // State for Chat
  const [messages, setMessages] = useState([
    { role: "system", content: "Hello! I am your Agentic AI. I track orders, revenue, and anomalies. How can I help?" }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // State for System Logs (The Proactive Part)
  const [logs, setLogs] = useState([]);

  // 1. POLLING: Fetch logs every 2 seconds to see "Live Alerts"
  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await axios.get("http://127.0.0.1:8000/logs");
        setLogs(res.data);
      } catch (error) {
        console.error("Error fetching logs:", error);
      }
    };

    fetchLogs(); // Initial fetch
    const interval = setInterval(fetchLogs, 2000); // Poll every 2s
    return () => clearInterval(interval);
  }, []);

  // Scroll to bottom of chat
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // 2. CHAT HANDLER
  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMsg = { role: "user", content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await axios.post("http://127.0.0.1:8000/chat", {
        message: input,
      });
      
      const botMsg = { role: "bot", content: res.data.response };
      setMessages((prev) => [...prev, botMsg]);
    } catch (error) {
      console.error("Chat error:", error);
      setMessages((prev) => [...prev, { role: "bot", content: "Error connecting to AI." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6 font-sans">
      <h1 className="text-3xl font-bold mb-8 flex items-center gap-2">
        <Activity className="text-blue-400" /> Agentic AI Command Center
      </h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-[80vh]">
        
        {/* LEFT PANEL: Chat Interface */}
        <div className="lg:col-span-2 bg-gray-800 rounded-xl p-4 flex flex-col shadow-lg border border-gray-700">
          <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex items-start gap-3 ${
                  msg.role === "user" ? "flex-row-reverse" : ""
                }`}
              >
                <div
                  className={`p-2 rounded-full ${
                    msg.role === "user" ? "bg-blue-600" : "bg-green-600"
                  }`}
                >
                  {msg.role === "user" ? <User size={18} /> : <Bot size={18} />}
                </div>
                <div
                  className={`p-3 rounded-lg max-w-[80%] text-sm ${
                    msg.role === "user"
                      ? "bg-blue-600/20 border border-blue-500/30"
                      : "bg-gray-700 border border-gray-600"
                  }`}
                >
                  {msg.content}
                </div>
              </div>
            ))}
            {loading && <div className="text-gray-400 text-sm animate-pulse ml-10">AI is thinking...</div>}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
              className="flex-1 bg-gray-900 border border-gray-600 rounded-lg px-4 py-2 focus:outline-none focus:border-blue-500 text-white"
              placeholder="Ask about revenue, orders, or ask to scan for problems..."
            />
            <button
              onClick={sendMessage}
              disabled={loading}
              className="bg-blue-600 hover:bg-blue-500 px-4 py-2 rounded-lg transition-colors"
            >
              <Send size={20} />
            </button>
          </div>
        </div>

        {/* RIGHT PANEL: Live Proactive Logs */}
        <div className="bg-gray-800 rounded-xl p-4 shadow-lg border border-gray-700 flex flex-col">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2 text-red-400">
            <AlertTriangle size={20} /> Live System Alerts
          </h2>
          
          <div className="flex-1 overflow-y-auto space-y-3">
            {logs.length === 0 ? (
              <div className="text-gray-500 text-center mt-10 text-sm">No anomalies detected yet...</div>
            ) : (
              logs.map((log) => (
                <div key={log.id} className="bg-red-900/20 border border-red-500/30 p-3 rounded-lg animate-in fade-in slide-in-from-right-4 duration-500">
                  <div className="flex justify-between items-start mb-1">
                    <span className="text-red-400 text-xs font-bold px-2 py-0.5 bg-red-900/40 rounded uppercase">
                      {log.level}
                    </span>
                    <span className="text-gray-500 text-[10px]">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  <p className="text-sm font-medium text-gray-200">{log.message}</p>
                  <p className="text-xs text-gray-400 mt-1">Action: {log.action_taken}</p>
                </div>
              ))
            )}
          </div>
        </div>

      </div>
    </div>
  );
}