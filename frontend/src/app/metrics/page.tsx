"use client";

import { useState, useEffect } from "react";
import axios from "axios";
import { Trash2, Plus, Info, Settings2 } from "lucide-react";

interface MetricConfig {
    id: number;
    name: string;
    type: string;
    definition?: string;
    grading_criteria?: string;
    enabled: boolean;
    framework: string;
    description?: string;
}

// Built-in metrics (RAGAS + LLM Judge)
const BUILT_IN_METRICS: MetricConfig[] = [
    // RAGAS Metrics
    { id: 1, name: "faithfulness", enabled: true, framework: "ragas", description: "Measures factual consistency of the answer with the context", type: "builtin" },
    { id: 2, name: "answer_relevancy", enabled: true, framework: "ragas", description: "Measures how relevant the answer is to the question", type: "builtin" },
    { id: 3, name: "context_precision", enabled: true, framework: "ragas", description: "Measures signal-to-noise ratio of retrieved context", type: "builtin" },
    { id: 4, name: "context_recall", enabled: true, framework: "ragas", description: "Measures if all relevant information was retrieved", type: "builtin" },
    { id: 5, name: "answer_correctness", enabled: true, framework: "ragas", description: "Measures accuracy of answer compared to ground truth", type: "builtin" },
    // LLM Judge Metrics
    { id: 6, name: "accuracy", enabled: true, framework: "llm_judge", description: "Does the response correctly answer the query using the context?", type: "builtin" },
    { id: 7, name: "coherence", enabled: true, framework: "llm_judge", description: "Is the response well-structured, clear, and easy to understand?", type: "builtin" },
    { id: 8, name: "relevance", enabled: true, framework: "llm_judge", description: "Is the response directly relevant to the user's query?", type: "builtin" },
    { id: 9, name: "judge_score", enabled: true, framework: "llm_judge", description: "Average score of accuracy, coherence, and relevance", type: "builtin" },
];

