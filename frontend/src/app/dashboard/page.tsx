"use client";

export const dynamic = 'force-dynamic';

import { useEffect, useState } from "react";
import axios from "axios";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  LineChart,
  Line,
  Legend,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts';
import { ChevronDown, ChevronUp, ExternalLink, X, Copy, Check, AlertCircle, LayoutDashboard, FileText, Clock, DollarSign, Activity, Filter, Download, ChevronRight, Info } from "lucide-react";

interface EvaluationResult {
  id: number;
  timestamp: string;
  application_name: string;
  query: string;
  response: string;
  metrics: Record<string, number>;
  framework: string;
  context?: string[];
  ground_truth?: string;
  latency_ms?: number;
  generation_tokens?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_cost: number;
  };
  evaluation_tokens?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_cost: number;
  };
  token_usage?: {  // DEPRECATED: kept for backward compatibility
    prompt_tokens: number;
    completion_tokens: number;
    total_cost: number;
  };
}

interface MetricStats {
  name: string;
  count: number;
  avgScore: number;
  minScore: number;
  maxScore: number;
}

export default function Dashboard() {
  const [results, setResults] = useState<EvaluationResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedResult, setSelectedResult] = useState<EvaluationResult | null>(null);
  const [copiedText, setCopiedText] = useState<string | null>(null);
  const [expandedContexts, setExpandedContexts] = useState<Set<number>>(new Set());
  const [toast, setToast] = useState<{ message: string; show: boolean }>({ message: '', show: false });
  const [expandedDefinitions, setExpandedDefinitions] = useState<boolean>(false);
  const [filterApp, setFilterApp] = useState<string>('');
  const [filterFramework, setFilterFramework] = useState<string>('');
  const [error, setError] = useState<string>("");

  useEffect(() => {
    fetchResults();
  }, []);

  const fetchResults = async () => {
    try {
      const res = await axios.get("http://localhost:8000/results");
      const sortedResults = res.data.sort((a: EvaluationResult, b: EvaluationResult) =>
        new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
      );
      setResults(sortedResults);
      setError("");
    } catch (error) {
      console.error("Failed to fetch results", error);
      setError("Failed to connect to backend. Please check if the server is running.");
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.7) return "#16a34a"; // green-600
    if (score >= 0.4) return "#ca8a04"; // yellow-600
    return "#dc2626"; // red-600
  };

  // Calculate statistics
  const totalEvaluations = results.length;
  const avgScore = results.length > 0
    ? results.reduce((acc, r) => {
      const scores = Object.values(r.metrics).filter(v => typeof v === 'number') as number[];
      return acc + (scores.length ? scores.reduce((a, b) => a + b, 0) / scores.length : 0);
    }, 0) / results.length
    : 0;

  // Recent Activity: already sorted by timestamp descending from fetchResults
  const recentEvaluations = results.slice(0, 5);

  // Prepare data for charts
  const prepareChartData = (metrics: Record<string, number>) => {
    return Object.entries(metrics)
      .filter(([_, value]) => typeof value === 'number' && !isNaN(value))
      .map(([key, value]) => ({
        name: key,
        score: value,
        fill: getScoreColor(value)
      }));
  };

  const prepareTrendData = (data: EvaluationResult[]) => {
    // Group by date (DD/MM) and avg scores
    return data.slice().reverse().map(r => ({
      date: new Date(r.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      ...r.metrics
    }));
  };

  const getFilteredResults = () => {
    return results.filter(r => {
      const appMatch = !filterApp || r.application_name.toLowerCase().includes(filterApp.toLowerCase());
      const frameworkMatch = !filterFramework || r.framework === filterFramework;
      return appMatch && frameworkMatch;
    });
  };

  const showToast = (message: string) => {
    setToast({ message, show: true });
    setTimeout(() => setToast({ message: '', show: false }), 3000);
  };

  const exportToCSV = () => {
    const filtered = getFilteredResults();
    if (filtered.length === 0) {
      showToast('No data to export');
      return;
    }

    const headers = [
      'Timestamp', 'Application', 'Framework', 'Query', 'Response',
      'Latency (ms)',
      'Gen Prompt Tokens', 'Gen Completion Tokens', 'Gen Cost',
      'Eval Prompt Tokens', 'Eval Completion Tokens', 'Eval Cost',
      'Total Cost',
      ...Object.keys(filtered[0]?.metrics || {})
    ];

    const rows = filtered.map(r => [
      new Date(r.timestamp).toLocaleString(),
      r.application_name,
      r.framework,
      `"${r.query.replace(/"/g, '""')}"`,
      `"${r.response.replace(/"/g, '""')}"`,
      r.latency_ms?.toFixed(0) || '',
      r.generation_tokens?.prompt_tokens || '',
      r.generation_tokens?.completion_tokens || '',
      r.generation_tokens?.total_cost?.toFixed(6) || '',
      r.evaluation_tokens?.prompt_tokens || '',
      r.evaluation_tokens?.completion_tokens || '',
      r.evaluation_tokens?.total_cost?.toFixed(6) || '',
      ((r.generation_tokens?.total_cost || 0) + (r.evaluation_tokens?.total_cost || 0)).toFixed(6),
      ...Object.values(r.metrics)
    ]);

    const csv = [headers, ...rows].map(row => row.join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `evaluations_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    showToast('Exported to CSV');
  };

  const prepareRadarData = (data: EvaluationResult[]) => {
    if (data.length === 0) return [];

    const metricSums: Record<string, number> = {};
    const metricCounts: Record<string, number> = {};

    data.forEach(result => {
      Object.entries(result.metrics).forEach(([key, value]) => {
        metricSums[key] = (metricSums[key] || 0) + value;
        metricCounts[key] = (metricCounts[key] || 0) + 1;
      });
    });

    return Object.entries(metricSums).map(([key, sum]) => ({
      metric: key.replace(/_/g, ' '),
      value: Number((sum / metricCounts[key]).toFixed(2)),
      fullMark: 1
    }));
  };

  // Copy to clipboard function
  const copyToClipboard = async (text: string, label: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedText(label);
      setToast({ message: `${label} copied to clipboard!`, show: true });
      setTimeout(() => setCopiedText(null), 2000);
      setTimeout(() => setToast({ message: '', show: false }), 3000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  // Toggle context expansion
  const toggleContext = (index: number) => {
    const newExpanded = new Set(expandedContexts);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedContexts(newExpanded);
  };

  // Metric definitions mapping
  const metricDefinitions: Record<string, { title: string, desc: string, how: string }> = {
    faithfulness: {
      title: "Faithfulness (Hallucination)",
      desc: "Measures if the answer is derived purely from the context.",
      how: "Checks if all claims in the answer can be inferred from the given context. Low score = Hallucination."
    },
    answer_relevancy: {
      title: "Answer Relevance",
      desc: "Measures how relevant the answer is to the query.",
      how: "Generates synthetic questions from the answer and compares them to the original query."
    },
    context_precision: {
      title: "Context Precision",
      desc: "Measures if the relevant chunks are ranked higher in the context.",
      how: "Evaluates the ordering of retrieved context chunks."
    },
    context_recall: {
      title: "Context Recall",
      desc: "Measures if the retrieved context contains the ground truth.",
      how: "Checks if the ground truth answer can be found in the retrieved context."
    },
    answer_correctness: {
      title: "Answer Correctness",
      desc: "Measures accuracy of answer compared to ground truth.",
      how: "Semantically compares the generated answer with the ground truth."
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mb-4"></div>
          <p className="text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-fade-in pb-20">
      {/* Toast Notification */}
      {toast.show && (
        <div className="fixed bottom-4 right-4 bg-green-600 text-white px-4 py-2 rounded-lg shadow-lg flex items-center gap-2 animate-in slide-in-from-bottom-5 z-50">
          <Check className="w-4 h-4" />
          {toast.message}
        </div>
      )}

      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 mt-1">Overview of your LLM application performance</p>
        </div>
        <div className="text-gray-300">
          <LayoutDashboard className="w-8 h-8" />
        </div>
      </div>

      {/* Error Banner */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-xl flex items-center justify-between">
          <div className="flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-red-600" />
            <div>
              <p className="font-semibold text-red-900">Connection Error</p>
              <p className="text-sm text-red-700">{error}</p>
            </div>
          </div>
          <button
            onClick={fetchResults}
            className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
          >
            Retry
          </button>
        </div>
      )}

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {[
          { label: "Total Evaluations", value: results.length, icon: FileText, color: "bg-blue-50 text-blue-600" },
          { label: "Avg. Latency", value: results.length > 0 ? `${(results.reduce((acc, curr) => acc + (curr.latency_ms || 0), 0) / results.length).toFixed(0)}ms` : "0ms", icon: Clock, color: "bg-purple-50 text-purple-600" },
          { label: "Total Cost", value: results.length > 0 ? `$${results.reduce((acc, curr) => acc + (curr.token_usage?.total_cost || 0), 0).toFixed(4)}` : "$0.0000", icon: DollarSign, color: "bg-green-50 text-green-600" },
          {
            label: "Success Rate",
            value: results.length > 0
              ? `${(results.filter(r => {
                const scores = Object.values(r.metrics || {});
                if (scores.length === 0) return false;
                const avg = scores.reduce((a, b) => a + b, 0) / scores.length;
                return avg >= 0.7;
              }).length / results.length * 100).toFixed(1)}%`
              : "0%",
            icon: Activity,
            color: "bg-orange-50 text-orange-600"
          },
        ].map((stat, index) => (
          <div key={index} className="bg-white p-6 rounded-xl shadow-sm border border-gray-200 hover:shadow-md transition-shadow card-hover group">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">{stat.label}</p>
                <p className="text-2xl font-bold text-gray-900 mt-1 group-hover:scale-105 transition-transform origin-left">{stat.value}</p>
              </div>
              <div className={`p-3 rounded-lg ${stat.color} group-hover:rotate-12 transition-transform`}>
                <stat.icon className="w-6 h-6" />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Trend Chart */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200 card-hover">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Score Trend</h2>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={prepareTrendData(results)}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 1]} tick={{ fontSize: 12 }} />
                <Tooltip
                  contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                />
                <Legend />
                {Object.keys(results[0]?.metrics || {}).map((metricKey, index) => (
                  <Line
                    key={metricKey}
                    type="monotone"
                    dataKey={metricKey}
                    stroke={['#2563eb', '#16a34a', '#ef4444', '#eab308', '#8b5cf6'][index % 5]}
                    strokeWidth={2}
                    dot={false}
                    name={metricKey.replace(/_/g, ' ')}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Radar Chart */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200 card-hover">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Metric Distribution</h2>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart cx="50%" cy="50%" outerRadius="80%" data={prepareRadarData(results)}>
                <PolarGrid />
                <PolarAngleAxis dataKey="metric" tick={{ fontSize: 12, fill: '#4b5563' }} />
                <PolarRadiusAxis angle={30} domain={[0, 1]} tick={false} />
                <Radar name="Average" dataKey="value" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.5} />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Two Column Layout: Recent Activity (30%) + All Evaluations (70%) */}
      <div className="grid grid-cols-1 lg:grid-cols-10 gap-6 mt-8">
        {/* Left Column: Recent Activity (30%) */}
        <div className="lg:col-span-3 bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col h-[600px]">
          <div className="p-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Recent Activity</h2>
          </div>
          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            {recentEvaluations.map((result) => (
              <div key={result.id} className="p-4 bg-gray-50 rounded-lg border border-gray-100 card-hover">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-medium text-blue-600 bg-blue-50 px-2 py-1 rounded-full">
                    {result.application_name}
                  </span>
                  <div className="text-right">
                    <span className="text-xs text-gray-500 block">
                      {new Date(result.timestamp).toLocaleString()}
                    </span>
                    {result.latency_ms && (
                      <span className="text-xs font-medium text-purple-600 block mt-0.5">
                        {result.latency_ms.toFixed(0)}ms • $
                        {(
                          (result.generation_tokens?.total_cost || 0) +
                          (result.evaluation_tokens?.total_cost || 0) ||
                          result.token_usage?.total_cost || 0
                        ).toFixed(5)}
                      </span>
                    )}
                  </div>
                </div>
                <p className="text-sm font-medium text-gray-900 mb-1 line-clamp-1">{result.query}</p>
                <div className="flex gap-2 mt-3">
                  {Object.entries(result.metrics).slice(0, 3).map(([key, value]) => (
                    <div key={key} className="flex flex-col">
                      <span className="text-[10px] text-gray-500 uppercase">{key.split('_')[0]}</span>
                      <span className={`text-sm font-bold ${value >= 0.8 ? 'text-green-600' : value >= 0.5 ? 'text-yellow-600' : 'text-red-600'}`}>
                        {value.toFixed(2)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
            {results.length === 0 && (
              <div className="text-center py-10">
                <p className="text-gray-500">No recent activity</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: All Evaluations Table (70%) */}
        <div className="lg:col-span-7 bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col h-[600px]">
          <div className="p-4 border-b border-gray-200 flex justify-between items-center">
            <h2 className="text-lg font-semibold text-gray-900">All Evaluations</h2>
            <div className="flex gap-2">
              <button
                onClick={() => {
                  const app = prompt('Filter by application name (leave empty for all):');
                  if (app !== null) setFilterApp(app);
                }}
                className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
                title="Filter evaluations"
              >
                <Filter className="w-5 h-5" />
              </button>
              <button
                onClick={exportToCSV}
                className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
                title="Export to CSV"
              >
                <Download className="w-5 h-5" />
              </button>
            </div>
          </div>
          <div className="flex-1 overflow-auto">
            <table className="w-full text-left">
              <thead className="bg-gray-50 sticky top-0 z-10">
                <tr>
                  <th className="px-6 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Timestamp</th>
                  <th className="px-6 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Query</th>
                  <th className="px-6 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Metrics</th>
                  <th className="px-6 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {getFilteredResults().map((result) => (
                  <tr key={result.id} className="hover:bg-gray-50 transition-colors group">
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {new Date(result.timestamp).toLocaleString()}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-900 max-w-xs truncate">
                      {result.query}
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex flex-wrap gap-2">
                        {Object.entries(result.metrics).slice(0, 3).map(([key, value]) => (
                          <span
                            key={key}
                            className={`px-2 py-1 rounded text-xs font-medium ${value >= 0.8 ? 'bg-green-100 text-green-800' :
                              value >= 0.5 ? 'bg-yellow-100 text-yellow-800' :
                                'bg-red-100 text-red-800'
                              }`}
                          >
                            {key.split('_')[0]}: {value.toFixed(2)}
                          </span>
                        ))}
                        {Object.keys(result.metrics).length > 3 && (
                          <span className="px-2 py-1 rounded text-xs font-medium bg-gray-100 text-gray-600">
                            +{Object.keys(result.metrics).length - 3}
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <button
                        onClick={() => setSelectedResult(result)}
                        className="text-blue-600 hover:text-blue-900 font-medium flex items-center gap-1 transition-colors"
                      >
                        View Details <ChevronRight className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
                {results.length === 0 && (
                  <tr>
                    <td colSpan={4} className="px-6 py-10 text-center text-gray-500">
                      No evaluations found
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Details Modal */}
      {selectedResult && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 backdrop-blur-sm">
          <div className="bg-white rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] overflow-hidden flex flex-col animate-in fade-in zoom-in duration-200">

            {/* Modal Header */}
            <div className="p-6 border-b border-gray-200 flex justify-between items-center bg-gray-50">
              <div>
                <h3 className="text-xl font-bold text-gray-900">Evaluation Details</h3>
                <p className="text-sm text-gray-500 mt-1">
                  ID: {selectedResult.id} • {new Date(selectedResult.timestamp).toLocaleString()}
                </p>
              </div>
              <button
                onClick={() => setSelectedResult(null)}
                className="p-2 hover:bg-gray-200 rounded-full transition-colors"
              >
                <X className="w-6 h-6 text-gray-500" />
              </button>
            </div>

            {/* Modal Content */}
            <div className="flex-1 overflow-auto p-3 space-y-3">

              {/* Metrics Graph */}
              <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
                <h4 className="text-sm font-semibold text-gray-700 mb-4 uppercase tracking-wider">Metric Scores</h4>
                <div className="h-64 w-full mb-6">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={prepareChartData(selectedResult.metrics)} layout="vertical" margin={{ left: 40 }}>
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                      <XAxis type="number" domain={[0, 1]} />
                      <YAxis dataKey="name" type="category" width={150} tick={{ fontSize: 12 }} />
                      <Tooltip
                        cursor={{ fill: 'transparent' }}
                        contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                      />
                      <Bar dataKey="score" radius={[0, 4, 4, 0]} barSize={32}>
                        {prepareChartData(selectedResult.metrics).map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.fill} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                {/* Metric Explanations - Collapsible & Filtered */}
                <div className="bg-gray-50 p-4 rounded-lg border border-gray-100">
                  <button
                    onClick={() => setExpandedDefinitions(!expandedDefinitions)}
                    className="flex items-center justify-between w-full text-left mb-2"
                  >
                    <h5 className="font-semibold text-sm text-gray-900 flex items-center gap-2">
                      <Info className="w-4 h-4 text-blue-500" />
                      Metric Definitions
                    </h5>
                    {expandedDefinitions ? <ChevronUp className="w-4 h-4 text-gray-500" /> : <ChevronDown className="w-4 h-4 text-gray-500" />}
                  </button>

                  {expandedDefinitions && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4 animate-in slide-in-from-top-2">
                      {Object.keys(selectedResult.metrics).map(metricName => {
                        const def = metricDefinitions[metricName];
                        if (!def) return null;
                        return (
                          <div key={metricName}>
                            <h5 className="font-semibold text-sm text-gray-900 mb-1">{def.title}</h5>
                            <p className="text-xs text-gray-600">
                              {def.desc}
                              <span className="font-medium text-blue-600 block mt-0.5">How it's measured: {def.how}</span>
                            </p>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              </div>

              {/* Token Usage Section */}
              {(selectedResult.generation_tokens || selectedResult.evaluation_tokens || selectedResult.token_usage) && (
                <div className="bg-purple-50 p-4 rounded-xl border border-purple-100 shadow-sm">
                  <h4 className="text-sm font-semibold text-purple-900 mb-3 uppercase tracking-wider flex items-center gap-2">
                    <Activity className="w-4 h-4" /> Token Utilization
                  </h4>

                  <div className="space-y-4">
                    {/* Generation Tokens (LLM Response) */}
                    {selectedResult.generation_tokens && (
                      <div>
                        <p className="text-xs font-semibold text-purple-700 mb-2 uppercase">Generation (LLM Response)</p>
                        <div className="grid grid-cols-3 gap-3">
                          <div className="bg-white p-2 rounded-lg border border-purple-100">
                            <p className="text-xs text-gray-500">Prompt</p>
                            <p className="text-base font-bold text-gray-900">{selectedResult.generation_tokens.prompt_tokens}</p>
                          </div>
                          <div className="bg-white p-2 rounded-lg border border-purple-100">
                            <p className="text-xs text-gray-500">Completion</p>
                            <p className="text-base font-bold text-gray-900">{selectedResult.generation_tokens.completion_tokens}</p>
                          </div>
                          <div className="bg-white p-2 rounded-lg border border-purple-100">
                            <p className="text-xs text-gray-500">Cost</p>
                            <p className="text-base font-bold text-green-600">${selectedResult.generation_tokens.total_cost.toFixed(5)}</p>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Evaluation Tokens (Metric Calculation) */}
                    {selectedResult.evaluation_tokens && (
                      <div>
                        <p className="text-xs font-semibold text-purple-700 mb-2 uppercase">Evaluation (Metrics)</p>
                        <div className="grid grid-cols-3 gap-3">
                          <div className="bg-white p-2 rounded-lg border border-purple-100">
                            <p className="text-xs text-gray-500">Prompt</p>
                            <p className="text-base font-bold text-gray-900">{selectedResult.evaluation_tokens.prompt_tokens}</p>
                          </div>
                          <div className="bg-white p-2 rounded-lg border border-purple-100">
                            <p className="text-xs text-gray-500">Completion</p>
                            <p className="text-base font-bold text-gray-900">{selectedResult.evaluation_tokens.completion_tokens}</p>
                          </div>
                          <div className="bg-white p-2 rounded-lg border border-purple-100">
                            <p className="text-xs text-gray-500">Cost</p>
                            <p className="text-base font-bold text-green-600">${selectedResult.evaluation_tokens.total_cost.toFixed(5)}</p>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Fallback for old token_usage format */}
                    {!selectedResult.generation_tokens && !selectedResult.evaluation_tokens && selectedResult.token_usage && (
                      <div className="grid grid-cols-3 gap-3">
                        <div className="bg-white p-3 rounded-lg border border-purple-100">
                          <p className="text-xs text-gray-500 uppercase">Prompt Tokens</p>
                          <p className="text-lg font-bold text-gray-900">{selectedResult.token_usage.prompt_tokens}</p>
                        </div>
                        <div className="bg-white p-3 rounded-lg border border-purple-100">
                          <p className="text-xs text-gray-500 uppercase">Completion Tokens</p>
                          <p className="text-lg font-bold text-gray-900">{selectedResult.token_usage.completion_tokens}</p>
                        </div>
                        <div className="bg-white p-3 rounded-lg border border-purple-100">
                          <p className="text-xs text-gray-500 uppercase">Total Cost</p>
                          <p className="text-lg font-bold text-green-600">${selectedResult.token_usage.total_cost.toFixed(5)}</p>
                        </div>
                      </div>
                    )}

                    {/* Total Combined Cost */}
                    {(selectedResult.generation_tokens || selectedResult.evaluation_tokens) && (
                      <div className="pt-3 border-t border-purple-200">
                        <div className="flex justify-between items-center">
                          <p className="text-sm font-semibold text-purple-900 uppercase">Total Combined Cost</p>
                          <p className="text-xl font-bold text-green-600">
                            ${((selectedResult.generation_tokens?.total_cost || 0) + (selectedResult.evaluation_tokens?.total_cost || 0)).toFixed(5)}
                          </p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              )}

              {/* Q&A Content */}
              <div className="grid grid-cols-1 gap-6">
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wider">Query</h4>
                    <button
                      onClick={() => copyToClipboard(selectedResult?.query || '', 'Query')}
                      className="text-gray-500 hover:text-blue-600 transition-colors p-1"
                      title="Copy to clipboard"
                    >
                      {copiedText === 'Query' ? <Check className="w-4 h-4 text-green-600" /> : <Copy className="w-4 h-4" />}
                    </button>
                  </div>
                  <div className="p-4 bg-blue-50 rounded-lg text-gray-900 border border-blue-100">
                    {selectedResult?.query}
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wider">Response</h4>
                    <button
                      onClick={() => copyToClipboard(selectedResult?.response || '', 'Response')}
                      className="text-gray-500 hover:text-blue-600 transition-colors p-1"
                      title="Copy to clipboard"
                    >
                      {copiedText === 'Response' ? <Check className="w-4 h-4 text-green-600" /> : <Copy className="w-4 h-4" />}
                    </button>
                  </div>
                  <div className="p-4 bg-gray-50 rounded-lg text-gray-900 border border-gray-200 whitespace-pre-wrap">
                    {selectedResult?.response}
                  </div>
                </div>

                {selectedResult?.ground_truth && (
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wider">Ground Truth</h4>
                      <button
                        onClick={() => copyToClipboard(selectedResult?.ground_truth || '', 'Ground Truth')}
                        className="text-gray-500 hover:text-blue-600 transition-colors p-1"
                        title="Copy to clipboard"
                      >
                        {copiedText === 'Ground Truth' ? <Check className="w-4 h-4 text-green-600" /> : <Copy className="w-4 h-4" />}
                      </button>
                    </div>
                    <div className="p-4 bg-green-50 rounded-lg text-gray-900 border border-green-100">
                      {selectedResult?.ground_truth}
                    </div>
                  </div>
                )}

                {selectedResult?.context && selectedResult.context.length > 0 && (
                  <div className="space-y-2">
                    <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wider">Retrieved Context</h4>
                    <div className="space-y-2">
                      {selectedResult.context.map((ctx, idx) => {
                        const isExpanded = expandedContexts.has(idx);
                        const isLong = ctx.length > 200;
                        const displayText = isLong && !isExpanded ? ctx.substring(0, 200) + '...' : ctx;

                        return (
                          <div key={idx} className="bg-yellow-50 rounded-lg border border-yellow-100 overflow-hidden">
                            <div className="p-3">
                              <div className="flex justify-between items-start mb-1">
                                <span className="font-bold text-yellow-700 block">Chunk {idx + 1}</span>
                                <div className="flex gap-2">
                                  {isLong && (
                                    <button
                                      onClick={() => toggleContext(idx)}
                                      className="text-yellow-700 hover:text-yellow-900 transition-colors text-xs flex items-center gap-1"
                                    >
                                      {isExpanded ? <><ChevronUp className="w-3 h-3" /> Collapse</> : <><ChevronDown className="w-3 h-3" /> Expand</>}
                                    </button>
                                  )}
                                  <button
                                    onClick={() => copyToClipboard(ctx, `Context ${idx + 1}`)}
                                    className="text-yellow-700 hover:text-yellow-900 transition-colors"
                                    title="Copy to clipboard"
                                  >
                                    {copiedText === `Context ${idx + 1}` ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                                  </button>
                                </div>
                              </div>
                              <p className="text-sm text-gray-800 whitespace-pre-wrap">{displayText}</p>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
