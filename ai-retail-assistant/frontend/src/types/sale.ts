import type { Product } from "./product";

export interface SaleItemInput {
  product_id: string;
  quantity: number;
}

export interface SaleCreateInput {
  customer_id?: string | null;
  items: SaleItemInput[];
}

export interface SaleItem {
  id: string;
  product_id: string;
  quantity: number;
  unit_price: string;
  subtotal: string;
  product: Product;
}

export interface Sale {
  id: string;
  customer_id: string | null;
  user_id: string;
  total_amount: string;
  created_at: string;
  items: SaleItem[];
}
