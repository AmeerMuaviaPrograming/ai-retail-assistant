import { useCallback, useEffect, useState } from "react";
import { inventoryService } from "../services/inventoryService";
import { extractErrorMessage } from "../services/apiClient";
import type { InventoryWithProduct } from "../types/inventory";

export function useInventory() {
  const [inventory, setInventory] = useState<InventoryWithProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchInventory = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await inventoryService.list(0, 100);
      setInventory(response.items);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchInventory();
  }, [fetchInventory]);

  return { inventory, loading, error, refetch: fetchInventory };
}
