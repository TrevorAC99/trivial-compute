export type QuestionType = 'multiple_choice' | 'free_response';

export type DifficultyLevel = 'easy' | 'medium' | 'hard';

export interface Question {
  id?: number;
  category_id: number;
  category_name?: string;
  question_text: string;
  answer: string;
  type: QuestionType;
  options?: string[];
  difficulty?: DifficultyLevel;
  media_url?: string;
  is_active?: boolean;
}
