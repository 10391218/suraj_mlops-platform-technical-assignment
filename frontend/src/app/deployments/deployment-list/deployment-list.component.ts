import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-deployment-list',
  templateUrl: './deployment-list.component.html',
  styleUrls: ['./deployment-list.component.scss']
})
export class DeploymentListComponent implements OnInit {
  deployments: any[] = [];
  loading = false;
  error: string | null = null;
  displayedColumns: string[] = ['id', 'model_id', 'environment', 'status', 'requested_at', 'actions'];

  constructor(private apiService: ApiService, private router: Router) {}

  ngOnInit() {
    this.loadDeployments();
  }

  loadDeployments() {
    this.loading = true;
    this.error = null;
    this.apiService.getDeployments().subscribe({
      next: (data) => {
        this.deployments = data;
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Failed to load deployments';
        this.loading = false;
      }
    });
  }

  viewDeployment(deploymentId: string) {
    this.router.navigate(['/deployments', deploymentId]);
  }

  createDeployment() {
    this.router.navigate(['/deployments/create']);
  }

  getStatusColor(status: string): string {
    const colors: any = {
      'REQUESTED': 'accent',
      'VALIDATING': 'accent',
      'DEPLOYING': 'accent',
      'SUCCEEDED': 'primary',
      'FAILED': 'warn',
      'ROLLED_BACK': 'warn'
    };
    return colors[status] || 'accent';
  }
}
