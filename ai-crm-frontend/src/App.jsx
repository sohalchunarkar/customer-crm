import React, { useState } from 'react';
import axios from 'axios';
import { Send, User, Bot, FileText, CheckCircle2 } from 'lucide-react';

export default function App() {
  // 1. Unified State for Form and Chat
  const [formState, setFormState] = useState({
    hcp_name: '',
    discussion_topic: '',
    follow_up_action: '',
    follow_up_date: '',
    compliance_notes: ''
  });

  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! I am your AI CRM Assistant. Tell me about your HCP interaction, and I will populate the log form for you.' }
  ]);
  
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);


  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = input;
    setInput('');
    
    // Optimistically update chat history with user input
    const updatedHistory = [...messages, { role: 'user', content: userMessage }];
    setMessages(updatedHistory);
    setIsLoading(true);

    try {
      // POST request hitting our Python FastAPI agent endpoint
      const response = await axios.post('http://127.0.0.1:8000/api/chat', {
        message: userMessage,
        history: updatedHistory.slice(0, -1), // send previous history
        current_form: formState
      });

      // Update both chat and form fields simultaneously based on backend response
      setMessages([...updatedHistory, { role: 'assistant', content: response.data.reply }]);
      if (response.data.form_state) {
        setFormState(response.data.form_state);
      }
    } catch (error) {
      console.error("Error communicating with AI backend:", error);
      setMessages([...updatedHistory, { role: 'assistant', content: "Sorry, I encountered an error updating the interaction details." }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmitLog = async () => {
    try {
      await axios.post('http://127.0.0.1:8000/api/interactions', formState);
      alert("Interaction Logged Successfully to Database!");
    } catch (error) {
      console.error("Error saving log:", error);
      alert("Failed to log interaction to Database.");
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-50 font-sans antialiased text-slate-800">
      
      {/* LEFT SIDE: Structured Interaction Log Form (Controlled completely by AI) */}
      <div className="w-1/2 h-full bg-white border-r border-slate-200 p-8 flex flex-col justify-between overflow-y-auto">
        <div>
          <div className="flex items-center gap-2 mb-6">
            <FileText className="text-indigo-600 w-6 h-6" />
            <h2 className="text-xl font-bold tracking-tight text-slate-900">HCP Interaction Log Details</h2>
          </div>
          
          <div className="space-y-5">
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">HCP Name</label>
              <input 
                type="text" 
                disabled
                value={formState.hcp_name || ''} 
                placeholder="Awaiting AI extraction..."
                className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 font-medium transition-all"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Discussion Topic</label>
              <textarea 
                rows={3}
                disabled
                value={formState.discussion_topic || ''} 
                placeholder="Awaiting AI extraction..."
                className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 font-medium resize-none transition-all"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Follow-up Action</label>
              <input 
                type="text" 
                disabled
                value={formState.follow_up_action || ''} 
                placeholder="Awaiting AI extraction..."
                className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 font-medium transition-all"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Follow-up Target Date</label>
              <input 
                type="text" 
                disabled
                value={formState.follow_up_date || ''} 
                placeholder="Awaiting AI timeline mapping..."
                className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 font-medium transition-all"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Compliance & Regulatory Notes</label>
              <textarea 
                rows={3}
                disabled
                value={formState.compliance_notes || ''} 
                placeholder="System evaluating compliance flags..."
                className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-lg text-slate-700 font-medium resize-none transition-all"
              />
            </div>
          </div>
        </div>

        <button 
          onClick={handleSubmitLog}
          className="w-full mt-6 bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-3 rounded-xl flex items-center justify-center gap-2 transition-colors shadow-sm"
        >
          <CheckCircle2 className="w-5 h-5" />
          Submit Verified Log to CRM
        </button>
      </div>

      {/* RIGHT SIDE: Conversational Chat Interface Driven by LangGraph */}
      <div className="w-1/2 h-full flex flex-col bg-slate-900 text-slate-100">
        <div className="px-6 py-4 bg-slate-800/50 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
            <h3 className="font-semibold text-slate-200">LangGraph Agent Console</h3>
          </div>
          <span className="text-xs bg-slate-700 text-indigo-300 px-2.5 py-1 rounded-full font-medium">Llama-3.3-70B</span>
        </div>

        {/* Message Thread */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex gap-3 max-w-[85%] ${msg.role === 'user' ? 'ml-auto flex-row-reverse' : ''}`}>
              <div className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 ${msg.role === 'user' ? 'bg-indigo-600' : 'bg-slate-700'}`}>
                {msg.role === 'user' ? <User className="w-4 h-4 text-white" /> : <Bot className="w-4 h-4 text-indigo-300" />}
              </div>
              <div className={`p-3.5 rounded-xl text-sm leading-relaxed ${msg.role === 'user' ? 'bg-indigo-600 text-white rounded-tr-none' : 'bg-slate-800 text-slate-200 rounded-tl-none border border-slate-700/50'}`}>
                {msg.content}
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex gap-3 max-w-[85%]">
              <div className="w-8 h-8 rounded-lg bg-slate-700 flex items-center justify-center shrink-0">
                <Bot className="w-4 h-4 text-indigo-300" />
              </div>
              <div className="bg-slate-800 text-slate-400 text-sm p-3.5 rounded-xl border border-slate-700/50 flex items-center gap-2">
                <span className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.3s]" />
                <span className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.15s]" />
                <span className="w-1.5 h-1.5 bg-slate-400 rounded-full animate-bounce" />
              </div>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <form onSubmit={handleSendMessage} className="p-4 bg-slate-800/30 border-t border-slate-800 flex gap-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="e.g., 'Met with Dr. Alex today regarding oncology therapies...'"
            className="flex-1 bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors"
          />
          <button
            type="submit"
            disabled={isLoading || !input.trim()}
            className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-800 disabled:text-slate-600 text-white px-5 rounded-xl flex items-center justify-center transition-colors shadow-md"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
      </div>

    </div>
  );
}