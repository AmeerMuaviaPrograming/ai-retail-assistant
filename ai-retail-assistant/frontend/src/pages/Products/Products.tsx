import { useState, type FormEvent } from "react";
import { useProducts } from "../../hooks/useProducts";
import { productService } from "../../services/productService";
import { extractErrorMessage } from "../../services/apiClient";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { useAuth } from "../../hooks/useAuth";

export function Products() {
  const { products, loading, error, refetch } = useProducts();
  const { role } = useAuth();
  const canWrite = role === "admin" || role === "manager";

  const [showForm, setShowForm] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [sku, setSku] = useState("");
  const [name, setName] = useState("");
  const [price, setPrice] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [brandId, setBrandId] = useState("");

  const handleCreate = async (event: FormEvent) => {
    event.preventDefault();
    setFormError(null);
    try {
      await productService.create({
        sku,
        name,
        price: parseFloat(price),
        category_id: categoryId,
        brand_id: brandId,
      });
      setShowForm(false);
      setSku("");
      setName("");
      setPrice("");
      setCategoryId("");
      setBrandId("");
      refetch();
    } catch (err) {
      setFormError(extractErrorMessage(err));
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Delete this product?")) return;
    try {
      await productService.remove(id);
      refetch();
    } catch (err) {
      alert(extractErrorMessage(err));
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="page">
      <div className="page-header">
        <h1>Products</h1>
        {canWrite && (
          <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
            {showForm ? "Cancel" : "Add Product"}
          </button>
        )}
      </div>

      <ErrorBanner message={error} />

      {showForm && (
        <form className="card form" onSubmit={handleCreate}>
          <ErrorBanner message={formError} />
          <label>
            SKU
            <input value={sku} onChange={(e) => setSku(e.target.value)} required />
          </label>
          <label>
            Name
            <input value={name} onChange={(e) => setName(e.target.value)} required />
          </label>
          <label>
            Price
            <input
              type="number"
              step="0.01"
              value={price}
              onChange={(e) => setPrice(e.target.value)}
              required
            />
          </label>
          <label>
            Category ID
            <input value={categoryId} onChange={(e) => setCategoryId(e.target.value)} required />
          </label>
          <label>
            Brand ID
            <input value={brandId} onChange={(e) => setBrandId(e.target.value)} required />
          </label>
          <button type="submit" className="btn btn-primary">
            Save Product
          </button>
        </form>
      )}

      <table className="data-table">
        <thead>
          <tr>
            <th>SKU</th>
            <th>Name</th>
            <th>Price</th>
            <th>Barcode</th>
            {canWrite && <th></th>}
          </tr>
        </thead>
        <tbody>
          {products.map((product) => (
            <tr key={product.id}>
              <td>{product.sku}</td>
              <td>{product.name}</td>
              <td>${product.price}</td>
              <td>{product.barcode ?? "—"}</td>
              {canWrite && (
                <td>
                  <button className="btn btn-danger-sm" onClick={() => handleDelete(product.id)}>
                    Delete
                  </button>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
