import { brandData } from './brand-data.js';
export { brandData };

// Keep catalog photography bound to the restaurant and product actually reviewed.
export function photoFor(productId, branch) {
  if (!productId) return null;
  return brandData.photos.find(photo => photo.product_id === productId && photo.branch === branch) || null;
}

export function filterMenu(products, {branch, category = '', search = '', photosOnly = false}) {
  const fold = value => String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase().trim();
  const query = fold(search);
  return products.filter(product =>
    (!product.branch_ids?.length || product.branch_ids.includes(branch)) &&
    (!category || product.category_id === category) &&
    (!query || fold(product.name + ' ' + (product.name_en || '')).includes(query)) &&
    (!photosOnly || photoFor(product.id, branch))
  );
}
