import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { forkJoin, of, Observable } from 'rxjs';
import { Router } from '@angular/router';
import { Category } from '../../core/models/category.model';
import { Question } from '../../core/models/question.model';
import { CategoryService } from '../../core/services/category-service/category-service';
import { QuestionService } from '../../core/services/question-service/question-service';
import { Color } from '../game/common';

@Component({
  selector: 'app-editor',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './editor.html',
  styleUrls: ['./editor.scss'],
})
export class Editor implements OnInit {
  categories: Category[] = [];
  questions: Question[] = [];

  categoryOpen: Record<string, boolean> = { viewCategories: true };
  categoryOpenStates: { [id: number]: boolean } = {};
  questionOpenStates: { [id: number]: boolean } = {};

  categoriesLoaded = false;

  categoryDialog = {
    visible: false,
    isEdit: false,
    data: {} as Partial<Category>,
  };
  questionDialog = {
    visible: false,
    isEdit: false,
    submitted: false,
    data: {} as Partial<Question & { options: string[] }>,
  };

  categoryColors = [
    { label: 'Red', value: Color.Red },
    { label: 'Blue', value: Color.Blue },
    { label: 'Green', value: Color.Green },
    { label: 'Yellow', value: Color.Yellow },
  ];

  constructor(
    private categoryService: CategoryService,
    private questionService: QuestionService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.loadCategories();
    this.loadQuestions();
  }

  navigateHome() {
    this.router.navigate(['/']);
  }

  loadCategories(): void {
    this.categoriesLoaded = false;
    this.categoryService.getAll().subscribe((data) => {
      this.categories = data;
      data.forEach((c) => {
        if (c.id != null && this.categoryOpenStates[c.id] === undefined) {
          this.categoryOpenStates[c.id] = true;
        }
      });
      this.categoriesLoaded = true;
    });
  }

  loadQuestions(): void {
    this.questionService.getAll().subscribe((data) => {
      this.questions = data;
      data.forEach((q) => {
        if (q.id != null && this.questionOpenStates[q.id] === undefined) {
          this.questionOpenStates[q.id] = false;
        }
      });
    });
  }

  toggleSection(key: string) {
    this.categoryOpen[key] = !this.categoryOpen[key];
  }

  toggleCategorySection(id: number) {
    this.categoryOpenStates[id] = !this.categoryOpenStates[id];
  }

  toggleQuestionSection(id: number) {
    this.questionOpenStates[id] = !this.questionOpenStates[id];
  }

  getCategoryQuestions(catId: number): Question[] {
    return this.questions.filter((q) => q.category_id === catId);
  }

  normalizeLabels(v?: string): string {
    if (!v) return '';
    return v.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase());
  }

  isColorAvailable(color: string): boolean {
    return this.categories.some(
      (c) => c.color?.toLowerCase() === color.toLowerCase()
    );
  }

  confirmDeleteCategory(id: number) {
    const cat = this.categories.find((c) => c.id === id);
    if (
      window.confirm(`Delete "${cat?.name}" and its questions?`)
    ) {
      this.deleteCategory(id);
    }
  }

  deleteCategory(id: number): void {
    const reqs = this
      .getCategoryQuestions(id)
      .map((q) => this.questionService.delete(q.id!));
    const batch: Observable<any> = reqs.length ? forkJoin(reqs) : of(null);
    batch.subscribe(() => {
      this.categoryService.delete(id).subscribe(() => {
        this.loadCategories();
        this.loadQuestions();
      });
    });
  }

  confirmDeleteQuestion(id: number) {
    const q = this.questions.find((x) => x.id === id);
    if (
      window.confirm(`Delete question "${q?.question_text}"?`)
    ) {
      this.deleteQuestion(id);
    }
  }

  deleteQuestion(id: number): void {
    this.questionService.delete(id).subscribe(() => {
      this.loadQuestions();
    });
  }

  openCategoryDialog(edit?: Category) {
    if (edit) {
      this.categoryDialog.isEdit = true;
      this.categoryDialog.data = { ...edit };
    } else {
      this.categoryDialog.isEdit = false;
      this.categoryDialog.data = { name: '', color: '' };
    }
    this.categoryDialog.visible = true;
  }

  closeCategoryDialog() {
    this.categoryDialog.visible = false;
  }

  saveCategoryDialog() {
    const d = this.categoryDialog.data;
    if (!d.name || !d.color) return;
    const op: Observable<Category> = this.categoryDialog.isEdit
      ? this.categoryService.update(d.id!, d as Category)
      : this.categoryService.create({
          name: d.name,
          color: d.color,
        } as Category);
    op.subscribe(() => {
      this.loadCategories();
      this.closeCategoryDialog();
    });
  }

  openQuestionDialog(edit?: Question) {
    this.questionDialog.submitted = false;
    if (edit) {
      this.questionDialog.isEdit = true;
      this.questionDialog.data = {
        ...(edit as any),
        options: Array.isArray((edit as any).options)
          ? [...(edit as any).options]
          : [],
      };
    } else {
      this.questionDialog.isEdit = false;
      this.questionDialog.data = {
        category_id: undefined,
        question_text: '',
        answer: '',
        type: 'free_response',
        difficulty: 'easy',
        media_url: '',
        options: [],
      };
    }
    this.questionDialog.visible = true;
  }

  closeQuestionDialog() {
    this.questionDialog.visible = false;
  }

  onDialogTypeChange() {
    if (
      this.questionDialog.data.type === 'multiple_choice' &&
      !Array.isArray(this.questionDialog.data.options)
    ) {
      this.questionDialog.data.options = [];
    } else if (
      this.questionDialog.data.type !== 'multiple_choice'
    ) {
      this.questionDialog.data.options = [];
    }
  }

  addDialogOption() {
    this.questionDialog.data.options!.push('');
  }

  removeDialogOption(i: number) {
    this.questionDialog.data.options!.splice(i, 1);
  }

  trackByOptionIndex(index: number, item: string): number {
    return index;
  }

  isDialogOptionsInvalid(): boolean {
    if (this.questionDialog.data.type !== 'multiple_choice') return false;
    const opts = this.questionDialog.data.options || [];
    return opts.filter((o) => o.trim().length).length < 1;
  }

  saveQuestionDialog() {
    this.questionDialog.submitted = true;
    const d = this.questionDialog.data;
    if (
      !d.category_id ||
      !d.question_text ||
      !d.answer ||
      !d.type ||
      !d.difficulty
    )
      return;
    if (this.isDialogOptionsInvalid()) return;

    const payload: any = {
      category_id: Number(d.category_id),
      question_text: d.question_text,
      answer: d.answer,
      type: d.type,
      difficulty: d.difficulty,
      media_url: d.media_url,
    };
    if (d.type === 'multiple_choice') {
      payload.options = d.options;
    } else {
      payload.options = [];
    }

    const op: Observable<Question> = this.questionDialog.isEdit
      ? this.questionService.update(d.id!, payload)
      : this.questionService.create(payload);

    op.subscribe(() => {
      this.loadQuestions();
      this.closeQuestionDialog();
    });
  }
}