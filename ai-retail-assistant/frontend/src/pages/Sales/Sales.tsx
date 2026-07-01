import { useState } from "react";
import { useProducts } from "../../hooks/useProducts";
import { saleService } from "../../services/saleService";
import { extractErrorMessage } from "../../services/apiClient";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import type { Sale, SaleItemInput } from "../../types/sale";

interface CartLine extends SaleItemInput {
  productName: string;
  unitPrice: string;
}

export function Sales() {
  const { products, loading, error } = useProducts();
  const [cart, setCart] = useState<CartLine[]>([]);
  const [checkoutError, setCheckoutError] = useState<string | null>(null);
  const [completedSale, setCompletedSale] = useState<Sale | null>(null);

  const addToCart = (productId: string) => {
    const product = products.find((p) => p.id === productId);
    if (!product) return;

    setCart((prev) => {
      const existing = prev.find((line) => line.product_id === productId);
      if (existing) {
        return prev.map((line) =>
          line.product_id === productId ? { ...line, quantity: line.quantity + 1 } : line
        );
      }
      return [
        ...prev,
        { product_id: productId, quantity: 1, productName: product.name, unitPrice: product.price },
      ];
    });
  };

  const removeFromCart = (productId: string) => {
    setCart((prev) => prev.filter((line) => line.product_id !== productId));
  };

  const cartTotal = cart.reduce(
    (sum, line) => sum + parseFloat(line.unitPrice) * line.quantity,
    0
  );

  const handleCheckout = async () => {
    setCheckoutError(null);
    try {
      const sale = await saleService.checkout({
        items: cart.map(({ product_id, quantity }) => ({ product_id, quantity })),
      });
      setCompletedSale(sale);
      setCart([]);
    } catch (err) {
      setCheckoutError(extractErrorMessage(err));
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="page">
      <h1>Point of Sale</h1>
      <ErrorBanner message={error ?? checkoutError} />

      {completedSale && (
        <div className="card success-banner">
          Sale completed. Total: ${completedSale.total_amount}
        </div>
      )}

      <div className="pos-layout">
        <section className="card pos-catalog">
          <h2>Products</h2>
          <div className="pos-product-grid">
            {products.map((product) => (
              <button
                key={product.id}
                className="pos-product-tile"
                onClick={() => addToCart(product.id)}
              >
                <span>{product.name}</span>
                <span>${product.price}</span>
              </button>
            ))}
          </div>
        </section>

        <section className="card pos-cart">
          <h2>Cart</h2>
          {cart.length === 0 ? (
            <p>No items yet — tap a product to add it.</p>
          ) : (
            <>
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Item</th>
                    <th>Qty</th>
                    <th>Subtotal</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {cart.map((line) => (
                    <tr key={line.product_id}>
                      <td>{line.productName}</td>
                      <td>{line.quantity}</td>
                      <td>${(parseFloat(line.unitPrice) * line.quantity).toFixed(2)}</td>
                      <td>
                        <button
                          className="btn btn-danger-sm"
                          onClick={() => removeFromCart(line.product_id)}
                        >
                          Remove
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <div className="pos-total">Total: ${cartTotal.toFixed(2)}</div>
              <button className="btn btn-primary" onClick={handleCheckout}>
                Complete Sale
              </button>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
