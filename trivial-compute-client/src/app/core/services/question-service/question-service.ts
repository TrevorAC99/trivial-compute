// Service class responsible for handling all HTTP operations related to questions.

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Question } from '@core/models/question.model';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class QuestionService {
  // The base URL for all question-related API requests.
  // It currently points to localhost, as this service is in development.
  // Consider using an environment variable for production configuration.
  private apiUrl = 'http://localhost:8000/questions';

  // Inject Angular's HttpClient to make HTTP requests
  constructor(private http: HttpClient) { }

  /**
   * Fetch all questions from the backend.
   * @returns An Observable of an array of Question objects.
   */
  getAll(): Observable<Question[]> {
    return this.http.get<Question[]>(this.apiUrl);
  }

  /**
   * Fetch a single question by its ID.
   * @param id - The ID of the question to retrieve.
   * @returns An Observable of a single Question object.
   */
  getById(id: number): Observable<Question> {
    return this.http.get<Question>(`${this.apiUrl}/${id}`);
  }

  getRandomById(category_id: number): Observable<Question> {
    return this.http.get<Question>(`${this.apiUrl}/random/${category_id}`);
  }

  /**
   * Create a new question.
   * @param data - The question data to create.
   * @returns An Observable of the newly created Question.
   */
  create(data: Question): Observable<Question> {
    return this.http.post<Question>(this.apiUrl, data);
  }

  /**
   * Update an existing question.
   * @param id - The ID of the question to update.
   * @param data - The updated question data.
   * @returns An Observable of the updated Question.
   */
  update(id: number, data: Question): Observable<Question> {
    return this.http.put<Question>(`${this.apiUrl}/${id}`, data);
  }

  /**
   * Delete a question by ID.
   * @param id - The ID of the question to delete.
   * @returns An Observable of type void (no content expected).
   */
  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${id}`);
  }
}
