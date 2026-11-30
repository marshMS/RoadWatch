import { api } from "@/api/client";
import { Category } from "@/types/category";

export async function getCategories(): Promise<Category[]> {
  const response = await api.get<Category[]>("/api/categories/");
  return response.data;
}