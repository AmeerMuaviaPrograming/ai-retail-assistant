import { apiClient } from "./apiClient";
import type { PaginatedResponse, Product, ProductCreateInput, Category, Brand } from "../types/product";

export const productService = {
  async list(skip = 0, limit = 50): Promise<PaginatedResponse<Product>> {
    const { data } = await apiClient.get<PaginatedResponse<Product>>("/products", {
      params: { skip, limit },
    });
    return data;
  },

  async getById(id: string): Promise<Product> {
    const { data } = await apiClient.get<Product>(`/products/${id}`);
    return data;
  },

  async create(payload: ProductCreateInput): Promise<Product> {
    const { data } = await apiClient.post<Product>("/products", payload);
    return data;
  },

  async remove(id: string): Promise<void> {
    await apiClient.delete(`/products/${id}`);
  },

  async listCategories(): Promise<PaginatedResponse<Category>> {
    const { data } = await apiClient.get<PaginatedResponse<Category>>("/categories", {
      params: { limit: 200 },
    });
    return data;
  },

  async listBrands(): Promise<PaginatedResponse<Brand>> {
    const { data } = await apiClient.get<PaginatedResponse<Brand>>("/brands", {
      params: { limit: 200 },
    });
    return data;
  },

  async search(query: string): Promise<PaginatedResponse<Product>> {
    const { data } = await apiClient.get<PaginatedResponse<Product>>("/search/products", {
      params: { query, limit: 50 },
    });
    return data;
  },
};
