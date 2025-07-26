import { Component, OnInit } from "@angular/core";
import { CommonModule } from "@angular/common";
import { FormsModule } from "@angular/forms";

import { Category } from "../../core/models/category.model";
import { Question } from "../../core/models/question.model";

import { CategoryService } from "../../core/services/category-service/category-service";
import { QuestionService } from "../../core/services/question-service/question-service";

import { Color } from "../game/common";

import { forkJoin, of, Observable } from "rxjs";

@Component({
  selector: "app-editor",
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: "./editor.html",
  styleUrls: ["./editor.scss"],
})
export class Editor implements OnInit {
  categories: Category[] = [];
  newCategory: Partial<Category> = {};
  updateCategoryId: number | null = null;
  newCategorySubmitted = false;

  categoryColors = [
    { label: "Red", value: Color.Red },
    { label: "Blue", value: Color.Blue },
    { label: "Green", value: Color.Green },
    { label: "Yellow", value: Color.Yellow },
  ];

  categoryOpen: Record<string, boolean> = {
    createCategory: true,
    createCategoryQuestion: true,
    viewCategories: true,
  };

  categoryOpenStates: { [id: number]: boolean } = {};

  questions: Question[] = [];
  newQuestion: Partial<Question & { options: string[] }> = { options: [] };
  updateQuestionId: number | null = null;
  newQuestionSubmitted = false;

  constructor(
    private categoryService: CategoryService,
    private questionService: QuestionService,
  ) {}

  ngOnInit(): void {
    this.loadCategories();
    this.loadQuestions();
  }

  loadCategories(): void {
    this.categoryService.getAll().subscribe((data) => {
      this.categories = data;
      this.categoryOpenStates = {};
      this.categories.forEach((cat) => {
        if (cat.id != null) {
          this.categoryOpenStates[cat.id] = true;
        }
      });
    });
  }

  addCategory(): void {
    this.newCategorySubmitted = true;
    if (!this.newCategory.name || !this.newCategory.color) return;

    this.categoryService
      .create({
        name: this.newCategory.name,
        color: this.newCategory.color,
      })
      .subscribe((added) => {
        this.categories.push(added);
        this.newCategory = {};
        this.newCategorySubmitted = false;
        this.loadCategories();
      });
  }

  confirmDeleteCategory(categoryId: number): void {
    const category = this.categories.find((cat) => cat.id === categoryId);
    const confirmed = window.confirm(
      `Are you sure you want to delete the category "${category?.name}"? This will also delete all its questions.`,
    );
    if (confirmed) this.deleteCategory(categoryId);
  }

  deleteCategory(categoryId: number): void {
    const questionsToDelete = this.getCategoryQuestions(categoryId);
    const deleteRequests = questionsToDelete.map((q) =>
      this.questionService.delete(q.id!),
    );
    const deleteBatch: Observable<any> =
      deleteRequests.length > 0 ? forkJoin(deleteRequests) : of(null);

    deleteBatch.subscribe({
      next: () => {
        this.categoryService.delete(categoryId).subscribe({
          next: () => {
            this.loadCategories();
            this.loadQuestions();
          },
        });
      },
    });
  }

  updateCategory(category: Category): void {
    this.categoryService.update(category.id!, category).subscribe({
      next: () => {
        this.updateCategoryId = null;
        this.loadCategories();
      },
    });
  }

  toggleCategorySection(categoryId: number): void {
    this.categoryOpenStates[categoryId] = !this.categoryOpenStates[categoryId];
  }

  loadQuestions(): void {
    this.questionService.getAll().subscribe((data) => {
      this.questions = data;
    });
  }

  addOption(): void {
    if (!this.newQuestion.options) {
      this.newQuestion.options = [];
    }
    this.newQuestion.options.push("");
  }

  removeOption(idx: number): void {
    this.newQuestion.options?.splice(idx, 1);
  }

  trackByOptionIndex(index: number, _item: string): number {
    return index;
  }
  addQuestion(): void {
    this.newQuestionSubmitted = true;

    const { category_id, question_text, answer, type, difficulty, options } =
      this.newQuestion;
    if (!category_id || !question_text || !answer || !type || !difficulty)
      return;

    //if (type === "multiple_choice") {
    //  const validOpts = (options || []).filter((o) => o.trim().length);
    //  if (validOpts.length < 1) {
    //    return;
    //  }
    //}

    const payload: any = {
      category_id: Number(category_id),
      question_text,
      answer,
      type,
      difficulty,
      media_url: this.newQuestion.media_url,
    };

    //if (type === "multiple_choice") {
    //  payload.options = options;
    //}

    this.questionService.create(payload).subscribe((added) => {
      this.questions.push(added);
      this.newQuestion = { options: [] };
      this.newQuestionSubmitted = false;
      this.loadQuestions();
    });
  }

  confirmDeleteQuestion(questionId: number): void {
    const question = this.questions.find((q) => q.id === questionId);
    const confirmed = window.confirm(
      `Are you sure you want to delete this question?\n\n"${question?.question_text}"`,
    );
    if (confirmed) this.deleteQuestion(questionId);
  }

  deleteQuestion(questionId: number): void {
    this.questionService.delete(questionId).subscribe({
      next: () => this.loadQuestions(),
    });
  }

  updateQuestion(question: Question): void {
    this.questionService.update(question.id!, question).subscribe({
      next: () => {
        this.updateQuestionId = null;
        this.loadQuestions();
      },
    });
  }

  getCategoryQuestions(categoryId: number): Question[] {
    return this.questions.filter((q) => q.category_id === categoryId);
  }

  toggleSection(section: string): void {
    this.categoryOpen[section] = !this.categoryOpen[section];
  }

  isColorAvailable(color: string): boolean {
    return this.categories.some(
      (category) => category.color?.toLowerCase() === color.toLowerCase(),
    );
  }

  normalizeLabels(value: string | undefined): string {
    if (!value) return "";
    return value.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
  }
}
