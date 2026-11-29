import { api } from "@/api/client";
import { Area } from "@/types/area";

export async function searchAreas(query: string, signal?: AbortSignal): Promise<Area[]> {
  const response = await api.get<Area[]>("/api/areas/", {
    params: { q: query },   
    signal,                 
  });
  return response.data;
}