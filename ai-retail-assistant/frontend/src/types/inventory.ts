import type { Product } from "./product";

export interface Inventory {
  id: string;
  product_id: string;
  supplier_id: string | null;
  quantity: number;
  reorder_level: number;
}

export interface InventoryWithProduct extends Inventory {
  product: Product;
}
