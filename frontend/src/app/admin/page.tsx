"use client";

import { useEffect, useState } from "react";
import axios from "axios";

interface MetricConfig {
    id: number;
    name: string;
    enabled: boolean;
    framework: string;
    description: string;
}

// Define all available metrics
const AVAILABLE_METRICS: MetricConfig[] = [
    { id: 1, name: "faithfulness", enabled: true, framework: "ragas", description: "Measures factual consistency of the answer with the context" },
    { id: 2, name: "answer_relevancy", enabled: true, framework: "ragas", description: "Measures how relevant the answer is to the question" },
    { id: 3, name: "context_precision", enabled: true, framework: "ragas", description: "Measures signal-to-noise ratio of retrieved context" },
    { id: 4, name: "context_recall", enabled: true, framework: "ragas", description: "Measures if all relevant information was retrieved" },
    { id: 5, name: "answer_correctness", enabled: true, framework: "ragas", description: "Measures accuracy of answer compared to ground truth" },
];

export default function Admin() {
    const [configs, setConfigs] = useState<MetricConfig[]>([]);

    useEffect(() => {
        // Initialize with default metrics immediately
        setConfigs(AVAILABLE_METRICS);
        // Then fetch from backend
        fetchConfig();
    }, []);

    const fetchConfig = async () => {
        try {
            const res = await axios.get("http://localhost:8000/config");
            const backendConfigs = res.data;

            // Only update if we got data
            if (backendConfigs && backendConfigs.length > 0) {
                // Merge backend state with available metrics
                const mergedConfigs = AVAILABLE_METRICS.map(metric => {
                    const backendMetric = backendConfigs.find((bc: MetricConfig) => bc.name === metric.name);
                    return backendMetric ? { ...metric, enabled: backendMetric.enabled } : metric;
                });
                setConfigs(mergedConfigs);
            }
            // If backend is empty, keep the default AVAILABLE_METRICS
        } catch (error) {
            console.error("Failed to fetch config", error);
            // Keep default metrics on error
        }
    };

    const toggleMetric = async (name: string, enabled: boolean) => {
        // Update local state immediately
        setConfigs(prevConfigs =>
            prevConfigs.map(c => c.name === name ? { ...c, enabled } : c)
        );

        try {
            await axios.post(`http://localhost:8000/config?name=${name}&enabled=${enabled}`);
        } catch (error) {
            console.error("Failed to update config", error);
            // Revert on error
            setConfigs(prevConfigs =>
                prevConfigs.map(c => c.name === name ? { ...c, enabled: !enabled } : c)
            );
        }
    };

    return (
        <div className="max-w-4xl mx-auto">
            <h1 className="text-3xl font-bold text-black mb-8">Admin Console</h1>

            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                <div className="p-6 border-b border-gray-200">
                    <h2 className="text-xl font-semibold text-black">Metric Configuration</h2>
                    <p className="text-gray-700 text-sm mt-1">Enable or disable specific evaluation metrics.</p>
                </div>

                <div className="divide-y divide-gray-100">
                    {configs.map((config) => (
                        <div key={config.name} className="p-6 flex items-center justify-between hover:bg-gray-50">
                            <div>
                                <div className="font-medium text-black">{config.name}</div>
                                <div className="text-sm text-gray-700">{config.description}</div>
                                <div className="text-xs text-blue-600 mt-1 uppercase font-semibold">{config.framework}</div>
                            </div>

                            <label className="relative inline-flex items-center cursor-pointer">
                                <input
                                    type="checkbox"
                                    className="sr-only peer"
                                    checked={config.enabled}
                                    onChange={(e) => toggleMetric(config.name, e.target.checked)}
                                />
                                <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                            </label>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
