import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-deployment-form',
  templateUrl: './deployment-form.component.html',
  styleUrls: ['./deployment-form.component.scss']
})
export class DeploymentFormComponent implements OnInit {
  form!: FormGroup;
  submitting = false;
  error: string | null = null;
  models: any[] = [];
  versions: any[] = [];
  loadingModels = false;
  loadingVersions = false;

  environments = ['staging', 'production'];

  constructor(
    private fb: FormBuilder,
    private apiService: ApiService,
    private router: Router
  ) {}

  ngOnInit() {
    this.initializeForm();
    this.loadModels();
  }

  initializeForm() {
    this.form = this.fb.group({
      model_id: ['', [Validators.required]],
      version: ['', [Validators.required]],
      environment: ['staging', [Validators.required]]
    });

    this.form.get('model_id')?.valueChanges.subscribe(modelId => {
      if (modelId) {
        this.loadVersions(modelId);
      }
      this.form.get('version')?.reset();
    });
  }

  loadModels() {
    this.loadingModels = true;
    this.apiService.getModels().subscribe({
      next: (data) => {
        this.models = data;
        this.loadingModels = false;
      },
      error: (err) => {
        this.error = 'Failed to load models';
        this.loadingModels = false;
      }
    });
  }

  loadVersions(modelId: string) {
    this.loadingVersions = true;
    this.versions = [];
    this.apiService.getVersions(modelId).subscribe({
      next: (data) => {
        this.versions = data.filter((v: any) => v.approved);
        this.loadingVersions = false;
      },
      error: (err) => {
        this.error = 'Failed to load versions';
        this.loadingVersions = false;
      }
    });
  }

  submit() {
    if (this.form.invalid) return;

    this.submitting = true;
    this.error = null;

    this.apiService.createDeployment(this.form.value).subscribe({
      next: (deployment) => {
        this.router.navigate(['/deployments', deployment.id]);
      },
      error: (err) => {
        this.error = err.error?.detail || 'Failed to create deployment';
        this.submitting = false;
      }
    });
  }

  goBack() {
    this.router.navigate(['/deployments']);
  }
}
