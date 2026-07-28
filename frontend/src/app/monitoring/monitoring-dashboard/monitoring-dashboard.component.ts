import { Component, OnInit } from '@angular/core';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-monitoring-dashboard',
  templateUrl: './monitoring-dashboard.component.html',
  styleUrls: ['./monitoring-dashboard.component.scss']
})
export class MonitoringDashboardComponent implements OnInit {
  models: any[] = [];
  selectedModel: any;
  selectedVersion: any;
  metrics: any;
  loading = false;
  error: string | null = null;
  loadingMetrics = false;

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadModels();
  }

  loadModels() {
    this.loading = true;
    this.error = null;
    this.apiService.getModels().subscribe({
      next: (data) => {
        this.models = data;
        this.loading = false;
        if (this.models.length > 0) {
          this.selectModel(this.models[0]);
        }
      },
      error: (err) => {
        this.error = 'Failed to load models';
        this.loading = false;
      }
    });
  }

  selectModel(model: any) {
    this.selectedModel = model;
    this.selectedVersion = null;
    this.metrics = null;
    if (model.versions && model.versions.length > 0) {
      this.selectVersion(model.versions[0]);
    }
  }

  selectVersion(version: any) {
    this.selectedVersion = version;
    this.loadMetrics();
  }

  loadMetrics() {
    if (!this.selectedModel || !this.selectedVersion) return;

    this.loadingMetrics = true;
    this.error = null;

    this.apiService.getMetrics(this.selectedModel.id, this.selectedVersion.id, 'production').subscribe({
      next: (data) => {
        this.metrics = data;
        this.loadingMetrics = false;
      },
      error: (err) => {
        this.loadingMetrics = false;
      }
    });
  }

  getMetricHealth(value: any, type: string): string {
    if (value === null || value === undefined) return 'unknown';

    switch (type) {
      case 'error_rate':
        if (value < 0.01) return 'healthy';
        if (value < 0.05) return 'warning';
        return 'error';
      case 'availability':
        if (value > 0.99) return 'healthy';
        if (value > 0.95) return 'warning';
        return 'error';
      case 'drift_score':
        if (value < 0.1) return 'healthy';
        if (value < 0.2) return 'warning';
        return 'error';
      case 'quality_score':
        if (value > 0.9) return 'healthy';
        if (value > 0.8) return 'warning';
        return 'error';
      default:
        return 'unknown';
    }
  }

  formatMetric(value: any, type: string): string {
    if (value === null || value === undefined) return 'N/A';

    switch (type) {
      case 'latency_ms':
        return `${value.toFixed(2)}ms`;
      case 'throughput':
        return `${Math.round(value)}/min`;
      case 'error_rate':
        return `${(value * 100).toFixed(2)}%`;
      case 'quality_score':
      case 'drift_score':
      case 'availability':
        return `${(value * 100).toFixed(2)}%`;
      default:
        return value.toString();
    }
  }
}