export default function MetricsPage() {
    const [metrics, setMetrics] = useState<MetricConfig[]>([]);
    const [builtInMetrics, setBuiltInMetrics] = useState<MetricConfig[]>(BUILT_IN_METRICS);
    const [loading, setLoading] = useState(true);
    const [showForm, setShowForm] = useState(false);

    // Form State
    const [newName, setNewName] = useState("");
    const [newDefinition, setNewDefinition] = useState("");
    const [newCriteria, setNewCriteria] = useState("");
    const [creating, setCreating] = useState(false);

    useEffect(() => {
        fetchMetrics();
        fetchConfig();
    }, []);

    const fetchMetrics = async () => {
        try {
            const res = await axios.get("http://localhost:8000/metrics");
            setMetrics(res.data.filter((m: MetricConfig) => m.type === 'custom'));
        } catch (error) {
            console.error("Failed to fetch metrics", error);
        } finally {
            setLoading(false);
        }
    };

    const fetchConfig = async () => {
        try {
            const res = await axios.get("http://localhost:8000/config");
            const backendConfigs = res.data;

            if (backendConfigs && backendConfigs.length > 0) {
                const mergedConfigs = BUILT_IN_METRICS.map(metric => {
                    const backendMetric = backendConfigs.find((bc: MetricConfig) => bc.name === metric.name);
                    return backendMetric ? { ...metric, enabled: backendMetric.enabled } : metric;
                });
                setBuiltInMetrics(mergedConfigs);
            }
        } catch (error) {
            console.error("Failed to fetch config", error);
        }
    };

    const toggleBuiltInMetric = async (name: string, enabled: boolean) => {
        setBuiltInMetrics(prev =>
            prev.map(m => m.name === name ? { ...m, enabled } : m)
        );

        try {
            await axios.post(`http://localhost:8000/config?name=${name}&enabled=${enabled}`);
        } catch (error) {
            console.error("Failed to update config", error);
            setBuiltInMetrics(prev =>
                prev.map(m => m.name === name ? { ...m, enabled: !enabled } : m)
            );
        }
    };

    const handleCreate = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!newName || !newDefinition || !newCriteria) return;

        setCreating(true);
        try {
            await axios.post("http://localhost:8000/metrics", {
                name: newName,
                type: "custom",
                definition: newDefinition,
                grading_criteria: newCriteria,
                framework: "llm-judge",
                description: "Custom metric"
            });
            setShowForm(false);
            setNewName("");
            setNewDefinition("");
            setNewCriteria("");
            fetchMetrics();
        } catch (error) {
            console.error("Failed to create metric", error);
            alert("Failed to create metric");
        } finally {
            setCreating(false);
        }
    };

    const handleDelete = async (id: number) => {
        if (!confirm("Are you sure you want to delete this metric?")) return;
        try {
            await axios.delete(`http://localhost:8000/metrics/${id}`);
            fetchMetrics();
        } catch (error) {
            console.error("Failed to delete metric", error);
        }
    };

    return (
        <div className="max-w-6xl mx-auto px-4 py-8 animate-fade-in">
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-gray-900">Evaluation Metrics</h1>
                <p className="text-gray-500 mt-1">Configure built-in metrics and create custom evaluation criteria</p>
            </div>

            {/* Built-in Metrics Configuration */}
            <div className="mb-8 bg-white rounded-xl border border-gray-200 overflow-hidden shadow-sm">
                <div className="p-6 border-b border-gray-200 bg-gray-50">
                    <div className="flex items-center gap-2">
                        <Settings2 className="w-5 h-5 text-gray-700" />
                        <h2 className="text-xl font-semibold text-gray-900">Built-in Metrics</h2>
                    </div>
                    <p className="text-gray-600 text-sm mt-1">Enable or disable standard evaluation metrics</p>
                </div>

                <div className="divide-y divide-gray-100">
                    {builtInMetrics.map((config) => (
                        <div key={config.name} className="p-6 flex items-center justify-between hover:bg-gray-50 transition-colors">
                            <div>
                                <div className="font-semibold text-gray-900 capitalize">{config.name.replace(/_/g, ' ')}</div>
                                <div className="text-sm text-gray-600 mt-0.5">{config.description}</div>
                            </div>

                            <label className="relative inline-flex items-center cursor-pointer">
                                <input
                                    type="checkbox"
                                    className="sr-only peer"
                                    checked={config.enabled}
                                    onChange={(e) => toggleBuiltInMetric(config.name, e.target.checked)}
                                />
                                <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                            </label>
                        </div>
                    ))}
                </div>
            </div>

            {/* Custom Metrics Section */}
            <div className="flex justify-between items-center mb-6">
                <div>
                    <h2 className="text-2xl font-bold text-gray-900">Custom Metrics</h2>
                    <p className="text-gray-500 mt-1">Create metrics tailored to your specific evaluation needs</p>
                </div>
                <button
                    onClick={() => setShowForm(!showForm)}
                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2"
                >
                    <Plus className="w-4 h-4" />
                    Create Custom Metric
                </button>
            </div>

            {/* Creation Form */}
            {showForm && (
                <div className="mb-8 bg-white p-6 rounded-xl border border-blue-100 shadow-lg animate-in fade-in slide-in-from-top-4">
                    <h3 className="text-lg font-semibold mb-4 text-gray-800">Define New Metric</h3>
                    <form onSubmit={handleCreate} className="space-y-4">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Metric Name</label>
                                <input
                                    type="text"
                                    value={newName}
                                    onChange={(e) => setNewName(e.target.value)}
                                    className="w-full p-2 border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                                    placeholder="e.g., Politeness, Brand Voice"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Definition</label>
                                <input
                                    type="text"
                                    value={newDefinition}
                                    onChange={(e) => setNewDefinition(e.target.value)}
                                    className="w-full p-2 border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                                    placeholder="Brief description of what this metric measures"
                                />
                            </div>
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Grading Criteria (Rubric)</label>
                            <textarea
                                value={newCriteria}
                                onChange={(e) => setNewCriteria(e.target.value)}
                                className="w-full h-32 p-3 border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none resize-none"
                                placeholder="Explain how to score the response. E.g., 'Score 1.0 if the tone is formal and respectful. Score 0.0 if it uses slang.'"
                            />
                            <p className="text-xs text-gray-500 mt-1 flex items-center gap-1">
                                <Info className="w-3 h-3" />
                                This will be used by the LLM Judge to evaluate responses.
                            </p>
                        </div>
                        <div className="flex justify-end gap-3">
                            <button
                                type="button"
                                onClick={() => setShowForm(false)}
                                className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                            >
                                Cancel
                            </button>
                            <button
                                type="submit"
                                disabled={creating}
                                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
                            >
                                {creating ? "Creating..." : "Save Metric"}
                            </button>
                        </div>
                    </form>
                </div>
            )}

            {/* Custom Metrics List */}
            {metrics.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {metrics.map((metric) => (
                        <div key={metric.id} className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow relative group card-hover">
                            <div className="flex justify-between items-start mb-3">
                                <div className="flex items-center gap-2">
                                    <h3 className="text-lg font-semibold text-gray-900">{metric.name}</h3>
                                    <span className="px-2 py-0.5 rounded text-xs font-medium bg-purple-100 text-purple-800">
                                        custom
                                    </span>
                                </div>
                                <button
                                    onClick={() => handleDelete(metric.id)}
                                    className="text-gray-400 hover:text-red-500 transition-colors opacity-0 group-hover:opacity-100"
                                >
                                    <Trash2 className="w-4 h-4" />
                                </button>
                            </div>

                            <p className="text-sm text-gray-600 mb-4 line-clamp-2">
                                {metric.definition || metric.description || "No description available"}
                            </p>

                            {metric.grading_criteria && (
                                <div className="bg-gray-50 p-3 rounded-lg text-xs text-gray-700 border border-gray-100">
                                    <strong className="block mb-1 text-gray-900">Criteria:</strong>
                                    <p className="line-clamp-3">{metric.grading_criteria}</p>
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            ) : (
                <div className="text-center py-12 bg-gray-50 rounded-xl border-2 border-dashed border-gray-300">
                    <p className="text-gray-500">No custom metrics yet. Click "Create Custom Metric" to get started.</p>
                </div>
            )}
        </div>
    );
}
