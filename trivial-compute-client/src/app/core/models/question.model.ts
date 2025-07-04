

export type QuestionType = 'multiple_choice' | 'free_response';

export type DifficultyLevel = 'easy' | 'medium' | 'hard';

export interface Question {
  id?: number;
  category_id: number;
  question_text: string;
  answer: string;
  type: QuestionType;
  difficulty?: DifficultyLevel;
  media_url?: string;
  is_active?: boolean;
}
