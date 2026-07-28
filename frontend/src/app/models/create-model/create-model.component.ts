import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-create-model',
  templateUrl: './create-model.component.html',
  styleUrls: ['./create-model.component.scss']
})
export class CreateModelComponent implements OnInit {
  form!: FormGroup;
  submitting = false;
  error: string | null = null;

  frameworks = ['scikit-learn', 'tensorflow', 'pytorch', 'xgboost', 'lightgbm'];

  constructor(
    private fb: FormBuilder,
    private apiService: ApiService,
    private router: Router
  ) {}

  ngOnInit() {
    this.initializeForm();
  }

  initializeForm() {
    this.form = this.fb.group({
      id: ['', [Validators.required]],
      name: ['', [Validators.required]],
      owner: ['', [Validators.required]],
      framework: ['scikit-learn', [Validators.required]],
      description: ['']
    });
  }

  submit() {
    if (this.form.invalid) return;

    this.submitting = true;
    this.error = null;

    this.apiService.createModel(this.form.value).subscribe({
      next: (model) => {
        this.router.navigate(['/models', model.id]);
      },
      error: (err) => {
        this.error = err.error?.detail || 'Failed to create model';
        this.submitting = false;
      }
    });
  }

  goBack() {
    this.router.navigate(['/models']);
  }
}
