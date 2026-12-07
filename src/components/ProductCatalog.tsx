import { useState } from 'react';
import { ArrowLeft, ArrowRight, FlaskConical, Package, Pill, Wrench } from 'lucide-react';
import { ProductCategory, PRODUCTS, TradeProduct } from '../data/catalog';
import { ResilientImage } from './ResilientImage';

const fadeUpStyle = (delay: number): React.CSSProperties => ({
  animation: `fadeUp 0.5s ease both`,
  animationDelay: `${delay}ms`,
});

const styleTag = `
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(24px); }
  to   { opacity: 1; transform: translateY(0); }
}
`;

interface ProductCatalogProps {
  onBuyNow: (product: TradeProduct) => void;
}

const CATEGORIES: { id: Exclude<ProductCategory, 'All'>; label: string; description: string; icon: React.ReactNode; color: string }[] = [
  {
    id: 'Hardware',
    label: 'Hardware',
    description: 'Security cameras, access control, network equipment and mounting accessories.',
    icon: <Wrench className="w-7 h-7" />,
    color: 'bg-blue-600',
  },
  {
    id: 'Vitamin & Pharma',
    label: 'Vitamin & Pharma',
    description: 'Pharmaceutical-grade vitamins A, B12, D2, D3, E, K and Ascorbic Acid.',
    icon: <Pill className="w-7 h-7" />,
    color: 'bg-emerald-600',
  },
  {
    id: 'Food Additive',
    label: 'Food Additive',
    description: 'Citric Acid, MSG, Xanthan Gum and other food-grade additives.',
    icon: <FlaskConical className="w-7 h-7" />,
    color: 'bg-orange-500',
  },
  {
    id: 'Industrial Grade',
    label: 'Industrial Grade',
    description: 'HPMC, Melamine, Potassium Polyacrylate for industrial applications.',
    icon: <Package className="w-7 h-7" />,
    color: 'bg-slate-700',
  },
];

export function ProductCatalog({ onBuyNow }: ProductCatalogProps) {
  const [selectedCategory, setSelectedCategory] = useState<Exclude<ProductCategory, 'All'> | null>(null);

  const visibleProducts = selectedCategory
    ? PRODUCTS.filter((p) => p.category === selectedCategory)
    : [];

  return (
    <section
      id="product"
      aria-labelledby="products-heading"
      className="relative py-20 border-t border-slate-200 overflow-hidden"
    >
      <div
        className="absolute inset-0 bg-cover bg-center bg-no-repeat"
        style={{ backgroundImage: `url('https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=1600&q=80')` }}
        aria-hidden="true"
      />
      <div className="absolute inset-0 bg-slate-50/92" aria-hidden="true" />

      <div className="relative max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-8">
        <style>{styleTag}</style>

        {/* Header */}
        <div className="mb-10">
          <p className="text-xs font-semibold tracking-wider text-blue-700 uppercase mb-2">
            Product Catalog
          </p>
          <h2
            id="products-heading"
            className="text-3xl sm:text-4xl font-bold tracking-tight text-slate-900 [text-wrap:balance]"
          >
            {selectedCategory ? selectedCategory : 'Browse by Category'}
          </h2>
          <p className="mt-3 text-base text-slate-600 leading-relaxed">
            {selectedCategory
              ? `Showing all ${visibleProducts.length} products in ${selectedCategory}`
              : 'Select a category below to explore our products.'}
          </p>
        </div>

        {/* Category Cards — shown when no category selected */}
        {!selectedCategory && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {CATEGORIES.map((cat, i) => {
              const count = PRODUCTS.filter((p) => p.category === cat.id).length;
              return (
                <button
                  key={cat.id}
                  type="button"
                  onClick={() => setSelectedCategory(cat.id)}
                  style={fadeUpStyle(i * 100)}
                  className="group text-left bg-white border border-slate-200 rounded-xl p-6 hover:shadow-xl hover:-translate-y-2 hover:border-blue-200 transition-all duration-300 cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-700"
                >
                  <div className={`w-12 h-12 rounded-xl ${cat.color} flex items-center justify-center text-white mb-4 group-hover:scale-110 transition-transform duration-300`}>
                    {cat.icon}
                  </div>
                  <h3 className="text-base font-bold text-slate-900 group-hover:text-blue-700 transition-colors">
                    {cat.label}
                  </h3>
                  <p className="mt-1.5 text-sm text-slate-500 leading-relaxed">
                    {cat.description}
                  </p>
                  <p className="mt-4 text-xs font-semibold text-blue-700 group-hover:gap-2 flex items-center gap-1 transition-all">
                    {count} Products
                    <span className="group-hover:translate-x-1 transition-transform duration-200 inline-block">→</span>
                  </p>
                </button>
              );
            })}
          </div>
        )}

        {/* Product Grid — shown when category selected */}
        {selectedCategory && (
          <>
            <button
              type="button"
              onClick={() => setSelectedCategory(null)}
              className="mb-8 inline-flex items-center gap-2 text-sm font-semibold text-slate-700 hover:text-blue-700 transition-colors cursor-pointer"
            >
              <ArrowLeft className="w-4 h-4" />
              Back to Categories
            </button>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-7">
              {visibleProducts.map((product) => (
                <article
                  key={product.id}
                  className="group bg-white border border-slate-200 rounded-xl overflow-hidden flex flex-col transition-transform duration-200 hover:-translate-y-0.5 hover:shadow-md"
                >
                  <div className="aspect-[4/3] w-full bg-slate-100 overflow-hidden border-b border-slate-100">
                    <ResilientImage
                      src={product.image}
                      alt={product.imageAlt}
                      fallbackLabel={product.name}
                      className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-[1.02]"
                    />
                  </div>

                  <div className="p-6 flex-1 flex flex-col">
                    <h3 className="text-lg font-bold text-slate-900 leading-snug">
                      {product.name}
                    </h3>
                    <p className="mt-2 text-sm text-slate-600 leading-relaxed flex-1">
                      {product.description}
                    </p>
                    <div className="mt-5 pt-4 border-t border-slate-100">
                      <button
                        type="button"
                        onClick={() => onBuyNow(product)}
                        className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 text-sm font-semibold text-white bg-slate-900 hover:bg-blue-700 rounded-lg transition-colors duration-150 cursor-pointer min-h-[44px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-700 focus-visible:ring-offset-2"
                      >
                        <span>Buy Now</span>
                        <ArrowRight className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          </>
        )}
      </div>
    </section>
  );
}
