/**
 * Models Page - List all AI models
 * 
 * Displays user's registered AI models with:
 * - Model cards (local and cloud)
 * - Filtering by model type
 * - Pagination
 * - Actions (view, edit, delete)
 */

'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useModelStore } from '@/store/modelStore';
import { MODEL_TYPE_LABELS, ModelType, formatModelSize } from '@/types/model';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { useToast } from '@/hooks/use-toast';

export default function ModelsPage() {
  const { models, total, isLoading, error, fetchModels, deleteModel, clearError } = useModelStore();
  const { toast } = useToast();
  const [filterType, setFilterType] = useState<ModelType | ''>('');

  // Fetch models on mount
  useEffect(() => {
    fetchModels({ model_type: filterType || undefined });
  }, [filterType]);

  // Show error toast
  useEffect(() => {
    if (error) {
      toast({
        title: 'Error',
        description: error,
        variant: 'destructive',
      });
      clearError();
    }
  }, [error]);

  const handleDelete = async (id: number, name: string) => {
    if (!confirm(`Delete model "${name}"?`)) return;

    try {
      await deleteModel(id);
      toast({
        title: 'Success',
        description: `Model "${name}" deleted`,
      });
    } catch (error) {
      // Error already shown via store
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">AI Models</h1>
        <p className="text-muted-foreground">
          Manage your local and cloud AI models
        </p>
      </div>

      {/* Actions */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
        {/* Filter */}
        <div className="flex items-center gap-2">
          <label htmlFor="filter" className="text-sm font-medium">
            Filter:
          </label>
          <select
            id="filter"
            value={filterType}
            onChange={(e) => setFilterType(e.target.value as ModelType | '')}
            className="px-3 py-2 border rounded-md"
          >
            <option value="">All Types</option>
            {Object.entries(MODEL_TYPE_LABELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </div>

        {/* Add Button */}
        <Link href="/dashboard/models/new">
          <Button>+ Add Model</Button>
        </Link>
      </div>

      {/* Model Count */}
      <div className="mb-4 text-sm text-muted-foreground">
        {total} model{total !== 1 ? 's' : ''} found
      </div>

      {/* Loading State */}
      {isLoading && (
        <div className="text-center py-12">
          <p className="text-muted-foreground">Loading models...</p>
        </div>
      )}

      {/* Empty State */}
      {!isLoading && models.length === 0 && (
        <Card className="p-12 text-center">
          <p className="text-muted-foreground mb-4">
            No models found. Add your first AI model to get started!
          </p>
          <Link href="/dashboard/models/new">
            <Button>+ Add Model</Button>
          </Link>
        </Card>
      )}

      {/* Model Grid */}
      {!isLoading && models.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {models.map((model) => (
            <Card key={model.id} className="p-6 hover:shadow-lg transition-shadow">
              {/* Model Header */}
              <div className="mb-4">
                <div className="flex items-start justify-between mb-2">
                  <h3 className="text-lg font-semibold">{model.name}</h3>
                  <span
                    className={`px-2 py-1 text-xs rounded ${
                      model.is_active
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    {model.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                <p className="text-sm text-muted-foreground">
                  {MODEL_TYPE_LABELS[model.model_type]}
                </p>
              </div>

              {/* Model Details */}
              <div className="space-y-2 mb-4 text-sm">
                {model.model_size && (
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Size:</span>
                    <span>{formatModelSize(model.model_size)}</span>
                  </div>
                )}
                {model.quantization && (
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Quantization:</span>
                    <span className="font-mono">{model.quantization}</span>
                  </div>
                )}
                {model.context_window && (
                  <div className="flex justify-between">
                    <span className="text-muted-foreground">Context:</span>
                    <span>{model.context_window.toLocaleString()} tokens</span>
                  </div>
                )}
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Path:</span>
                  <span className="truncate ml-2 max-w-[200px]" title={model.model_path}>
                    {model.model_path}
                  </span>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2">
                <Button variant="outline" size="sm" className="flex-1" asChild>
                  <Link href={`/dashboard/models/${model.id}`}>View</Link>
                </Button>
                <Button
                  variant="destructive"
                  size="sm"
                  onClick={() => handleDelete(model.id, model.name)}
                >
                  Delete
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
