"use client";

import { useState } from "react";
import axios from "axios";
import { Upload, Send, FileText, CheckCircle, AlertCircle } from "lucide-react";

interface Message {
    role: "user" | "assistant";
    content: string;
    contexts?: string[];
    evaluation?: any;
}

export default function RagApp() {
    const [file, setFile] = useState<File | null>(null);
    const [uploading, setUploading] = useState(false);
    const [uploadStatus, setUploadStatus] = useState<"idle" | "success" | "error">("idle");
    const [query, setQuery] = useState("");
    const [messages, setMessages] = useState<Message[]>([]);
    const [loading, setLoading] = useState(false);
    const [collectionName, setCollectionName] = useState("");

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
            setUploadStatus("idle");
        }
    };

    const handleUpload = async () => {
        if (!file) return;
        setUploading(true);
        try {
            const formData = new FormData();
            formData.append("file", file);
            if (collectionName) {
                formData.append("collection_name", collectionName);
            }

            await axios.post("http://localhost:8000/rag/upload", formData, {
                headers: { "Content-Type": "multipart/form-data" },
            });
            setUploadStatus("success");
        } catch (error) {
            console.error("Upload failed", error);
            setUploadStatus("error");
        } finally {
            setUploading(false);
        }
    };

    const handleSend = async () => {
        if (!query.trim()) return;

        const userMessage = { role: "user" as const, content: query };
        setMessages(prev => [...prev, userMessage]);
        setQuery("");
        setLoading(true);

        try {
            // 1. Get Answer from RAG
            const ragRes = await axios.post("http://localhost:8000/rag/query", { query: userMessage.content });
            const { answer, contexts } = ragRes.data;

            // 2. Evaluate the Answer (in background)
            let evaluation = null;
            try {
                const evalRes = await axios.post("http://localhost:8000/evaluate", {
                    query: userMessage.content,
                    context: contexts,
                    response: answer,
                    framework: "ragas", // Default to RAGAS for now
                    application_name: "RAG App Chat"
                });
                evaluation = evalRes.data.results;
            } catch (e) {
                console.error("Evaluation failed", e);
            }

            setMessages(prev => [...prev, {
                role: "assistant",
                content: answer,
                contexts,
                evaluation
            }]);
        } catch (error) {
            console.error("Chat failed", error);
            setMessages(prev => [...prev, { role: "assistant", content: "Sorry, I encountered an error processing your request." }]);
        } finally {
            setLoading(false);
        }
    };

    const getScoreColor = (score: number) => {
        if (score >= 0.7) return "text-green-600 bg-green-50 border-green-200";
        if (score >= 0.4) return "text-yellow-600 bg-yellow-50 border-yellow-200";
        return "text-red-600 bg-red-50 border-red-200";
    };

    return (
        <div className="max-w-6xl mx-auto h-[calc(100vh-8rem)] flex gap-6">
            {/* Left Sidebar - Upload */}
            <div className="w-1/3 flex flex-col gap-6">
                <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
                    <h2 className="text-xl font-bold text-black mb-4">Document Upload</h2>
                    <div className="mb-4">
                        <label className="block text-sm font-medium text-gray-700 mb-1">Collection Name (Optional)</label>
                        <input
                            type="text"
                            value={collectionName}
                            onChange={(e) => setCollectionName(e.target.value)}
                            placeholder="Default: demo"
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                        />
                        <p className="text-xs text-gray-500 mt-1">If "demo", existing docs will be overwritten.</p>
                    </div>

                    <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:bg-gray-50 transition-colors">
                        <input
                            type="file"
                            accept=".pdf"
                            onChange={handleFileChange}
                            className="hidden"
                            id="file-upload"
                        />
                        <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center">
                            <Upload className="w-10 h-10 text-gray-400 mb-2" />
                            <span className="text-sm text-gray-600">
                                {file ? file.name : "Click to upload PDF"}
                            </span>
                        </label>
                    </div>

                    {file && (
                        <button
                            onClick={handleUpload}
                            disabled={uploading || uploadStatus === "success"}
                            className={`w-full mt-4 py-2 rounded-lg font-medium transition-colors ${uploadStatus === "success"
                                ? "bg-green-600 text-white"
                                : "bg-blue-600 text-white hover:bg-blue-700"
                                }`}
                        >
                            {uploading ? "Uploading..." : uploadStatus === "success" ? "Uploaded!" : "Process Document"}
                        </button>
                    )}
                </div>

                <div className="bg-blue-50 p-6 rounded-xl border border-blue-100 flex-1">
                    <h3 className="font-semibold text-blue-900 mb-2">How it works</h3>
                    <ul className="text-sm text-blue-800 space-y-2 list-disc pl-4">
                        <li>Upload a PDF document</li>
                        <li>We chunk and embed the text</li>
                        <li>Ask questions in the chat</li>
                        <li>We retrieve relevant context</li>
                        <li>LLM generates an answer</li>
                        <li><strong>We evaluate the quality instantly!</strong></li>
                    </ul>
                </div>
            </div>

            {/* Right Side - Chat */}
            <div className="w-2/3 bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col overflow-hidden">
                <div className="p-4 border-b border-gray-200 bg-gray-50">
                    <h2 className="font-bold text-black">Chat with your Data</h2>
                </div>

                <div className="flex-1 overflow-y-auto p-4 space-y-6">
                    {messages.length === 0 && (
                        <div className="text-center text-gray-500 mt-20">
                            <FileText className="w-12 h-12 mx-auto mb-3 opacity-20" />
                            <p>Upload a document and start chatting!</p>
                        </div>
                    )}

                    {messages.map((msg, idx) => (
                        <div key={idx} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                            <div className={`max-w-[85%] ${msg.role === "user" ? "bg-blue-600 text-white" : "bg-gray-100 text-black"} rounded-2xl p-4`}>
                                <p className="whitespace-pre-wrap">{msg.content}</p>

                                {msg.contexts && (
                                    <div className="mt-3 pt-3 border-t border-gray-200/20 text-xs opacity-80">
                                        <p className="font-semibold mb-1">Sources:</p>
                                        {msg.contexts.map((ctx, i) => (
                                            <div key={i} className="truncate mb-1">• {ctx.substring(0, 80)}...</div>
                                        ))}
                                    </div>
                                )}

                                {msg.evaluation && (
                                    <div className="mt-3 pt-3 border-t border-gray-200/20">
                                        <p className="font-semibold text-xs mb-2 opacity-80">Evaluation Scores:</p>
                                        <div className="flex flex-wrap gap-2">
                                            {Object.entries(msg.evaluation).map(([key, value]) => (
                                                <div key={key} className={`px-2 py-1 rounded text-xs font-bold bg-white/90 text-black border border-gray-300`}>
                                                    {key}: {(value as number).toFixed(2)}
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    ))}
                    {loading && (
                        <div className="flex justify-start">
                            <div className="bg-gray-100 rounded-2xl p-4 text-gray-500 animate-pulse">
                                Thinking...
                            </div>
                        </div>
                    )}
                </div>

                <div className="p-4 border-t border-gray-200 bg-white">
                    <div className="flex gap-2">
                        <input
                            type="text"
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            onKeyDown={(e) => e.key === "Enter" && handleSend()}
                            placeholder="Ask a question about your document..."
                            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-black"
                            disabled={loading}
                        />
                        <button
                            onClick={handleSend}
                            disabled={loading || !query.trim()}
                            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
                        >
                            <Send className="w-5 h-5" />
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
