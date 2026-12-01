SELECT p.code, p.name, p.slug, p.price, p.is_published, p.excerpt,
       LEFT(p.description, 400) AS descripcion, c.name AS categoria
FROM products p LEFT JOIN categories c ON c.id=p.category_id
WHERE p.code='LAN-VOL-001';
