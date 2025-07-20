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
  newCategory: Partial<Category> = {};
  newQuestion: Partial<Question> = {};

  updateCategoryId: number | null = null;
  updateQuestionId: number | null = null;

  categories: Category[] = [];
  questions: Question[] = [];

  categoryColors = [
    { label: "Red", value: Color.Red },
    { label: "Blue", value: Color.Blue },
    { label: "Green", value: Color.Green },
    { label: "Yellow", value: Color.Yellow },
  ];

  categoryOpen: Record<string, boolean> = {
    createCategory: true,
    createCategoryQuestion: true,
  };

  newQuestionSubmitted = false;
  newCategorySubmitted = false;

  categoryOpenStates: { [id: number]: boolean } = {};

  constructor(
    private categoryService: CategoryService,
    private questionService: QuestionService
  ) {}

  ngOnInit(): void {
    this.loadCategories();
    this.loadQuestions();
  }

  isColorAvailable(color: string): boolean {
    return this.categories.some(
      (categroy) => categroy.color?.toLowerCase() === color.toLowerCase()
    );
  }

  normalizeLabels(value: string | undefined): string {
    if (!value) return "";
    return value.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
  }

  toggleSection(section: string) {
    this.categoryOpen[section] = !this.categoryOpen[section];
  }

  toggleCategorySection(categoryId: number): void {
    this.categoryOpenStates[categoryId] = !this.categoryOpenStates[categoryId];
  }

  loadCategories(): void {
    this.categoryService.getAll().subscribe((data) => {
      this.categories = data;
      this.categoryOpenStates = {};
      this.categories.forEach((cat) => {
        if (cat.id != null) {
          this.categoryOpenStates[cat.id] = true;
        }
const socket = new WebSocket("ws://localhost:8000/ws/game/1");

socket.onopen = () => {
  console.log("WebSocket connected");
};

socket.onmessage = (event) => {
  console.log("Update received:", event.data);
};

socket.onclose = () => {
  console.log("WebSocket closed");
};

socket.onerror = (error) => {
  console.error("WebSocket error:", error);
};



      });
    });
  }

  loadQuestions(): void {
    this.questionService.getAll().subscribe((data) => {
      this.questions = data;
    });
  }

  addCategory(): void {
    this.newCategorySubmitted = true;
    if (!this.newCategory.name || !this.newCategory.color) {
      return; // this triggers the user indication that a required field is missing; if returned
    }
    this.categoryService
      .create({
        name: this.newCategory.name,
        color: this.newCategory.color,
      })
      .subscribe((added) => {
        this.categories.push(added);
        this.newCategory = {};
        // reload the categories after a new one is added.
        this.loadCategories();
        this.newCategorySubmitted = false;
      });
  }

  deleteCategory(categoryId: number): void {
    const questionsToDelete = this.getCategoryQuestions(categoryId);
    const deleteRequests = questionsToDelete.map((question) =>
      this.questionService.delete(question.id!)
    );

    // there's the possibility that a category needs to be deleted, but there are no associating child questions.
    // we'd need to make sure that the request to prune the child questions is based of the length of the list gotten back from getCategoryQuestions().
    const deleteBatch: Observable<any> =
      deleteRequests.length > 0 ? forkJoin(deleteRequests) : of(null);
    deleteBatch.subscribe({
      next: () => {
        this.categoryService.delete(categoryId).subscribe({
          next: () => {
            // reload the editor after a category and child questions have been deleted.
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

  getCategoryQuestions(categoryId: number): Question[] {
    return this.questions.filter(
      (question) => question.category_id === categoryId
    );
  }

  addQuestion(): void {
    this.newQuestionSubmitted = true;
    if (
      !this.newQuestion.category_id ||
      !this.newQuestion.question_text ||
      !this.newQuestion.answer ||
      !this.newQuestion.type ||
      !this.newQuestion.difficulty
    ) {
      return;
    }
    this.questionService
      .create({
        category_id: Number(this.newQuestion.category_id),
        question_text: this.newQuestion.question_text,
        answer: this.newQuestion.answer,
        type: this.newQuestion.type,
        difficulty: this.newQuestion.difficulty,
        media_url: this.newQuestion.media_url,
      })
      .subscribe((added) => {
        this.questions.push(added);
        this.newQuestion = {};
        // reload the questions after a new one is added.
        this.loadQuestions();
        this.newQuestionSubmitted = false;
      });
  }

  deleteQuestion(questionId: number): void {
    this.questionService.delete(questionId).subscribe({
      next: () => {
        this.loadQuestions();
      },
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
}
