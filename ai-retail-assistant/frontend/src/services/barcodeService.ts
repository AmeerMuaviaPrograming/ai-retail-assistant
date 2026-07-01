import { apiClient } from "./apiClient";
import type { Product } from "../types/product";

export interface BarcodeScanResponse {
  decoded: { barcode_value: string; barcode_type: string }[];
  product: Product | null;
  matched: boolean;
}

export const barcodeService = {
  async scan(file: File): Promise<BarcodeScanResponse> {
    const formData = new FormData();
    formData.append("file", file);

    const { data } = await apiClient.post<BarcodeScanResponse>("/barcode/scan", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return data;
  },
};
