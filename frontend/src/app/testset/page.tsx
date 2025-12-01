"use client";

import { useState, useEffect } from "react";
import axios from "axios";
import { FileText, Download, Play, Loader2 } from "lucide-react";

interface Testset {
    id: number;
    name: string;
    created_at: string;
    samples: any[];
}

export default function TestsetPage() {
    const [collections, setCollections] = useState<string[]>([]);
    const [selectedCollection, setSelectedCollection] = useState("");
    const [count, setCount] = useState(5);
    const [generating, setGenerating] = useState(false);
    const [testsets, setTestsets] = useState<Testset[]>([]);
    const [selectedTestset, setSelectedTestset] = useState<Testset | null>(null);

    useEffect(() => {
        fetchCollections();
        fetchTestsets();
    }, []);

    const fetchCollections = async () => {
        try {
            const res = await axios.get("http://localhost:8000/rag/collections");
            setCollections(res.data.collections);
            if (res.data.collections.length > 0) setSelectedCollection(res.data.collections[0]);
        } catch (error) {
            console.error("Failed to fetch collections", error);
        }
    };

    const fetchTestsets = async () => {
        try {
            const res = await axios.get("http://localhost:8000/testsets");
            setTestsets(res.data);
        } catch (error) {
            console.error("Failed to fetch testsets", error);
        }
    };

    const handleGenerate = async () => {
        if (!selectedCollection) return;
        setGenerating(true);
        try {
            const res = await axios.post("http://localhost:8000/testset/generate", {
                collection_name: selectedCollection,
                count: count
            });
            fetchTestsets();
            setSelectedTestset(res.data.testset);
        } catch (error) {
            console.error("Failed to generate testset", error);
            alert("Failed to generate testset. Ensure documents are uploaded.");
        } finally {
            setGenerating(false);
        }
    };

    return (
        <div className="max-w-6xl mx-auto px-4 py-8 animate-fade-in">
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-gray-900">Testset Generator</h1>
                <p className="text-gray-500 mt-1">Automatically generate synthetic QA pairs from your documents</p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Generator Panel */}
                <div className="lg:col-span-1 space-y-6">
                    <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm">
                        <h2 className="text-lg font-semibold mb-4">Configuration</h2>

                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Source Collection</label>
                                <select
                                    value={selectedCollection}
                                    onChange={(e) => setSelectedCollection(e.target.value)}
                                    className="w-full p-2 border rounded-lg bg-white focus:ring-2 focus:ring-blue-500 outline-none"
                                >
                                    {collections.map(c => (
                                        <option key={c} value={c}>{c}</option>
                                    ))}
                                </select>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Number of Samples</label>
                                <input
                                    type="number"
                                    min="1"
                                    max="20"
                                    value={count}
                                    onChange={(e) => {
                                        const val = parseInt(e.target.value);
                                        setCount(isNaN(val) ? count : val);
                                    }}
                                    className="w-full p-2 border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                                />
                            </div>

                            <button
                                onClick={handleGenerate}
                                disabled={generating || !selectedCollection}
                                className="w-full py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 flex items-center justify-center gap-2 font-medium"
                            >
                                {generating ? (
                                    <>
                                        <Loader2 className="w-4 h-4 animate-spin" />
                                        Generating...
                                    </>
                                ) : (
                                    <>
                                        <Play className="w-4 h-4" />
                                        Generate Testset
                                    </>
                                )}
                            </button>
                        </div>
                    </div>

                    {/* History List */}
                    <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
                        <div className="p-4 border-b border-gray-200 bg-gray-50">
                            <h3 className="font-semibold text-gray-900">Generated Testsets</h3>
                        </div>
                        <div className="divide-y divide-gray-200 max-h-[400px] overflow-y-auto">
                            {testsets.map((ts) => (
                                <button
                                    key={ts.id}
                                    onClick={() => setSelectedTestset(ts)}
                                    className={`w-full p-4 text-left hover:bg-gray-50 transition-colors ${selectedTestset?.id === ts.id ? 'bg-blue-50 border-l-4 border-blue-600' : ''}`}
                                >
                                    <div className="font-medium text-gray-900 truncate">{ts.name}</div>
                                    <div className="text-xs text-gray-500 mt-1">
                                        {new Date(ts.created_at).toLocaleDateString()} • {ts.samples?.length || 0} samples
                                    </div>
                                </button>
                            ))}
                            {testsets.length === 0 && (
                                <div className="p-8 text-center text-gray-500 text-sm">No testsets found</div>
                            )}
                        </div>
                    </div>
                </div>

                {/* Preview Panel */}
                <div className="lg:col-span-2">
                    {selectedTestset ? (
                        <div className="bg-white rounded-xl border border-gray-200 shadow-sm h-full flex flex-col">
                            <div className="p-6 border-b border-gray-200 flex justify-between items-center">
                                <div>
                                    <h2 className="text-xl font-bold text-gray-900">{selectedTestset.name}</h2>
                                    <p className="text-sm text-gray-500">{selectedTestset.samples?.length} QA Pairs</p>
                                </div>
                                <button className="px-3 py-1.5 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 flex items-center gap-2">
                                    <Download className="w-4 h-4" />
                                    Export JSON
                                </button>
                            </div>
                            <div className="flex-1 overflow-y-auto p-6 space-y-4">
                                {selectedTestset.samples?.map((sample, idx) => (
                                    <div key={idx} className="p-4 bg-gray-50 rounded-lg border border-gray-100">
                                        <div className="mb-3">
                                            <span className="text-xs font-bold text-blue-600 uppercase tracking-wider">Question</span>
                                            <p className="text-gray-900 font-medium mt-1">{sample.question}</p>
                                        </div>
                                        <div className="mb-3">
                                            <span className="text-xs font-bold text-green-600 uppercase tracking-wider">Ground Truth</span>
                                            <p className="text-gray-800 mt-1">{sample.ground_truth}</p>
                                        </div>
                                        <div>
                                            <span className="text-xs font-bold text-gray-500 uppercase tracking-wider">Context</span>
                                            <div className="mt-1 text-sm text-gray-600 bg-white p-2 rounded border border-gray-200">
                                                {Array.isArray(sample.contexts) ? sample.contexts[0] : sample.contexts}
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    ) : (
                        <div className="bg-gray-50 rounded-xl border border-gray-200 border-dashed h-full flex flex-col items-center justify-center text-gray-400 p-12">
                            <FileText className="w-16 h-16 mb-4 opacity-20" />
                            <p>Select a testset to view details</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
