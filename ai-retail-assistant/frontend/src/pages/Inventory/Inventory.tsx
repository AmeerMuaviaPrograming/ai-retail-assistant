import { useState } from "react";
import { useInventory } from "../../hooks/useInventory";
import { inventoryService } from "../../services/inventoryService";
import { extractErrorMessage } from "../../services/apiClient";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";

export function Inventory() {
  const { inventory, loading, error, refetch } = useInventory();
  const [adjustError, setAdjustError] = useState<string | null>(null);

  const handleAdjust = async (inventoryId: string, direction: 1 | -1) => {
    const amountStr = prompt(`Enter quantity to ${direction === 1 ? "add" : "remove"}:`);
    if (!amountStr) return;
    const amount = parseInt(amountStr, 10);
    if (isNaN(amount) || amount <= 0) {
      alert("Please enter a valid positive number.");
      return;
    }
    setAdjustError(null);
    try {
      await inventoryService.adjustStock(
        inventoryId,
        direction * amount,
        direction === 1 ? "Manual restock" : "Manual removal"
      );
      refetch();
    } catch (err) {
      setAdjustError(extractErrorMessage(err));
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="page">
      <h1>Inventory</h1>
      <ErrorBanner message={error ?? adjustError} />

      <table className="data-table">
        <thead>
          <tr>
            <th>Product</th>
            <th>SKU</th>
            <th>Quantity</th>
            <th>Reorder Level</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {inventory.map((item) => (
            <tr key={item.id} className={item.quantity <= item.reorder_level ? "row-warning" : ""}>
              <td>{item.product.name}</td>
              <td>{item.product.sku}</td>
              <td>{item.quantity}</td>
              <td>{item.reorder_level}</td>
              <td>
                <button className="btn btn-secondary-sm" onClick={() => handleAdjust(item.id, 1)}>
                  + Stock
                </button>
                <button className="btn btn-secondary-sm" onClick={() => handleAdjust(item.id, -1)}>
                  - Stock
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
