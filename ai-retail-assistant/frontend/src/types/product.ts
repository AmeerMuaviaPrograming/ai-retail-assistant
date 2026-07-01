export interface Product {
  id: string;
  sku: string;
  barcode: string | null;
  name: string;
  description: string | null;
  price: string;
  category_id: string;
  brand_id: string;
  created_at: string;
  updated_at: string;
}

export interface ProductCreateInput {
  sku: string;
  barcode?: string | null;
  name: string;
  description?: string | null;
  price: number;
  category_id: string;
  brand_id: string;
}

export interface PaginatedResponse<T> {
  total: number;
  skip: number;
  limit: number;
  items: T[];
}

export interface Category {
  id: string;
  name: string;
  description: string | null;
}

export interface Brand {
  id: string;
  name: string;
  description: string | null;
}
