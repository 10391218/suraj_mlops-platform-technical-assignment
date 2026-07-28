import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { ApiService } from '../../services/api.service';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';

@Component({
  selector: 'app-model-detail',
  templateUrl: './model-detail.component.html',
  styleUrls: ['./model-detail.component.scss']
})
export class ModelDetailComponent implements OnInit {
  model: any;
  loading = false;
  error: string | null = null;
  versionForm!: FormGroup;
  showVersionForm = false;
  submitting = false;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private apiService: ApiService,
    private fb: FormBuilder
  ) {}

  ngOnInit() {
    this.initializeForm();
    this.route.params.subscribe(params => {
      if (params['id']) {
        this.loadModel(params['id']);
      }
    });
  }

  initializeForm() {
    this.versionForm = this.fb.group({
      version: ['', [Validators.required]],
      artifact_uri: ['', [Validators.required]],
      training_data_uri: [''],
      tags: ['']
    });
  }

  loadModel(modelId: string) {
    this.loading = true;
    this.error = null;
    this.apiService.getModel(modelId).subscribe({
      next: (data) => {
        this.model = data;
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Failed to load model';
        this.loading = false;
      }
    });
  }

  toggleVersionForm() {
    this.showVersionForm = !this.showVersionForm;
  }

  createVersion() {
    if (this.versionForm.invalid) return;

    this.submitting = true;
    const formData = this.versionForm.value;
    
    this.apiService.createVersion(this.model.id, formData).subscribe({
      next: (version) => {
        this.model.versions.push(version);
        this.versionForm.reset();
        this.showVersionForm = false;
        this.submitting = false;
      },
      error: (err) => {
        this.error = err.error?.detail || 'Failed to create version';
        this.submitting = false;
      }
    });
  }

  approveVersion(versionId: string) {
    this.apiService.approveVersion(this.model.id, versionId, { approved_by: 'current_user' }).subscribe({
      next: (updatedVersion) => {
        const index = this.model.versions.findIndex((v: any) => v.id === versionId);
        if (index !== -1) {
          this.model.versions[index] = updatedVersion;
        }
      },
      error: (err) => {
        this.error = err.error?.detail || 'Failed to approve version';
      }
    });
  }

  goBack() {
    this.router.navigate(['/models']);
  }
}
