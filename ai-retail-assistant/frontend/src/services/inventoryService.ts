import { apiClient } from "./apiClient";
import type { PaginatedResponse, InventoryWithProduct } from "../types/inventory";

export const inventoryService = {
  async list(skip = 0, limit = 50): Promise<PaginatedResponse<InventoryWithProduct>> {
    const { data } = await apiClient.get<PaginatedResponse<InventoryWithProduct>>("/inventory", {
      params: { skip, limit },
    });
    return data;
  },

  async listLowStock(): Promise<PaginatedResponse<InventoryWithProduct>> {
    const { data } = await apiClient.get<PaginatedResponse<InventoryWithProduct>>(
      "/inventory/low-stock",
      { params: { limit: 100 } }
    );
    return data;
  },

  async adjustStock(inventoryId: string, quantityChange: number, reason: string) {
    const { data } = await apiClient.post(`/inventory/${inventoryId}/adjust`, {
      quantity_change: quantityChange,
      reason,
    });
    return data;
  },
};
