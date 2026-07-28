import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-deployment-detail',
  templateUrl: './deployment-detail.component.html',
  styleUrls: ['./deployment-detail.component.scss']
})
export class DeploymentDetailComponent implements OnInit {
  deployment: any;
  loading = false;
  error: string | null = null;
  actionsLoading = false;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private apiService: ApiService
  ) {}

  ngOnInit() {
    this.route.params.subscribe(params => {
      if (params['id']) {
        this.loadDeployment(params['id']);
      }
    });
  }

  loadDeployment(deploymentId: string) {
    this.loading = true;
    this.error = null;
    this.apiService.getDeployment(deploymentId).subscribe({
      next: (data) => {
        this.deployment = data;
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Failed to load deployment';
        this.loading = false;
      }
    });
  }

  simulate() {
    this.actionsLoading = true;
    this.apiService.simulateDeployment(this.deployment.id, false).subscribe({
      next: (updated) => {
        this.deployment = updated;
        this.actionsLoading = false;
      },
      error: (err) => {
        this.error = 'Failed to simulate deployment';
        this.actionsLoading = false;
      }
    });
  }

  simulateFail() {
    this.actionsLoading = true;
    this.apiService.simulateDeployment(this.deployment.id, true).subscribe({
      next: (updated) => {
        this.deployment = updated;
        this.actionsLoading = false;
      },
      error: (err) => {
        this.error = 'Failed to simulate failure';
        this.actionsLoading = false;
      }
    });
  }

  retry() {
    this.actionsLoading = true;
    this.apiService.retryDeployment(this.deployment.id).subscribe({
      next: (updated) => {
        this.deployment = updated;
        this.actionsLoading = false;
      },
      error: (err) => {
        this.error = err.error?.detail || 'Failed to retry deployment';
        this.actionsLoading = false;
      }
    });
  }

  rollback() {
    if (confirm('Are you sure you want to rollback this deployment?')) {
      this.actionsLoading = true;
      this.apiService.rollbackDeployment(this.deployment.id).subscribe({
        next: (updated) => {
          this.deployment = updated;
          this.actionsLoading = false;
        },
        error: (err) => {
          this.error = err.error?.detail || 'Failed to rollback deployment';
          this.actionsLoading = false;
        }
      });
    }
  }

  getStatusColor(): string {
    const colors: any = {
      'REQUESTED': 'accent',
      'VALIDATING': 'accent',
      'DEPLOYING': 'accent',
      'SUCCEEDED': 'primary',
      'FAILED': 'warn',
      'ROLLED_BACK': 'warn'
    };
    return colors[this.deployment?.status] || 'accent';
  }

  canRetry(): boolean {
    return this.deployment?.status === 'FAILED' && this.deployment?.retry_count < 3;
  }

  canRollback(): boolean {
    return this.deployment?.status === 'SUCCEEDED' && this.deployment?.environment === 'production';
  }

  goBack() {
    this.router.navigate(['/deployments']);
  }
}
