"use client";

import { useState, useEffect } from "react";
import axios from "axios";
import Link from "next/link";
import { useRouter } from "next/navigation";

export default function Playground() {
    const [query, setQuery] = useState("");
    const [response, setResponse] = useState("");
    const [context, setContext] = useState<string[]>([]);
    const [loading, setLoading] = useState(false);
    const [collections, setCollections] = useState<string[]>([]);
    const [selectedCollection, setSelectedCollection] = useState("default");
    const [evaluationResult, setEvaluationResult] = useState<any>(null);
    const [evaluating, setEvaluating] = useState(false);
    const [customMetrics, setCustomMetrics] = useState<any[]>([]);
    const [selectedMetrics, setSelectedMetrics] = useState<string[]>([]);

    useEffect(() => {
        fetchCollections();
        fetchMetrics();
    }, []);

    const fetchMetrics = async () => {
        try {
            const res = await axios.get("http://localhost:8000/metrics");
            // Filter only custom metrics
            setCustomMetrics(res.data.filter((m: any) => m.type === 'custom'));
        } catch (error) {
            console.error("Failed to fetch metrics", error);
        }
    };

    const fetchCollections = async () => {
        try {
            const res = await axios.get("http://localhost:8000/rag/collections");
            setCollections(res.data.collections);
            if (res.data.collections.length > 0) {
                // If 'default' exists, keep it, otherwise take first
                if (!res.data.collections.includes("default")) {
                    setSelectedCollection(res.data.collections[0]);
                }
            }
        } catch (error) {
            console.error("Failed to fetch collections", error);
        }
    };

    const [evaluationId, setEvaluationId] = useState<number | null>(null);
    const [autoEvaluate, setAutoEvaluate] = useState(false);

    const handleRun = async () => {
        if (!query) return;
        setLoading(true);
        setResponse("");
        setContext([]);
        setEvaluationResult(null);
        setEvaluationId(null);

        try {
            const res = await axios.post("http://localhost:8000/rag/query", {
                query,
                collection_name: selectedCollection
            });

            const answer = res.data.answer;
            const contexts = res.data.contexts;
            const evalId = res.data.evaluation_id;

            setResponse(answer);
            setContext(contexts);
            if (evalId) {
                setEvaluationId(evalId);
            }

            // Auto-evaluate if enabled
            if (autoEvaluate) {
                await runEvaluation(answer, contexts, evalId);
            }

        } catch (error: any) {
            console.error("Error running query:", error);
            const errorMessage = error.response?.data?.detail || "Failed to get response";
            alert(`Error: ${errorMessage}`);
        } finally {
            setLoading(false);
        }
    };

    const runEvaluation = async (currentResponse: string, currentContext: string[], currentEvalId: number | null) => {
        setEvaluating(true);
        try {
            const res = await axios.post("http://localhost:8000/evaluate", {
                query,
                response: currentResponse,
                context: currentContext,
                ground_truth: "N/A",
                framework: "all",
                custom_metrics: selectedMetrics,
                application_name: "RAG Playground",
                evaluation_id: currentEvalId
            });
            setEvaluationResult(res.data.results);
        } catch (error) {
            console.error("Evaluation failed", error);
            alert("Evaluation failed");
        } finally {
            setEvaluating(false);
        }
    };

    const handleEvaluate = () => {
        if (!query || !response) return;
        runEvaluation(response, context, evaluationId);
    };

    const toggleMetric = (name: string) => {
        if (selectedMetrics.includes(name)) {
            setSelectedMetrics(selectedMetrics.filter(m => m !== name));
        } else {
            setSelectedMetrics([...selectedMetrics, name]);
        }
    };

    return (
        <div className="max-w-6xl mx-auto px-4 py-8 animate-fade-in">
            <h1 className="text-3xl font-bold text-gray-900 mb-8">Playground</h1>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <div className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Collection</label>
                        <select
                            value={selectedCollection}
                            onChange={(e) => setSelectedCollection(e.target.value)}
                            className="w-full p-2 border rounded-lg bg-white focus:ring-2 focus:ring-blue-500 outline-none"
                        >
                            {collections.length === 0 && <option value="default">default</option>}
                            {collections.map(c => (
                                <option key={c} value={c}>{c}</option>
                            ))}
                        </select>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Query</label>
                        <textarea
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            className="w-full h-32 p-3 border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none resize-none"
                            placeholder="Enter your question here..."
                        />
                    </div>

                    <button
                        onClick={handleRun}
                        disabled={loading || !query}
                        className="w-full py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
                    >
                        {loading ? "Processing..." : "Run"}
                    </button>

                    <div className="flex items-center gap-2 pt-2">
                        <button
                            onClick={() => setAutoEvaluate(!autoEvaluate)}
                            className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${autoEvaluate ? 'bg-blue-600' : 'bg-gray-200'
                                }`}
                        >
                            <span
                                className={`${autoEvaluate ? 'translate-x-6' : 'translate-x-1'
                                    } inline-block h-4 w-4 transform rounded-full bg-white transition-transform`}
                            />
                        </button>
                        <span className="text-sm text-gray-700">Auto-run Evaluation</span>
                    </div>
                </div>

                <div className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Response</label>
                        <div className="w-full h-64 p-4 bg-gray-50 border rounded-lg overflow-y-auto whitespace-pre-wrap">
                            {response || <span className="text-gray-400">Response will appear here...</span>}
                        </div>
                    </div>

                    {/* Custom Metrics Selection */}
                    {customMetrics.length > 0 && (
                        <div className="bg-white p-4 rounded-lg border border-gray-200">
                            <label className="block text-sm font-medium text-gray-700 mb-2">Include Custom Metrics</label>
                            <div className="flex flex-wrap gap-2">
                                {customMetrics.map(metric => (
                                    <button
                                        key={metric.id}
                                        onClick={() => toggleMetric(metric.name)}
                                        className={`px-3 py-1.5 rounded-full text-xs font-medium border transition-colors ${selectedMetrics.includes(metric.name)
                                            ? 'bg-blue-100 text-blue-800 border-blue-200'
                                            : 'bg-gray-50 text-gray-600 border-gray-200 hover:bg-gray-100'
                                            }`}
                                    >
                                        {metric.name}
                                    </button>
                                ))}
                            </div>
                        </div>
                    )}

                    {response && (
                        <button
                            onClick={handleEvaluate}
                            disabled={evaluating}
                            className="w-full py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50"
                        >
                            {evaluating ? "Evaluating..." : "Evaluate Response"}
                        </button>
                    )}
                </div>
            </div>

            {/* Contexts */}
            {context.length > 0 && (
                <div className="mt-8">
                    <h3 className="text-lg font-semibold mb-3">Retrieved Context</h3>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {context.map((ctx, i) => (
                            <div key={i} className="p-3 bg-yellow-50 border border-yellow-100 rounded-lg text-sm">
                                {ctx}
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Evaluation Results */}
            {evaluationResult && (
                <div className="mt-8 bg-white p-6 rounded-xl border border-gray-200 shadow-sm animate-in fade-in slide-in-from-bottom-4">
                    <div className="flex justify-between items-center mb-4">
                        <h3 className="text-lg font-semibold">Evaluation Results</h3>
                        <Link
                            href="/dashboard"
                            className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center gap-2 text-sm font-medium"
                        >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                            </svg>
                            View in Dashboard
                        </Link>
                    </div>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        {Object.entries(evaluationResult).map(([key, value]) => (
                            <div key={key} className="p-4 bg-gray-50 rounded-lg text-center">
                                <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">{key}</div>
                                <div className={`text-xl font-bold ${(value as number) >= 0.7 ? 'text-green-600' :
                                    (value as number) >= 0.4 ? 'text-yellow-600' : 'text-red-600'
                                    }`}>
                                    {typeof value === 'number' ? value.toFixed(2) : String(value)}
                                </div>
                            </div>
                        ))}
                    </div>

                    {/* Metric Explanations */}
                    <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-4 bg-gray-50 p-4 rounded-lg border border-gray-100 text-left">
                        <div>
                            <h5 className="font-semibold text-sm text-gray-900 mb-1">Faithfulness (Hallucination)</h5>
                            <p className="text-xs text-gray-600">
                                Measures if the answer is derived purely from the context.
                                <span className="font-medium text-blue-600 block mt-0.5">How it's measured: Checks if all claims in the answer can be inferred from the given context. Low score = Hallucination.</span>
                            </p>
                        </div>
                        <div>
                            <h5 className="font-semibold text-sm text-gray-900 mb-1">Answer Relevance</h5>
                            <p className="text-xs text-gray-600">
                                Measures how relevant the answer is to the query.
                                <span className="font-medium text-blue-600 block mt-0.5">How it's measured: Generates synthetic questions from the answer and compares them to the original query.</span>
                            </p>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
