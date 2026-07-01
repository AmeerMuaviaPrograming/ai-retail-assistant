import { apiClient } from "./apiClient";
import type { PaginatedResponse, Sale, SaleCreateInput } from "../types/sale";

export const saleService = {
  async checkout(payload: SaleCreateInput): Promise<Sale> {
    const { data } = await apiClient.post<Sale>("/sales", payload);
    return data;
  },

  async list(skip = 0, limit = 50): Promise<PaginatedResponse<Sale>> {
    const { data } = await apiClient.get<PaginatedResponse<Sale>>("/sales", {
      params: { skip, limit },
    });
    return data;
  },
};
