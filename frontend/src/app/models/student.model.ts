export interface Student {
  id: string;
  studentCode: string;
  firstName: string;
  lastName: string;
  email?: string;
  phone?: string;
  semester?: number;
  career?: string;
  profileImagePath?: string;
  isActive?: boolean;
  createdAt?: string;
  updatedAt?: string;
}
