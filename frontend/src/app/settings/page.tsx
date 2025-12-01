"use client";

export const dynamic = 'force-dynamic';

import { useState, useEffect } from 'react';
import axios from 'axios';
import { Save, Loader2, CheckCircle, AlertCircle, AlertTriangle } from 'lucide-react';
import { GoogleLogo, AzureOpenAILogo, AWSBedrockLogo, OpenAILogo, GroqLogo, HuggingFaceLogo } from '@/components/ProviderLogos';

interface ModelConfig {
    api_key?: string;
    model_name?: string;
    endpoint?: string;
    api_version?: string;
    deployment_name?: string;
    aws_access_key_id?: string;
    aws_secret_access_key?: string;
    region_name?: string;
    model_id?: string;
}

interface SettingsConfig {
    active_provider: string;
    active_embedding_provider: string;
    providers: {
        [key: string]: ModelConfig;
    };
    embedding_providers: {
        [key: string]: ModelConfig;
    };
}

const PROVIDERS = [
    { id: 'google', name: 'Google Gemini', Logo: GoogleLogo, color: 'bg-blue-50 border-blue-200' },
    { id: 'azure', name: 'Azure OpenAI', Logo: AzureOpenAILogo, color: 'bg-cyan-50 border-cyan-200' },
    { id: 'aws', name: 'AWS Bedrock', Logo: AWSBedrockLogo, color: 'bg-emerald-50 border-emerald-200' },
    { id: 'groq', name: 'GROQ', Logo: GroqLogo, color: 'bg-purple-50 border-purple-200' },
    { id: 'openai', name: 'OpenAI', Logo: OpenAILogo, color: 'bg-green-50 border-green-200' },
];

