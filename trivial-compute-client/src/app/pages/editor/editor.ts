import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { Category } from '../../core/models/category.model';
import { Question } from '../../core/models/question.model';

import { CategoryService } from '../../core/services/category-service/category-service';
import { QuestionService } from '../../core/services/question-service/question-service';

@Component({
  selector: 'app-editor',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './editor.html',
  styleUrls: ['./editor.scss']
})
export class Editor implements OnInit {
  newCategory: Partial<Category> = {};
  newQuestion: Partial<Question> = {};

  categories: Category[] = [];
  questions: Question[] = [];

  // updatingCategoryId: string | null = null;
  // updatingQuestionId: string | null = null;

  constructor(
    private categoryService: CategoryService,
    private questionService: QuestionService
  ) {}

  ngOnInit(): void {
    this.loadCategories();
    this.loadQuestions();
  }

  loadCategories(): void {
    this.categoryService.getAll().subscribe((data) => {
      this.categories = data;
    });
  }

  loadQuestions(): void {
    this.questionService.getAll().subscribe((data) => {
      this.questions = data;
    });
  }

  addCategory(): void {
    if (this.newCategory.name && this.newCategory.color) {
      this.categoryService
        .create({
          name: this.newCategory.name,
          color: this.newCategory.color
        })
        .subscribe((added) => {
          this.categories.push(added);
          this.newCategory = {};
        });
    }
  }

  addQuestion(): void {
    if (
      this.newQuestion.category_id &&
      this.newQuestion.question_text &&
      this.newQuestion.answer &&
      this.newQuestion.type
    ) {
      this.questionService
        .create({
          category_id: Number(this.newQuestion.category_id),
          question_text: this.newQuestion.question_text,
          answer: this.newQuestion.answer,
          type: this.newQuestion.type,
          difficulty: this.newQuestion.difficulty,
          media_url: this.newQuestion.media_url,
          is_active: this.newQuestion.is_active
        })
        .subscribe((added) => {
          this.questions.push(added);
          this.newQuestion = {};
        });
    }
  }

  getQuestionsForCategory(category_id: number | undefined): Question[] {
    return this.questions.filter((q) => q.category_id === category_id);
  }
}