import { useEffect, useState } from "react";
import { inventoryService } from "../../services/inventoryService";
import { saleService } from "../../services/saleService";
import { extractErrorMessage } from "../../services/apiClient";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import type { InventoryWithProduct } from "../../types/inventory";
import type { Sale } from "../../types/sale";

export function Dashboard() {
  const [lowStock, setLowStock] = useState<InventoryWithProduct[]>([]);
  const [recentSales, setRecentSales] = useState<Sale[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [lowStockRes, salesRes] = await Promise.all([
          inventoryService.listLowStock(),
          saleService.list(0, 5),
        ]);
        setLowStock(lowStockRes.items);
        setRecentSales(salesRes.items);
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="page">
      <h1>Dashboard</h1>
      <ErrorBanner message={error} />

      <section className="card">
        <h2>Low Stock Alerts ({lowStock.length})</h2>
        {lowStock.length === 0 ? (
          <p>All products are sufficiently stocked.</p>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>Product</th>
                <th>Quantity</th>
                <th>Reorder Level</th>
              </tr>
            </thead>
            <tbody>
              {lowStock.map((item) => (
                <tr key={item.id}>
                  <td>{item.product.name}</td>
                  <td>{item.quantity}</td>
                  <td>{item.reorder_level}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="card">
        <h2>Recent Sales</h2>
        <table className="data-table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Items</th>
              <th>Total</th>
            </tr>
          </thead>
          <tbody>
            {recentSales.map((sale) => (
              <tr key={sale.id}>
                <td>{new Date(sale.created_at).toLocaleString()}</td>
                <td>{sale.items.length}</td>
                <td>${sale.total_amount}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