export default function SettingsPage() {
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [config, setConfig] = useState<SettingsConfig>({
        active_provider: 'google',
        active_embedding_provider: 'google',
        providers: {
            google: { api_key: '', model_name: 'gemini-1.5-flash' },
            azure: { api_key: '', endpoint: '', deployment_name: '', api_version: '2023-05-15' },
            aws: { aws_access_key_id: '', aws_secret_access_key: '', region_name: 'us-east-1', model_id: 'anthropic.claude-3-sonnet-20240229-v1:0' },
            groq: { api_key: '', model_name: 'llama3-70b-8192' },
            openai: { api_key: '', model_name: 'gpt-4-turbo' },
        },
        embedding_providers: {
            google: { api_key: '', model_name: 'models/embedding-001' },
            aws: { aws_access_key_id: '', aws_secret_access_key: '', region_name: 'us-east-1', model_id: 'amazon.titan-embed-text-v1' },
            openai: { api_key: '', model_name: 'text-embedding-3-small' },
            huggingface: { model_name: 'all-MiniLM-L6-v2', api_key: '' },
        }
    });
    const [message, setMessage] = useState<{ type: 'success' | 'error' | 'warning', text: string } | null>(null);
    const [hasConfiguredKeys, setHasConfiguredKeys] = useState(false);

    useEffect(() => {
        fetchSettings();
    }, []);

    useEffect(() => {
        // Check if any provider has an API key
        const hasKeys = Object.values(config.providers).some(p => p.api_key && p.api_key !== '');
        setHasConfiguredKeys(hasKeys);
    }, [config]);

    const fetchSettings = async () => {
        try {
            const response = await axios.get('http://localhost:8000/settings');
            setConfig(response.data);
        } catch (error) {
            console.error('Failed to fetch settings:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        setSaving(true);
        setMessage(null);
        try {
            await axios.post('http://localhost:8000/settings', config);
            setMessage({ type: 'success', text: 'Settings saved successfully!' });
            setTimeout(() => setMessage(null), 3000);
        } catch (error) {
            console.error('Failed to save settings:', error);
            setMessage({ type: 'error', text: 'Failed to save settings. Please try again.' });
        } finally {
            setSaving(false);
        }
    };

    const updateProviderConfig = (provider: string, field: string, value: string) => {
        setConfig(prev => ({
            ...prev,
            providers: {
                ...prev.providers,
                [provider]: {
                    ...prev.providers[provider],
                    [field]: value
                }
            }
        }));
    };

    const updateEmbeddingProviderConfig = (provider: string, field: string, value: string) => {
        setConfig(prev => ({
            ...prev,
            embedding_providers: {
                ...prev.embedding_providers,
                [provider]: {
                    ...prev.embedding_providers?.[provider],
                    [field]: value
                }
            }
        }));
    };

    const maskApiKey = (key: string) => {
        if (!key || key === '') return '';
        if (key.includes('...')) return key; // Already masked from backend
        if (key.length <= 8) return '********';
        return `${key.slice(0, 4)}...${key.slice(-4)}`;
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-screen">
                <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
            </div>
        );
    }

    const EMBEDDING_PROVIDERS = [
        { id: 'google', name: 'Google Embeddings', Logo: GoogleLogo, color: 'bg-blue-50 border-blue-200' },
        { id: 'aws', name: 'AWS Bedrock', Logo: AWSBedrockLogo, color: 'bg-emerald-50 border-emerald-200' },
        { id: 'openai', name: 'OpenAI Embeddings', Logo: OpenAILogo, color: 'bg-green-50 border-green-200' },
        { id: 'huggingface', name: 'HuggingFace (Local)', Logo: HuggingFaceLogo, color: 'bg-yellow-50 border-yellow-200' },
    ];

    return (
        <div className="max-w-4xl mx-auto py-8 px-4">
            <div className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Model Configuration</h1>
                    <p className="text-gray-600 mt-1">Configure API keys and settings for LLM and Embedding providers.</p>
                </div>
                <button
                    onClick={handleSave}
                    disabled={saving}
                    className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
                >
                    {saving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                    Save Configuration
                </button>
            </div>

            {!hasConfiguredKeys && (
                <div className="mb-6 p-4 rounded-lg flex items-center gap-2 bg-yellow-50 text-yellow-800 border border-yellow-200">
                    <AlertTriangle className="w-5 h-5 flex-shrink-0" />
                    <p className="text-sm font-medium">Warning: No model providers configured. Please add at least one API key to enable evaluation features.</p>
                </div>
            )}

            {message && (
                <div className={`mb-6 p-4 rounded-lg flex items-center gap-2 ${message.type === 'success' ? 'bg-green-50 text-green-700 border border-green-200' :
                    message.type === 'error' ? 'bg-red-50 text-red-700 border border-red-200' :
                        'bg-yellow-50 text-yellow-700 border border-yellow-200'
                    }`}>
                    {message.type === 'success' ? <CheckCircle className="w-5 h-5" /> : <AlertCircle className="w-5 h-5" />}
                    {message.text}
                </div>
            )}

            <div className="space-y-8">
                {/* LLM Provider Section */}
                <section>
                    <h2 className="text-xl font-bold text-gray-900 mb-4">LLM Provider</h2>
                    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200 mb-6">
                        <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">Select Active Provider</h3>
                        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                            {PROVIDERS.map(provider => {
                                const Logo = provider.Logo;
                                return (
                                    <button
                                        key={provider.id}
                                        onClick={() => setConfig(prev => ({ ...prev, active_provider: provider.id }))}
                                        className={`p-4 rounded-lg border-2 text-left transition-all ${config.active_provider === provider.id
                                            ? 'border-blue-600 bg-blue-50 text-blue-700'
                                            : provider.color
                                            }`}
                                    >
                                        <div className="mb-2 flex justify-center"><Logo /></div>
                                        <div className="font-medium text-sm text-center">{provider.name}</div>
                                    </button>
                                );
                            })}
                        </div>
                    </div>

                    {/* LLM Provider Configuration */}
                    {PROVIDERS.filter(p => p.id === config.active_provider).map(provider => {
                        const providerConfig = config.providers[provider.id] || {};
                        const Logo = provider.Logo;

                        return (
                            <div key={provider.id} className="bg-white rounded-xl shadow-sm border-2 border-blue-200 ring-1 ring-blue-200">
                                <div className="p-6 border-b border-gray-100 bg-blue-50 rounded-t-xl">
                                    <h3 className="font-semibold text-gray-900 flex items-center gap-3">
                                        <span><Logo /></span>
                                        <span>{provider.name} Configuration</span>
                                        <span className="px-2 py-0.5 text-xs bg-blue-100 text-blue-700 rounded-full">Active</span>
                                    </h3>
                                </div>

                                <div className="p-6 grid gap-6 md:grid-cols-2">
                                    {provider.id !== 'aws' && (
                                        <div className="col-span-2">
                                            <label className="block text-sm font-medium text-gray-700 mb-1">API Key</label>
                                            <input
                                                type="text"
                                                value={providerConfig.api_key || ''}
                                                onChange={(e) => updateProviderConfig(provider.id, 'api_key', e.target.value)}
                                                placeholder={`Enter ${provider.name} API Key`}
                                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all font-mono text-sm"
                                            />
                                            {providerConfig.api_key && providerConfig.api_key.includes('...') && (
                                                <p className="text-xs text-gray-500 mt-1">Current: {maskApiKey(providerConfig.api_key)}</p>
                                            )}
                                        </div>
                                    )}

                                    {provider.id === 'azure' && (
                                        <>
                                            <div>
                                                <label className="block text-sm font-medium text-gray-700 mb-1">Endpoint URL</label>
                                                <input
                                                    type="text"
                                                    value={providerConfig.endpoint || ''}
                                                    onChange={(e) => updateProviderConfig(provider.id, 'endpoint', e.target.value)}
                                                    placeholder="https://your-resource.openai.azure.com/"
                                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                                                />
                                            </div>
                                            <div>
                                                <label className="block text-sm font-medium text-gray-700 mb-1">Deployment Name</label>
                                                <input
                                                    type="text"
                                                    value={providerConfig.deployment_name || ''}
                                                    onChange={(e) => updateProviderConfig(provider.id, 'deployment_name', e.target.value)}
                                                    placeholder="e.g., gpt-4-deployment"
                                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                                                />
                                            </div>
                                            <div>
                                                <label className="block text-sm font-medium text-gray-700 mb-1">API Version</label>
                                                <input
                                                    type="text"
                                                    value={providerConfig.api_version || ''}
                                                    onChange={(e) => updateProviderConfig(provider.id, 'api_version', e.target.value)}
                                                    placeholder="2023-05-15"
                                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                                                />
                                            </div>
                                        </>
                                    )}

                                    {provider.id === 'aws' ? (
                                        <>
                                            <div className="col-span-2">
                                                <label className="block text-sm font-medium text-gray-700 mb-1">AWS Access Key ID</label>
                                                <input
                                                    type="text"
                                                    value={providerConfig.aws_access_key_id || ''}
                                                    onChange={(e) => updateProviderConfig(provider.id, 'aws_access_key_id', e.target.value)}
                                                    placeholder="Enter AWS Access Key ID"
                                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none font-mono text-sm"
                                                />
                                            </div>
                                            <div className="col-span-2">
                                                <label className="block text-sm font-medium text-gray-700 mb-1">AWS Secret Access Key</label>
                                                <input
                                                    type="password"
                                                    value={providerConfig.aws_secret_access_key || ''}
                                                    onChange={(e) => updateProviderConfig(provider.id, 'aws_secret_access_key', e.target.value)}
                                                    placeholder="Enter AWS Secret Access Key"
                                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none font-mono text-sm"
                                                />
                                            </div>
                                            <div>
                                                <label className="block text-sm font-medium text-gray-700 mb-1">AWS Region</label>
                                                <input
                                                    type="text"
                                                    value={providerConfig.region_name || 'us-east-1'}
                                                    onChange={(e) => updateProviderConfig(provider.id, 'region_name', e.target.value)}
                                                    placeholder="e.g., us-east-1"
                                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                                                />
                                            </div>
                                            <div>
                                                <label className="block text-sm font-medium text-gray-700 mb-1">Model ID</label>
                                                <input
                                                    type="text"
                                                    value={providerConfig.model_id || ''}
                                                    onChange={(e) => updateProviderConfig(provider.id, 'model_id', e.target.value)}
                                                    placeholder="e.g., anthropic.claude-3-sonnet-20240229-v1:0"
                                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                                                />
                                            </div>
                                        </>
                                    ) : provider.id !== 'azure' && (
                                        <div>
                                            <label className="block text-sm font-medium text-gray-700 mb-1">Model Name</label>
                                            <input
                                                type="text"
                                                value={providerConfig.model_name || ''}
                                                onChange={(e) => updateProviderConfig(provider.id, 'model_name', e.target.value)}
                                                placeholder="e.g., gpt-4, gemini-pro"
                                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                                            />
                                        </div>
                                    )}
                                </div>
                            </div>
                        );
                    })}
                </section>

                <hr className="border-gray-200" />

                {/* Embedding Provider Section */}
                <section>
                    <h2 className="text-xl font-bold text-gray-900 mb-4">Embedding Provider</h2>
                    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200 mb-6">
                        <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">Select Active Provider</h3>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            {EMBEDDING_PROVIDERS.map(provider => {
                                const Logo = provider.Logo;
                                return (
                                    <button
                                        key={provider.id}
                                        onClick={() => setConfig(prev => ({ ...prev, active_embedding_provider: provider.id }))}
                                        className={`p-4 rounded-lg border-2 text-left transition-all ${config.active_embedding_provider === provider.id
                                            ? 'border-blue-600 bg-blue-50 text-blue-700'
                                            : provider.color
                                            }`}
                                    >
                                        <div className="mb-2 flex justify-center"><Logo /></div>
                                        <div className="font-medium text-sm text-center">{provider.name}</div>
                                    </button>
                                );
                            })}
                        </div>
                    </div>

                    {/* Embedding Provider Configuration */}
                    {EMBEDDING_PROVIDERS.filter(p => p.id === config.active_embedding_provider).map(provider => {
                        const providerConfig = config.embedding_providers?.[provider.id] || {};
                        const Logo = provider.Logo;

                        return (
                            <div key={provider.id} className="bg-white rounded-xl shadow-sm border-2 border-blue-200 ring-1 ring-blue-200">
                                <div className="p-6 border-b border-gray-100 bg-blue-50 rounded-t-xl">
                                    <h3 className="font-semibold text-gray-900 flex items-center gap-3">
                                        <span><Logo /></span>
                                        <span>{provider.name} Configuration</span>
                                        <span className="px-2 py-0.5 text-xs bg-blue-100 text-blue-700 rounded-full">Active</span>
                                    </h3>
                                </div>

                                <div className="p-6 grid gap-6 md:grid-cols-2">
                                    {provider.id !== 'huggingface' && (
                                        <div className="col-span-2">
                                            <label className="block text-sm font-medium text-gray-700 mb-1">API Key</label>
                                            <input
                                                type="text"
                                                value={providerConfig.api_key || ''}
                                                onChange={(e) => updateEmbeddingProviderConfig(provider.id, 'api_key', e.target.value)}
                                                placeholder={`Enter ${provider.name} API Key`}
                                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all font-mono text-sm"
                                            />
                                            {providerConfig.api_key && providerConfig.api_key.includes('...') && (
                                                <p className="text-xs text-gray-500 mt-1">Current: {maskApiKey(providerConfig.api_key)}</p>
                                            )}
                                            <p className="text-xs text-gray-500 mt-2">
                                                Leave blank to use the same API key as the LLM provider (if applicable).
                                            </p>
                                        </div>
                                    )}

                                    <div>
                                        <label className="block text-sm font-medium text-gray-700 mb-1">Model Name</label>
                                        <input
                                            type="text"
                                            value={providerConfig.model_name || ''}
                                            onChange={(e) => updateEmbeddingProviderConfig(provider.id, 'model_name', e.target.value)}
                                            placeholder="e.g., text-embedding-3-small"
                                            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                                        />
                                    </div>
                                </div>
                            </div>
                        );
                    })}
                </section>
            </div>
        </div>
    );
}
