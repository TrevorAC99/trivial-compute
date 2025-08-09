// Service class responsible for handling all HTTP operations related to categories.

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Category } from '@core/models/category.model';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class CategoryService {
  // Base URL for all category-related API requests.
  // Currently points to localhost for local development.
  // Consider using an environment variable for production configuration.
  private baseUrl = 'http://localhost:8000/categories';

  // Inject Angular's HttpClient to perform HTTP operations
  constructor(private http: HttpClient) { }

  /**
   * Fetch all categories from the backend.
   * @returns An Observable of an array of Category objects.
   */
  getAll(): Observable<Category[]> {
    return this.http.get<Category[]>(this.baseUrl);
  }

  /**
   * Fetch a single category by its ID.
   * @param id - The ID of the category to retrieve.
   * @returns An Observable of a single Category object.
   */
  getById(id: number): Observable<Category> {
    return this.http.get<Category>(`${this.baseUrl}/${id}`);
  }

  /**
   * Create a new category.
   * @param data - The category data to be sent in the request body.
   * @returns An Observable of the newly created Category.
   */
  create(data: { name: string; color: string }): Observable<Category> {
    return this.http.post<Category>(this.baseUrl, data);
  }

  /**
   * Update an existing category.
   * @param id - The ID of the category to update.
   * @param data - Partial category data to be updated.
   * @returns An Observable of the updated Category.
   */
  update(id: number, data: Partial<Category>): Observable<Category> {
    return this.http.put<Category>(`${this.baseUrl}/${id}`, data);
  }

  /**
   * Delete a category by ID.
   * @param id - The ID of the category to delete.
   * @returns An Observable of type void (no content expected).
   */
  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${id}`);
  }
}
